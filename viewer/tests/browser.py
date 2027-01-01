"""What the tests share: a silent Chrome without a window, and a page with a held clock.

The page believes that 1/30 second passes for each frame, and gets the next frame after STEP_MS. So a test runs several times
faster than life, and goes on when the display is off, where Chrome sends no frames. Do not measure speed with it. frames.py does
that. map.js gives its parts to testHook, and they are in window.page here."""

import json
import os
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

STEP_MS = 3
INIT = """
window.errs = []; window.beats = 0;
addEventListener('error', e => errs.push(e.message || e.target?.src), true);
addEventListener('unhandledrejection', e => errs.push(String(e.reason)));
window.testHook = parts => { window.page = parts; };
try { localStorage.detail = DETAIL; } catch {}
navigator.getGamepads = () => [];
Element.prototype.requestPointerLock = () => {};
const frames = new Map(); let count = 0, now = performance.now();
performance.now = () => now;
// The trains in the open follow the time of day.
const day = Date.now() - now; Date.now = () => day + now;
requestAnimationFrame = f => (frames.set(++count, f), count);
cancelAnimationFrame = id => frames.delete(id);
(function beat() { now += 1000 / 30; beats++; for (const [id, f] of [...frames]) if (frames.delete(id)) f(now); setTimeout(beat, STEP); })();
window.nap = ms => new Promise(r => setTimeout(r, ms));
// Wait in frames, so that a busy computer gets more time.
window.pass = async n => { const end = beats + n; while (beats < end) await nap(2); };
window.until = async (test, frames = 20000) => { const end = beats + frames; while (beats < end) { if (test()) return true; await nap(4); } return false; };
window.key = (code, down) => { for (const type of down === undefined ? ['keydown', 'keyup'] : [down ? 'keydown' : 'keyup']) dispatchEvent(new KeyboardEvent(type, { code, cancelable: true })); };
window.mode = () => document.body.dataset.mode;
window.here = () => { const { x, y, z } = page.travel.pos; return [page.origin[0] + x, page.origin[1] - z, y].map(v => +v.toFixed(2)); };
"""


class Tester:
    """One browser. Use it with `with`, so that it closes even after a failure."""

    def __init__(self, file, detail="medium", **context):
        self.address = file if str(file).startswith("http") else Path(file).resolve().as_uri()
        self.init = INIT.replace("DETAIL", json.dumps(detail)).replace("STEP", str(STEP_MS))
        self.options = {"viewport": {"width": 1000, "height": 640}} | context

    def __enter__(self):
        self.playwright = sync_playwright().start()
        args = ["--enable-gpu", "--mute-audio", "--disable-background-timer-throttling", "--disable-renderer-backgrounding"]
        if sys.platform == "darwin":
            args.append("--use-angle=metal")
        self.browser = self.playwright.chromium.launch(channel="chrome", args=args)
        self.console = []
        self.tab = self.browser.new_context(**self.options).new_page()
        self.tab.on("console", lambda m: self.console.append(m.text) if m.type == "error" else None)
        self.tab.add_init_script(self.init)
        return self

    def __exit__(self, *_):
        self.browser.close()
        self.playwright.stop()

    def open(self, fragment=""):
        """Load the page. A fragment such as walk,530121,180062,6,166 starts a trip there."""
        self.tab.goto("about:blank")
        self.tab.goto(self.address + ("#" + fragment if fragment else ""))
        self.tab.wait_for_selector("body[data-ready]:not([data-arriving])", state="attached", timeout=90000)
        if not self.run("window.page ? true : false"):
            raise SystemExit("This page has no testHook in map.js. Build it from the code of this branch.")

    def run(self, script):
        return self.tab.evaluate(f"async () => {{ return ({script}); }}")

    def do(self, body):
        """Run statements. Return what they return."""
        return self.tab.evaluate(f"async () => {{ {body} }}")

    @property
    def errors(self):
        return self.run("errs") + self.console


def lines(file):
    """The tracks of the map beside a page: [line, direction, [x, y, z, ...], gaps, [[station, metres along, doors], ...]]."""
    path = Path(file).resolve().parent / "tiles/lines.js"
    if not path.is_file():
        return []
    text = path.read_text()
    return json.loads(text[text.index("(", text.index("lines(")) + 1:text.rindex(")")])


def along(points, distance):
    """The place so many metres along a track, and the way ahead: east and south."""
    for a, b in zip(points, points[1:]):
        length = sum((q - p) ** 2 for p, q in zip(a, b)) ** .5
        if length and distance <= length:
            flat = ((b[0] - a[0]) ** 2 + (b[2] - a[2]) ** 2) ** .5
            return [p + (q - p) * distance / length for p, q in zip(a, b)], ((b[0] - a[0]) / flat, (b[2] - a[2]) / flat)
        distance -= length


def finish(faults):
    print("PASS" if not faults else f"{len(faults)} FAULTS", flush=True)
    for fault in faults:
        print(" ", fault)
    sys.exit(bool(faults))


def warn_if_busy():
    """Frame times from a busy or a weak computer mislead. Say so at the top."""
    load, cores = os.getloadavg()[0], os.cpu_count()
    if load > cores / 2:
        print(f"# Busy: load {load:.0f} on {cores} cores. Differences under 2 ms mean nothing now.", flush=True)
    if sys.platform == "darwin":
        power = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout
        if "Battery Power" in power:
            print("# On battery: Chrome can draw only 30 frames a second. Do not compare.", flush=True)
