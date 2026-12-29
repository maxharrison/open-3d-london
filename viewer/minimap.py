"""Cut the static maps of the pieces into the pictures of the small map, and draw the buildings and trees into them.

Each cell of 768 m gets a picture at half a metre and one at two metres a pixel in out/minimap/. A single picture at eight
metres a pixel shows the whole map. The buildings and trees come from the finished near files, and the roads, which no
building covers, from the far files. generator/PIECES.md describes both."""

import json
import shutil
import struct
import warnings
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

import numpy as np
import rasterio
import shapely
from rasterio.features import rasterize
from rasterio.windows import Window
from scipy.ndimage import binary_dilation, binary_opening

from horizon import CELL, TILES, read, read_far

warnings.simplefilter("ignore", rasterio.errors.NotGeoreferencedWarning)
OUT = Path("out/minimap")
# Pixels of map.png and samples along a cell, and more samples round it, so that no edge shows on the line between two cells.
PIXELS, FINE, MARGIN = 1536, 3072, 8
ROADS = {"road", "paved_road", "sett_road", "bus_lane", "cycleway", "marking", "yellow_marking", "crossing"}
BUILDING, LANDMARK, EDGE, CROWN = (163, 148, 129), (152, 116, 92), (104, 91, 76), (62, 92, 42)
# Pixels along a cell in each picture, and how strongly buildings, their edges and trees show.
LEVELS = {"": (PIXELS, 1, 1, .6), "_far": (384, 1, 0, .4), "overview": (96, .5, 0, 0)}


def call(path):
    text = path.read_text()
    return json.loads(text[text.index("(") + 1:text.rindex(")")])


index, models = call(TILES / "index.js"), call(TILES / "models.js")
folders = {(column, row): TILES / index["pieces"][piece] for column, row, piece, *_ in index["cells"]}
west, north = (min(cell[axis] for cell in folders) for axis in (0, 1))


@cache
def standing():
    """The triangles of the landmarks that replace no building, from above and from the origin of the map."""
    found = []
    for _, file, x, _, z, turn, _, kind, far, *_ in models:
        if kind != 2:
            continue
        data = read(TILES / f"{file}{'_far' * bool(far)}.js")
        length = struct.unpack("<I", data[12:16])[0]
        gltf = json.loads(data[20:20 + length])

        def values(number, kind, width):
            accessor = gltf["accessors"][number]
            at = 28 + length + gltf["bufferViews"][accessor["bufferView"]].get("byteOffset", 0) + accessor.get("byteOffset", 0)
            return np.frombuffer(data, kind, accessor["count"] * width, at).reshape(-1, width)
        cos, sin = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        for part in (part for mesh in gltf["meshes"] for part in mesh["primitives"]):
            points = values(part["attributes"]["POSITION"], "<f4", 3)[:, [0, 2]] @ [[cos, sin], [-sin, cos]] + [x, z]
            found.append(points[values(part["indices"], "<u2", 1).reshape(-1, 3)])
    shapes = shapely.polygons(np.concatenate(found)) if found else np.array([])
    return shapes[shapely.area(shapes) > .01]


@cache
def near(column, row):
    """The outlines of the buildings of a cell, those of its landmarks, and the crowns of its trees, from the origin of
    the map."""
    if (column, row) not in folders:
        return [], [], []
    _, rows, *_, trees = json.loads(read(folders[column, row] / f"near_{column}_{row}.js"))
    corner = np.array([column, row]) * CELL
    famous = {number for model in models for number in model[9].get(f"{column}_{row}", ())}
    plain, landmarks = [], []
    for number, (rings, *_) in enumerate(rows):
        shell, *holes = (np.reshape(ring, (-1, 2)) + corner for ring in rings)
        (landmarks if number in famous else plain).append(shapely.Polygon(shell, holes))
    crowns = []
    for x, z, seed, _, *size in trees:
        # As in worker.js, for a tree without a measured size.
        height, radius = [*size, 0, 0][:2]
        height = height or 5.5 + 8 * abs(np.sin(seed * .017))
        crowns.append((x, z, radius or height * (.23 + .11 * abs(np.cos(seed))) * 1.16))
    x, z, radius = np.reshape(crowns, (-1, 3)).T
    return plain, landmarks, shapely.buffer(shapely.points(x + corner[0], z + corner[1]), radius, quad_segs=4)


