"""Check places of a finished map in one go: errors, missing files, walks, frame times, and what differs from the live map.

uv run --locked overrides/tools/check.py <folder of map.html, or its address> places.json --live <the same of the live map>

places.json is a list. Each place has a name, and a view, a route or both:
[{"name": "Tate Modern", "view": "531990,180500,25,30,45,-230", "route": [[531985, 180505, 5.9], [531905, 180450, 3.2]]}]
view is what stands behind the # in the address of the page. route has the easting, northing and height of the feet at each
point, and a person runs from one to the next in a straight line. The height finds the right floor. It can be left out after
the first point.

The result is text, with FAIL and the reason or PASS at the end. sheet.jpg shows only the views that differ from the live map,
the live one on the left, and then the places where a walk went wrong."""

import argparse
import base64
import json
import os
import sys
import time
import warnings
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent)]

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.errors import NotGeoreferencedWarning
from rasterio.io import MemoryFile

import preview

SCRIPT = Path(__file__).with_suffix(".js").read_text()
# A view counts as changed when more than this share of it differs by more than STRONG of 255.
SHARE, STRONG = .0005, 24
# A frame counts as slower when it takes this many times as long as in the live map, and this many milliseconds more.
SLOWER, LONGER = 1.5, 3
# The width of a picture on the sheet, and how many stand side by side.
WIDE, ACROSS = 400, 4


