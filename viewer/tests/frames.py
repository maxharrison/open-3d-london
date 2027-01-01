"""Compare the speed of pages: each visits four trips in turn, and the order turns round after each round.

uv run --no-project --python 3.13 --with playwright viewer/tests/frames.py [--detail low] [--rounds 4] old.html new.html
Without pages it takes out/map.html. Four rounds with two pages take about six minutes.

Each visit is a JSON line, and a table of medians comes last. Screenshots go in data/frames/. ms and interval give p50, p95 and
p99 in milliseconds. The former includes GPU readback. The latter includes display pacing and work between callbacks. load is the
time to the first complete view, before movement. incomplete counts rendered frames awaiting detail, including ones where a
coarser view fills the gap. rssMiB is the sum of renderer and GPU resident sizes at the end of a route.
"""

import argparse
import json
import statistics
import subprocess
import sys
from math import ceil
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser import warn_if_busy

ROUTES = {
    "walk": "walk,532829,180620,15,172,0",
    "drive": "drive,530559,179655.9,9,271",
    "fly": "534500,180150,90,450,180,39",
    "city": "city",
}

# Advance the simulation by 1/30 s per display frame. Keep the real clock for
# measuring work. Read one pixel after the last callback to include GPU time.
INIT = """
localStorage.detail = DETAIL;
navigator.getGamepads = () => [];
Element.prototype.requestPointerLock = () => {};
window.files = 0;
new MutationObserver(records => {
  for (const record of records) for (const node of record.addedNodes)
    if (node.tagName === 'SCRIPT' && node.src) window.files++;
}).observe(document, {childList:true, subtree:true});
const request = requestAnimationFrame.bind(window), callbacks = new Map();
let next = 0, clock, run;
window.requestAnimationFrame = fn => (callbacks.set(++next, fn), next);
window.cancelAnimationFrame = id => callbacks.delete(id);
function step(now) {
  if (run?.finished) return;
  request(step);
  clock = run ? clock + 1000 / 30 : now;
  if (run) run.drew = false;
  const start = performance.now();
  for (const id of [...callbacks.keys()]) {
    const fn = callbacks.get(id);
    callbacks.delete(id);
    if (fn) fn(clock);
  }
  if (!run) return;
  const {gl, pixel, samples} = run;
  if (run.drew) {
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
    if (run.steps >= 20) samples.push([performance.now() - start, start - run.last, !!document.body.dataset.ready]);
    run.last = start;
  }
  if (++run.steps === 260) {
    run.done(samples);
    run.finished = true;
  }
}
request(step);
window.measure = mode => new Promise((done, reject) => {
  setTimeout(() => reject(new Error('Route timed out')), 60000);
  const gl = document.querySelector('body > canvas').getContext('webgl2');
  run = {done, gl, pixel: new Uint8Array(4), samples: [], steps: 0};
  // Some callbacks move the camera but have no render scheduled yet.
  const clear = gl.clear.bind(gl);
  gl.clear = mask => { run.drew = true; clear(mask); };
  const press = (code, shiftKey = false) =>
    document.body.dispatchEvent(new KeyboardEvent('keydown', {bubbles: true, code, shiftKey}));
  if (mode === 'fly') {
    press('Digit4');
    clock = performance.now();
  }
  if (mode === 'city') press('ArrowRight', true);
  else press('KeyW');
});
"""


def percentiles(values):
    ordered = sorted(values)
    return [round(ordered[ceil(len(values) * p) - 1], 2) for p in (.5, .95, .99)]


def visit(chrome, path, mode, fragment, repeat, detail):
    errors = []
    args = ["--enable-gpu", "--mute-audio"]
    if sys.platform == "darwin":
        args.append("--use-angle=metal")
    browser = chrome.launch(channel="chrome", args=args)
    try:
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.add_init_script(INIT.replace("DETAIL", json.dumps(detail)))
        page.goto(f"{path.resolve().as_uri()}#{fragment}")
        page.wait_for_selector("body[data-ready]:not([data-arriving])", state="attached", timeout=60000)
        page.wait_for_timeout(800)
        session = browser.new_browser_cdp_session()
        # Start from a fresh draw so the first turn doesn't include idle time.
        page.evaluate("""() => new Promise(resolve => {
          dispatchEvent(new Event('resize'));
          requestAnimationFrame(() => resolve());
        })""")
        samples = page.evaluate("mode => measure(mode)", mode)
        pids = [str(p["id"]) for p in session.send("SystemInfo.getProcessInfo")["processInfo"]
                if p["type"].lower() in ("renderer", "gpu")]
        # The ps of Nix may not read the memory of other programs on macOS, so take that of the system.
        rss = subprocess.check_output(["/bin/ps", "-o", "rss=", "-p", ",".join(pids)], text=True)
        result = page.evaluate("""() => {
          const gl = document.querySelector('body > canvas').getContext('webgl2');
          const info = gl.getExtension('WEBGL_debug_renderer_info');
          return {
            gpu: gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER),
            load: Math.round(performance.getEntriesByName('complete')[0].startTime),
            files: window.files,
            mode: document.body.dataset.mode ?? 'city'
          };
        }""")
        Path("data/frames").mkdir(parents=True, exist_ok=True)
        page.screenshot(path=f"data/frames/{path.stem}-{mode}-{repeat}.png")
        times, intervals, ready = zip(*samples)
        print(json.dumps(dict(page=path.stem, route=mode, repeat=repeat, chrome=browser.version, **result,
                              ms=percentiles(times), interval=percentiles(intervals),
                              drawn=len(samples), over50=sum(gap > 50 for gap in intervals),
                              incomplete=ready.count(False), rssMiB=round(sum(map(int, rss.split())) / 1024),
                              errors=errors)), flush=True)
        if errors or result["mode"] != mode:
            raise RuntimeError(errors or result)
        return percentiles(times)
    finally:
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pages", nargs="*", type=Path, default=[Path("out/map.html")])
    parser.add_argument("--detail", default="medium", choices=("low", "medium", "high"))
    parser.add_argument("--rounds", type=int, default=2)
    options = parser.parse_args()
    warn_if_busy()
    found = {}
    with sync_playwright() as playwright:
        for repeat in range(options.rounds):
            for route, fragment in ROUTES.items():
                for path in options.pages[::1 if repeat % 2 == 0 else -1]:
                    found.setdefault((route, path), []).append(visit(playwright.chromium, path, route, fragment, repeat, options.detail))
    warn_if_busy()
    print(f"\n{options.detail}, median of each round in ms")
    for (route, path), times in found.items():
        print(f"{route:6} {str(path):40} {statistics.median(t[0] for t in times):5.1f}   rounds {[t[0] for t in times]}   p95 {statistics.median(t[1] for t in times):.1f}")
