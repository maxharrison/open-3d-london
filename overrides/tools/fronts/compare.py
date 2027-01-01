"""Compare finished houses with their photos, without a browser and without an agent.

uv run --locked overrides/tools/fronts/compare.py soho-frith

It draws each model flat, as square as the photo, and gives it a score from 0 to 100: half for the lines of windows, doors and boards, half
for the colours. The sheet data/fronts/<name>/compare.jpg starts with the worst. It takes a tenth of a second for a house.

On Lamb's Conduit Street, houses beside their own photo had 58 to 83 (the middle 80% of them), with 68 in the middle. Beside the photo of a
neighbour they had 30 to 64, with 43 in the middle. Below 50 were 1 in 20 of the right pairs and 7 in 10 of the wrong ones. So the score
finds the houses to look at first, and does not prove that the others are right. A front behind a tree has a low score however good the
model is."""

import argparse
import json
from pathlib import Path

import numpy as np
import rasterio
from mapillary import ROOT
from scipy.ndimage import gaussian_filter, sobel

PPM = 30                                                # pixels for a metre
AGAIN = 50                                              # below this, a house goes back once
TYPES = {5123: "<u2", 5125: "<u4"}


def parts(path):
    """The materials of a GLB with their triangles."""
    raw = Path(path).read_bytes()
    size = int.from_bytes(raw[12:16], "little")
    gltf, data = json.loads(raw[20:20 + size]), raw[28 + size:]

    def read(index, kind, wide):
        accessor = gltf["accessors"][index]
        start = gltf["bufferViews"][accessor["bufferView"]].get("byteOffset", 0) + accessor.get("byteOffset", 0)
        return np.frombuffer(data, kind, accessor["count"] * wide, start)
    for part in gltf["meshes"][0]["primitives"]:
        points = read(part["attributes"]["POSITION"], "<f4", 3).reshape(-1, 3)
        corners = points[read(part["indices"], TYPES[gltf["accessors"][part["indices"]]["componentType"]], 1)]
        material = gltf["materials"][part["material"]]
        yield material["name"], material["pbrMetallicRoughness"]["baseColorFactor"][:3], corners.reshape(-1, 3, 3)


def draw(path, origin, front, lift, high):
    """A model as one sees it square on: its colours, and where it is. lift is the pavement above y = 0 of the model."""
    a, b = (np.array(front[end]) - origin for end in ("left", "right"))
    way = (b - a) / np.hypot(*(b - a))
    out = np.array([way[1], -way[0]])
    rows, cols = round(high * PPM), round(front["width"] * PPM)
    image, depth = np.zeros((rows, cols, 3)), np.full((rows, cols), -9.)
    for name, colour, corners in parts(path):
        if name.startswith("clear"):
            continue
        shown = np.array([150, 165, 175]) if name.startswith("glass") else np.array(colour) ** (1 / 2.2) * 255
        flat = corners[..., [0, 2]] * [1, -1] - a
        x, y, d = flat @ way * PPM, (high - corners[..., 1] + lift) * PPM, flat @ out
        area = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0])
        for i in np.flatnonzero((np.abs(area) > 1e-3) & (d.max(1) > -3)):
            left, right = max(0, int(np.ceil(x[i].min() - .5))), min(cols - 1, int(np.floor(x[i].max() - .5)))
            top, low = max(0, int(np.ceil(y[i].min() - .5))), min(rows - 1, int(np.floor(y[i].max() - .5)))
            if left > right or top > low:
                continue
            px, py = np.meshgrid(np.arange(left, right + 1) + .5, np.arange(top, low + 1) + .5)
            u = ((px - x[i, 0]) * (y[i, 2] - y[i, 0]) - (x[i, 2] - x[i, 0]) * (py - y[i, 0])) / area[i]
            v = ((x[i, 1] - x[i, 0]) * (py - y[i, 0]) - (px - x[i, 0]) * (y[i, 1] - y[i, 0])) / area[i]
            near = (1 - u - v) * d[i, 0] + u * d[i, 1] + v * d[i, 2]
            spot = slice(top, low + 1), slice(left, right + 1)
            seen = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6) & (near > depth[spot])
            depth[spot][seen], image[spot][seen] = near[seen], shown
    return image, depth > -9


def photo(folder, front, high, wall=(2, None), base=0., up=1.):
    """The same piece of the flat photo. wall, base and up say where a reader found the house in it."""
    with rasterio.open(folder / "pictures" / front["pictures"][0]) as file:
        image = np.moveaxis(file.read([1, 2, 3]), 0, -1)
    left, right = wall[0], wall[1] or wall[0] + front["width"]
    heights, across = base + (high - (np.arange(round(high * PPM)) + .5) / PPM) / up, left + (np.arange(round(front["width"] * PPM)) + .5) / PPM / front["width"] * (right - left)
    rows, cols = ((front["top"] - heights) * 50).astype(int), (34 + across * 50).astype(int)
    return image[rows.clip(0, image.shape[0] - 25)[:, None], cols.clip(34, image.shape[1] - 1)[None]].astype(float)