class Pages(preview.Browser):
    """Some pages of one headless Chrome that work at the same time."""
    flags = ("--mute-audio", "--disable-background-timer-throttling", "--disable-renderer-backgrounding",
             "--disable-backgrounding-occluded-windows", "--process-per-tab")

    def __enter__(self):
        super().__enter__()
        self.tabs = [self.tab]
        return self

    def tab_for(self, number):
        while len(self.tabs) <= number:
            target = self("Target.createTarget", url="about:blank")["targetId"]
            tab = self("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]
            self("Emulation.setDeviceMetricsOverride", tab, width=preview.SIZE[0], height=preview.SIZE[1], deviceScaleFactor=1, mobile=False)
            self.tabs.append(tab)
        return self.tabs[number]

    def open(self, number, address, setup=""):
        """Load a page afresh, with the script before its own."""
        tab = self.tab_for(number)
        self("Page.enable", tab)
        self("Page.navigate", tab, url="about:blank")
        script = self("Page.addScriptToEvaluateOnNewDocument", tab,
                      source=f"try {{ localStorage.detail = 'low' }} catch {{}}\n{SCRIPT}\n{setup}")["identifier"]
        self("Page.navigate", tab, url=address)
        self("Page.removeScriptToEvaluateOnNewDocument", tab, identifier=script)

    def ask(self, questions):
        """Evaluate one expression in each page at the same time, and return the answers in the same order."""
        waiting = {}
        for number, expression in questions:
            self.count += 1
            message = {"id": self.count, "sessionId": self.tab_for(number), "method": "Runtime.evaluate",
                       "params": {"expression": expression, "awaitPromise": True, "returnByValue": True}}
            waiting[self.count] = number
            os.write(self.write, json.dumps(message).encode() + b"\0")
        answers = {}
        while len(answers) < len(waiting):
            while b"\0" not in self.rest:
                self.rest += os.read(self.read, 1 << 20) or sys.exit("Chrome has stopped")
            line, self.rest = self.rest.split(b"\0", 1)
            answer = json.loads(line)
            if answer.get("id") in waiting:
                result = answer.get("result", {})
                problem = result.get("exceptionDetails", {}).get("exception", {}).get("description") or answer.get("error", {}).get("message")
                answers[waiting[answer["id"]]] = {"problem": problem.split("\n")[0]} if problem else result["result"].get("value")
        return [answers[number] for number, _ in questions]

    def picture(self, number):
        raw = base64.b64decode(self("Page.captureScreenshot", self.tab_for(number), format="png")["data"])
        with MemoryFile(raw) as file, file.open() as picture:
            return picture.read([1, 2, 3])


def address(place):
    if "://" in place:
        return place
    page = Path(place).resolve() / "map.html"
    return page.as_uri() if page.exists() else sys.exit(f"There is no {page}")


def batches(jobs, size):
    return [jobs[i:i + size] for i in range(0, len(jobs), size)]


def views(pages, places, maps, size):
    """The picture, frame time and faults of each view in each map."""
    found = {}
    jobs = [(place, name) for place in places if "view" in place for name in maps]
    for batch in batches(jobs, size):
        for number, (place, name) in enumerate(batch):
            pages.open(number, f"{maps[name]}#{place['view']}", "check.hold()")
        settled = pages.ask([(number, "check.settle()") for number in range(len(batch))])
        # One page after the other, so that nothing else keeps the graphics chip busy.
        for number, ((place, name), faults) in enumerate(zip(batch, settled)):
            pages.ask([(number, f"check.still({json.dumps(place['name'])})")])
            [took] = pages.ask([(number, "check.time()")])
            found[place["name"], name] = pages.picture(number), None if isinstance(took, dict) else took, faults
    return found


def walks(pages, places, page, size):
    """The length and faults of each route, with a picture where it went wrong."""
    found = {}
    for batch in batches([place for place in places if "route" in place], size):
        for number, place in enumerate(batch):
            pages.open(number, page, f"check.route({json.dumps(place['route'])})")
        for (number, place), result in zip(enumerate(batch), pages.ask([(number, f"check.walk({json.dumps(place['name'])}, {json.dumps(place['route'])})")
                                                                        for number, place in enumerate(batch)])):
            metres, faults = result
            found[place["name"]] = metres, faults, pages.picture(number) if faults else None
    return found


def small(picture):
    with MemoryFile() as file:
        with file.open(driver="GTiff", width=picture.shape[2], height=picture.shape[1], count=3, dtype="uint8") as whole:
            whole.write(picture)
        with file.open() as whole:
            return whole.read(out_shape=(3, picture.shape[1] * WIDE // picture.shape[2], WIDE), resampling=Resampling.average)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("map", help="the folder of map.html, or the address of the page")
    parser.add_argument("places", type=Path, help="a JSON file with the places")
    parser.add_argument("--live", help="the map to compare with")
    parser.add_argument("--pages", type=int, default=6, help="how many pages work at the same time")
    parser.add_argument("--out", type=Path, default=Path("data/check"), help="where sheet.jpg goes")
    options = parser.parse_args()
    warnings.simplefilter("ignore", NotGeoreferencedWarning)
    started, places = time.time(), json.loads(options.places.read_text())
    if len({place["name"] for place in places}) < len(places):
        sys.exit("Two places have the same name")
    maps = {"new": address(options.map)} | ({"live": address(options.live)} if options.live else {})
    with Pages() as pages:
        seen = views(pages, places, maps, options.pages)
        walked = walks(pages, places, maps["new"], options.pages)
    # Each fault once, with the places that have it.
    found, shown, stops = {}, [], []
    for place in places:
        name, words = place["name"], []
        if (name, "new") in seen:
            picture, took, faults = seen[name, "new"]
            words.append(f"{took:.1f} ms" if took else "no frame time")
            if options.live:
                before, was, _ = seen[name, "live"]
                if took and was and took > max(SLOWER * was, was + LONGER):
                    faults = [*faults, "slower than the live map"]
                share = float((np.abs(picture.astype(int) - before).max(axis=0) > STRONG).mean())
                words[-1] += f", live {was:.1f} ms" if was else ""
                words.append(f"{share:.2%} of the view changed")
                if share > SHARE:
                    shown += [small(before), small(picture)]
            for fault in faults:
                found.setdefault(fault, {})[name] = True
        if name in walked:
            metres, faults, picture = walked[name]
            words.append(f"walked {metres} m")
            for fault in faults:
                found.setdefault(fault, {})[name] = True
            if faults:
                stops.append(small(picture))
        print(f"{name}: {', '.join(words)}")
    path = options.out / "sheet.jpg"
    # An old sheet would look like a result.
    path.unlink(missing_ok=True)
    if shown := shown + stops:
        options.out.mkdir(parents=True, exist_ok=True)
        shown += [np.zeros_like(shown[0])] * (-len(shown) % ACROSS)
        sheet = np.concatenate([np.concatenate(row, axis=2) for row in batches(shown, ACROSS)], axis=1)
        with rasterio.open(path, "w", driver="JPEG", width=sheet.shape[2], height=sheet.shape[1], count=3, dtype="uint8", QUALITY=88) as file:
            file.write(sheet)
        print(f"Look at {path}")
    print(f"{time.time() - started:.0f} s", *(f"FAIL {', '.join(names)}: {fault}" for fault, names in found.items()), sep="\n")
    print("FAIL" if found else "PASS")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
