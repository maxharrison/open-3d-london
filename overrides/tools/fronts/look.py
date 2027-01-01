"""Run the script of one house, check its file and show it beside its photos. look.sh in the folder of a modeller calls it.

uv run --locked overrides/tools/fronts/look.py data/fronts/soho-frith/hand/one 05

The picture has two rows. Above: each photo, and the model drawn as square as the photo. Below: the house in the finished map, from the side
and from close by. Only one of these runs at a time, because a browser draws the lower row."""

import base64
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import preview
import rasterio
import shapely as s
from compare import pair
from mapillary import ROOT
from models import listed, triangles
from rasterio.io import MemoryFile

KINDS, HIGH = 12, 620
HIDE = "for (const e of document.body.querySelectorAll('*')) if (e.tagName !== 'CANVAS' && !e.querySelector('canvas')) e.style.visibility = 'hidden'"


def faults(path, house):
    corners = triangles(path)
    raw = path.read_bytes()
    kinds = len(json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])["materials"])
    plan = s.Polygon(house["plan"])
    above = corners[corners[..., 1].min(1) > 3][..., [0, 2]] * [1, -1] + house["origin"]
    cover = s.union_all([part for part in s.buffer(s.polygons(above), 0) if not part.is_empty], grid_size=.001)
    share = cover.intersection(plan).area / cover.union(plan).area
    print(f"{len(corners)} triangles, {kinds} materials, {len(raw) / 1024:.0f} KB, covers the plan by {share:.2f}")
    found = [f"{len(corners)} triangles, at most {house['most']}"] if len(corners) > house["most"] else []
    found += [f"{kinds} materials, at most {KINDS}"] if kinds > KINDS else []
    found += ["the walls have to go 1.5 m below the pavement"] if corners[..., 1].min() > -1.5 else []
    return found + ([f"covers the plan by {share:.2f}, at least 0.90"] if share < .9 else [])


def in_the_map(path, house, folder):
    """Two pictures of the house in the finished map, without the houses across the street."""
    finished, plan = preview.Finished(ROOT), s.Polygon(house["plan"])
    out = Path(tempfile.mkdtemp(dir=folder))
    (out / "tiles/preview").mkdir(parents=True)
    preview.save(out / "tiles/preview/model_hand.js", "model", path.read_bytes())
    hidden = {}
    for cell, number, _ in finished.buildings(plan):
        hidden.setdefault("{}_{}".format(*cell), set()).add(number)
    row = ["hand", *listed(out / "tiles/preview", "hand", {"file": path, "barriers": []}, [*map(float, house["origin"]), 0], house["pavement"], 0)[1:]]
    row[1] = "preview/model_hand"
    front = house["fronts"][0]
    a, b = np.array(front["left"]), np.array(front["right"])
    way, middle = (b - a) / np.hypot(*(b - a)), (a + b) / 2
    to = np.array([way[1], -way[0]])
    pictures = []
    with preview.Browser() as browser:
        browser("Emulation.setDeviceMetricsOverride", browser.tab, width=720, height=900, deviceScaleFactor=1, mobile=False)
        for eye, up, aim, part in (((to * .8 + way * .6) * 40, 9, 1, (0, .56, .2, .8)), (to * 13, 3.2, 1.2, (0, .6, 0, 1))):
            gap = s.union(s.Polygon([a + to * 9.5 + way, b + to * 9.5 - way, b + to * 12 - way, a + to * 12 + way]), s.Point(middle + eye).buffer(3)).convex_hull
            away = {cell: set(numbers) for cell, numbers in hidden.items()}
            for cell, number, _ in finished.buildings(gap, touching=True):
                away.setdefault("{}_{}".format(*cell), set()).add(number)
            others = []
            for other in finished.models.values():
                place = preview.ORIGIN + [other[2], -other[4]]
                if any(numbers & set(other[9].get(cell, ())) for cell, numbers in hidden.items()):
                    continue                            # an older model of this house
                if other[7] == 1 or not (gap.distance(s.Point(place)) < other[6] + 1 and (place - middle) @ to > 6):
                    others.append(other)
            row[9] = {cell: sorted(numbers) for cell, numbers in away.items()}
            preview.overlay(finished, [row, *others], out)
            browser.look((out / "map.html").resolve(), f"{middle[0]:.2f},{middle[1]:.2f},{house['pavement'] + aim:.1f},{eye[0]:.1f},{up},{-eye[1]:.1f}")
            browser("Runtime.evaluate", browser.tab, expression=HIDE)
            time.sleep(2)
            image = MemoryFile(base64.b64decode(browser("Page.captureScreenshot", browser.tab, format="png")["data"])).open().read([1, 2, 3])
            high, wide = image.shape[1:]
            pictures.append(image[:, int(high * part[0]):int(high * part[1]), int(wide * part[2]):int(wide * part[3])])
    shutil.rmtree(out)
    return pictures


def sized(image, high):
    """A picture at another height."""
    with MemoryFile() as file:
        with file.open(driver="GTiff", width=image.shape[2], height=image.shape[1], count=3, dtype="uint8") as whole:
            whole.write(image.astype("uint8"))
        with file.open() as whole:
            return whole.read(out_shape=(3, high, round(image.shape[2] * high / image.shape[1])), resampling=rasterio.enums.Resampling.average)


def main():
    folder, key = Path(sys.argv[1]).resolve(), sys.argv[2]
    house, path = json.loads((folder / f"{key}.json").read_text()), folder / f"{key}.glb"
    done = subprocess.run([sys.executable, str(folder / f"{key}.py")], cwd=folder, capture_output=True, text=True)
    print((done.stdout + done.stderr).strip()[-1500:])
    if done.returncode or not path.exists():
        sys.exit(f"The script stopped or wrote no {path.name}")
    found = faults(path, house)
    print("\n".join(f"NOT RIGHT: {fault}" for fault in found) or "the file is fine")
    upper = []
    for front in house["fronts"]:
        seen, drawn, points = pair(folder, house, front, path, np.array(house["origin"]), house["pavement"])
        if seen is not None:
            print(f"{front['key']}: {'too many leaves for a score' if points is None else f'{points} of 100 beside its photo'}")
            upper += [np.moveaxis(seen, -1, 0), np.moveaxis(drawn, -1, 0)]
    lock = ROOT / "data/fronts/browser.lock"
    while True:
        try:
            lock.mkdir()
            break
        except FileExistsError:
            time.sleep(2)
    try:
        lower = in_the_map(path, house, folder)
    finally:
        lock.rmdir()
    rows = [np.concatenate([np.pad(sized(image, HIGH), ((0, 0), (0, 8), (0, 8)), constant_values=255) for image in row], 2) for row in (upper, lower) if row]
    wide = max(row.shape[2] for row in rows)
    sheet = np.concatenate([np.pad(row, ((0, 0), (0, 0), (0, wide - row.shape[2])), constant_values=255) for row in rows], 1)
    with rasterio.open(folder / f"look-{key}.jpg", "w", driver="JPEG", width=wide, height=sheet.shape[1], count=3, dtype="uint8", quality=88) as file:
        file.write(sheet)
    with (folder / "looks.txt").open("a") as file:
        file.write(f"{time.strftime('%H:%M:%S')} {key} {found}\n")
    print(f"look-{key}.jpg: above, each photo with the model beside it. Below, the house in the map from the side and from close by")


if __name__ == "__main__":
    main()