def score(seen, drawn, there):
    """How well a drawn model fits its photo, or None when leaves hide nearly all of it."""
    r, g, b = np.moveaxis(seen, -1, 0)
    ok = there & ~((g > r + 6) & (g >= b + 10) & (r + g + b < 420))
    if ok.mean() < .2:
        return None
    light = [np.log(image.sum(2) + 40) for image in (seen, drawn)]
    light = [np.where(ok, (image - np.median(image[ok])).clip(-1, 1), 0) for image in light]
    fit = []
    for axis in (1, 0):
        blur = (.36 * PPM, .12 * PPM)[::1 if axis else -1]
        one, two = (gaussian_filter(np.abs(sobel(gaussian_filter(image, .072 * PPM), axis)), blur)[ok] for image in light)
        fit.append(np.corrcoef(one, two)[0, 1])
    tint = [np.stack([np.log(image[..., 0] + 25) - np.log(image[..., 1] + 25), np.log(image[..., 2] + 25) - np.log(image[..., 1] + 25), own / 2], -1) for image, own in zip((seen, drawn), light)]
    weight = gaussian_filter(ok.astype(float), .25 * PPM) + 1e-6
    off = np.sqrt(sum((gaussian_filter(np.where(ok, tint[0][..., k] - tint[1][..., k], 0), .25 * PPM) / weight) ** 2 for k in range(3)))[ok].mean()
    return round(float(50 * np.clip(np.nan_to_num(fit).mean() / .6, 0, 1) + 50 * np.clip(1 - off / .6, 0, 1)))


def pair(folder, house, front, path, origin, level, read=None):
    """Photo and model of one front, as two pictures of one size, and their score. level is the height of y = 0 above the sea."""
    high = front["height"] + .5
    image, there = draw(path, origin, front, front["pavement"] - level, high)
    if not front["pictures"]:
        return None, image, None
    drawn = np.where(there[..., None], image, 255)
    if read:
        seen = photo(folder, front, high, read["wall"], read["base"], front["height"] / (read["top"] - read["base"]))
        return seen, drawn, score(seen, image, there)
    # Nobody has written down where the house is in the picture. Its ruler can be a little wrong, so take the place that fits best.
    best = None
    for up in np.arange(.85, 1.31, .05):
        for left in np.arange(1, 3.1, .5):
            seen = photo(folder, front, high, (left, left + front["width"]), 0., up)
            points = score(seen, image, there)
            if best is None or (points or -1) > (best[2] or -1):
                best = seen, drawn, points
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="the block, as in prepare.py")
    options = parser.parse_args()
    folder = ROOT / "data/fronts" / options.name
    reads = {read["key"]: read for file in sorted(folder.glob("lists/*.json")) for read in json.loads(file.read_text()) if "wall" in read}
    found = []
    for house in json.loads((folder / "houses.json").read_text()):
        path = folder / "models" / f"{house['key']}.glb"
        if not path.exists():
            continue
        origin = np.array(json.loads(path.with_suffix(".json").read_text())["origin"])
        for front in house["fronts"]:
            seen, drawn, points = pair(folder, house, front, path, origin, house["base"], reads.get(front["key"]))
            if seen is not None:
                found.append((-1 if points is None else points, front["key"], seen, drawn))
    found.sort(key=lambda entry: entry[0])
    rows, row, wide = [], [], 0
    for points, key, seen, drawn in found:
        print(key, "hidden by leaves" if points < 0 else points, "look again" if 0 <= points < AGAIN else "")
        high = 18 * PPM
        both = np.concatenate([seen, np.full((len(seen), 4, 3), 255), drawn, np.full((len(seen), 14, 3), 255)], 1)[-high:]
        both = np.concatenate([np.full((high - len(both), both.shape[1], 3), 255), both])
        if wide + both.shape[1] > 2000 and row:
            rows.append(np.concatenate(row, 1))
            row, wide = [], 0
        row.append(both)
        wide += both.shape[1]
    rows += [np.concatenate(row, 1)] if row else []
    wide = max((image.shape[1] for image in rows), default=0)
    if rows:
        sheet = np.concatenate([np.pad(image, ((0, 12), (0, wide - image.shape[1]), (0, 0)), constant_values=255) for image in rows])
        with rasterio.open(folder / "compare.jpg", "w", driver="JPEG", width=wide, height=len(sheet), count=3, dtype="uint8", quality=88) as file:
            file.write(np.moveaxis(sheet, -1, 0).astype("uint8"))
        print(f"{folder / 'compare.jpg'}: photo and model of {len(found)} fronts, the worst first")


if __name__ == "__main__":
    main()