def shrink(samples, size):
    step = samples.shape[-1] // size
    return samples.reshape(*samples.shape[:-2], size, step, size, step).mean(axis=(-3, -1), dtype="float32")


def draw(ground, column, row):
    """The pictures of a cell, from its part of the static map."""
    scale = CELL / FINE
    left, top = column * CELL - MARGIN * scale, row * CELL - MARGIN * scale
    size = FINE + 2 * MARGIN
    inside = slice(MARGIN, -MARGIN)

    def paint(*layers):
        """The number of the last of the layers that covers each sample, from 1."""
        shapes = np.concatenate([np.asarray(layer, object) for layer in layers])
        numbers = np.repeat(np.arange(len(layers)) + 1, [len(layer) for layer in layers])
        a, b, c, d = shapely.bounds(shapes).T
        seen = (a < left + size * scale) & (c > left) & (b < top + size * scale) & (d > top)
        if not seen.any():
            return np.zeros((size, size), "uint8")
        return rasterize(zip(shapes[seen], numbers[seen].tolist()), (size, size), dtype="uint8",
                         transform=rasterio.Affine(scale, 0, left, 0, scale, top))
    plain, landmarks, crowns = zip(*(near(column + u, row + v) for u in (-1, 0, 1) for v in (-1, 0, 1)))
    built = paint(np.concatenate(plain), np.concatenate([*landmarks, standing()]))
    # Hairline gaps between houses get no edge.
    edge = np.any([(built == kind) & binary_dilation(binary_opening(built != kind, iterations=2), iterations=2) for kind in (1, 2)], axis=0)
    (triangles, kind), *_ = read_far(folders[column, row] / f"far_{column}_{row}.js", index["kinds"])
    roads = [number for number, name in enumerate([*index["kinds"], *index["kinds"]]) if name in ROADS]
    road = paint(shapely.polygons(triangles[np.isin(kind, roads)][..., [0, 2]] + [column * CELL, row * CELL])) > 0
    tree = paint(np.concatenate(crowns)) > 0
    covers = [(built == 1) & ~road, (built == 2) & ~road, edge & ~road, tree * np.where(road, .3, 1)]
    covers = [cover[inside, inside] for cover in covers]
    for name, (pixels, filled, edged, green) in LEVELS.items():
        shown = shrink(ground, pixels)
        for cover, colour, strength in zip(covers, (BUILDING, LANDMARK, EDGE, CROWN), (filled, filled, edged, green)):
            if strength:
                shown += (np.reshape(colour, (3, 1, 1)) - shown) * shrink(cover, pixels) * strength
        yield name, shown.round().astype("uint8")


def save(name, pixels):
    with rasterio.open(OUT / f"{name}.webp", "w", driver="WEBP", count=3, dtype="uint8",
                       width=pixels.shape[2], height=pixels.shape[1], QUALITY=85) as image:
        image.write(pixels)


def write_piece(folder):
    """Write the cells of a piece, and return those of the overview."""
    own = sorted((cell for cell in folders if folders[cell] == folder), key=lambda cell: cell[::-1])
    left, top = (min(cell[axis] for cell in own) for axis in (0, 1))
    small = {}
    with rasterio.open(folder / "map.png") as src:
        for column, row in own:
            ground = src.read(window=Window((column - left) * PIXELS, (row - top) * PIXELS, PIXELS, PIXELS))
            pictures = dict(draw(ground, column, row))
            small[column, row] = pictures.pop("overview")
            for name, pixels in pictures.items():
                save(f"{column}_{row}{name}", pixels)
    return small


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    east, south = (max(cell[axis] for cell in folders) + 1 for axis in (0, 1))
    overview = np.zeros((3, (south - north) * 96, (east - west) * 96), "uint8")
    with ProcessPoolExecutor() as pool:
        for small in pool.map(write_piece, sorted(set(folders.values()))):
            for (column, row), pixels in small.items():
                v, u = (row - north) * 96, (column - west) * 96
                overview[:, v:v+96, u:u+96] = pixels
    save("overview", overview)
