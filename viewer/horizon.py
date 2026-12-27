"""Write the simplest level of the map, for all that lies more than a few kilometres away.

Each square of 8 by 8 cells becomes one file in out/horizon/: a picture of the ground, roofs and trees from above, the
height of the ground every 64 m, the tall buildings, and a box for each other large one. All of it comes from the
finished far files. generator/PIECES.md describes those, and horizon() in src/format.js reads these."""

import base64
import gzip
import json
import re
import shutil
import struct
import warnings
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import rasterio
import shapely
from rasterio.features import rasterize
from rasterio.io import MemoryFile
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

warnings.simplefilter("ignore", rasterio.errors.NotGeoreferencedWarning)
TILES, OUT = Path("out/tiles"), Path("out/horizon")
CELL, SQUARE, STEPS = 768, 8, 12
# Pixels of the picture along a cell, and how many samples along each of them.
PIXELS, SAMPLES = 96, 4
# The average colours of the ground in src/materials.js, in linear light. Others are paving. Lawns and gravel are darker
# here, because their relief shades them there.
PAVING = (.292, .271, .247)
COLOURS = {
    "grass": (.062, .109, .025), "garden": (.062, .109, .025), "scrub": (.05, .094, .02), "flowerbed": (.088, .072, .015),
    "gravel": (.12, .095, .063), "construction": (.11, .07, .035), "ballast": (.115, .098, .077), "sand": (.175, .122, .059),
    "road": (.117, .115, .109), "asphalt_path": (.131, .130, .123), "river": (.081, .078, .044), "lake": (.037, .06, .027), "structure": (.25, .202, .162)}
CROWN = (.06, .086, .031)
MALL = json.loads((Path(__file__).parent / "src/mall.json").read_text())
# The alpha of the picture says what a pixel is.
NOTHING, RIVER, LAKE, LAND = 0, 85, 170, 255


def read(path):
    return gzip.decompress(base64.b64decode(re.search(r'"([^"]+)"', path.read_text())[1]))


def unpack(data, at, count, width):
    planes = np.frombuffer(data, np.uint8, count * width, at).reshape(width, count).astype(np.int64)
    values = sum(plane << 8 * k for k, plane in enumerate(planes))
    values = np.cumsum(values >> 1 ^ -(values & 1))
    return values.astype(np.int16) if width == 2 else values, at + count * width


def pack(values, width):
    """Differences, zigzagged, with all low bytes first."""
    steps = np.diff(np.asarray(values, np.int64), prepend=0)
    steps = steps << 1 ^ steps >> 63
    return b"".join((steps >> 8 * k & 255).astype(np.uint8).tobytes() for k in range(width))


def read_mesh(data, at, count, corners):
    x, at = unpack(data, at, count, 2)
    z, at = unpack(data, at, count, 2)
    y, at = unpack(data, at, count, 2)
    return np.column_stack((x, y, z)) * .02 + [CELL / 2, 0, CELL / 2], at


def linear(colour):
    return (np.asarray(colour) / 255) ** 2.2


def read_far(path, kinds):
    """The triangles of the ground with their kinds, the blocks, and the trees, in metres from the corner of the cell."""
    data = read(path)
    ground, count, corners, _, trees = struct.unpack("<5I", data[:20])
    own, *sizes = struct.unpack(f"<{1 + 2 * len(kinds)}I", data[20:24 + 8 * len(kinds)])
    points, at = read_mesh(data, 24 + 8 * len(kinds), own, sizes)
    index, _ = unpack(data, at, sum(sizes), 3 if own < 65536 else 4)
    soil = points[index.reshape(-1, 3)], np.repeat(np.arange(len(sizes)), np.array(sizes) // 3)
    points, at = read_mesh(data, 20 + ground, count, corners)
    paint = np.frombuffer(data, np.uint8, 4 * count, at).reshape(4, count).T
    index, at = unpack(data, at + 4 * count, corners, 3 if count < 65536 else 4)
    # Low bytes come before high ones here too, but these are no differences.
    halves = np.frombuffer(data, np.uint8, 4 * trees, at).reshape(2, 2, trees).astype(int)
    x, z = (halves[:, 0] + 256 * halves[:, 1]) / 10
    radius = np.frombuffer(data, np.uint8, trees, at + 7 * trees) / 10
    return soil, (points, paint, index.reshape(-1, 3)), (x, z, radius)


def picture(soil, blocks, trees, kinds, mall):
    """What the cell looks like from above. mall is the outline of the red asphalt."""
    triangles, kind = soil
    points, paint, index = blocks
    names = [*kinds, *kinds]
    colours = np.array([COLOURS.get(name, PAVING) for name in names])[kind]
    middle = triangles.mean(axis=1)
    red = np.isin(np.array(names)[kind], ["road", "asphalt_path"]) & shapely.contains_xy(mall, middle[:, 0], middle[:, 2])
    colours[red] *= MALL["tint"]
    marks = np.array([{"river": RIVER, "lake": LAKE}.get(name, LAND) for name in names])
    roofs = points[index]
    order = np.argsort(roofs[..., 1].max(axis=1))
    faces = np.concatenate((triangles, roofs[order]))[..., [0, 2]]
    tint = np.concatenate((colours, linear(paint[index[order, 0], :3]), [CROWN]))
    mark = np.concatenate((marks[kind], np.full(len(roofs) + 1, LAND)))
    a, b = faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0]
    seen = np.flatnonzero(abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) > .1)
    x, z, radius = trees
    shapes = [*shapely.polygons(faces[seen]), *shapely.buffer(shapely.points(x, z), radius, quad_segs=2)]
    fine = PIXELS * SAMPLES
    found = rasterize(zip(shapes, [*(seen + 1).tolist(), *[len(tint)] * len(x)]), (fine, fine), dtype="int32",
                      transform=rasterio.Affine.scale(CELL / fine)) if shapes else np.zeros((fine, fine), "int32")
    pixels = np.vstack(([0, 0, 0], tint))[found].reshape(PIXELS, SAMPLES, PIXELS, SAMPLES, 3).mean(axis=(1, 3))
    alpha = np.append(NOTHING, mark)[found[SAMPLES // 2::SAMPLES, SAMPLES // 2::SAMPLES]]
    covered = (found > 0).reshape(PIXELS, SAMPLES, PIXELS, SAMPLES).mean(axis=(1, 3))
    pixels /= np.maximum(covered, .01)[..., None]
    return np.dstack((pixels.clip(0, 1) ** (1 / 2.2) * 255, alpha)).round().astype(np.uint8)


def levels(soil, kinds):
    """The height of the ground every 64 m, or NaN."""
    triangles, kind = soil
    a, b, c = np.moveaxis(triangles[kind < len(kinds)], 1, 0)
    area = (b[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (b[:, 2] - a[:, 2]) * (c[:, 0] - a[:, 0])
    flat = abs(area) > .1
    a, b, c, area = a[flat], b[flat], c[flat], area[flat]
    at = np.arange(STEPS + 1) * CELL / STEPS
    x, z = (axis.ravel()[:, None] for axis in np.meshgrid(at, at))
    v = ((x - a[:, 0]) * (c[:, 2] - a[:, 2]) - (z - a[:, 2]) * (c[:, 0] - a[:, 0])) / area
    w = ((b[:, 0] - a[:, 0]) * (z - a[:, 2]) - (b[:, 2] - a[:, 2]) * (x - a[:, 0])) / area
    height = np.where((v > -.002) & (w > -.002) & (v + w < 1.002), a[:, 1] + v * (b[:, 1] - a[:, 1]) + w * (c[:, 1] - a[:, 1]), np.nan)
    return np.fmax.reduce(height, axis=1, initial=np.nan).reshape(STEPS + 1, STEPS + 1)


def buildings(blocks, ground, corner):
    """The blocks that reach more than 30 m above the ground as they are, and a box for each other one that reaches 12 m.
    corner is that of the cell, in metres from the middle of its square."""
    points, paint, index = blocks
    if not len(points):
        return (0, 0, 0), b"", np.empty((0, 14), np.int64)
    # The walls and the roof of a block meet at the same points.
    _, spot = np.unique(np.rint(points * 50).astype(np.int64), axis=0, return_inverse=True)
    corners = spot.ravel()[index]
    count = corners.max() + 1
    parts, part = connected_components(coo_matrix(
        (np.ones(2 * len(index)), (corners[:, :2].T.ravel(), corners[:, 1:].T.ravel())), (count, count)), directed=False)
    part, face = part[spot.ravel()], part[corners[:, 0]]
    low, high = np.full(parts, np.inf), np.full(parts, -np.inf)
    np.minimum.at(low, part, points[:, 1])
    np.maximum.at(high, part, points[:, 1])
    first, last = np.full((parts, 2), np.inf), np.full((parts, 2), -np.inf)
    np.minimum.at(first, part, points[:, [0, 2]])
    np.maximum.at(last, part, points[:, [0, 2]])
    # A block can stand on others, so count from the ground.
    u, v = ((first + last) / 2 / (CELL / STEPS)).round().astype(int).clip(0, STEPS).T
    reach = high - np.where(np.isnan(ground[v, u]), low, ground[v, u])
    tall = reach > 30
    keep = tall[part]
    number = np.cumsum(keep) - 1
    own = np.rint((points[keep] + [corner[0], 0, corner[1]]) * 5)
    chosen = number[index[tall[face]]].ravel()
    raw = b"".join(pack(own[:, axis], 2) for axis in (0, 2, 1)) + paint[keep].T.tobytes() + pack(chosen, 3)
    # The turn of a box is that of its walls, by length, where a quarter turn counts as none.
    a, b, c = points[index[:, 0]], points[index[:, 1]], points[index[:, 2]]
    across = np.cross(b - a, c - a)
    size = np.linalg.norm(across, axis=1) / 2
    upright, flat = abs(across[:, 1]) < .2 * size, abs(across[:, 1]) > size
    turn = 4 * np.arctan2(across[:, 0], -across[:, 2])
    sin, cos = (np.bincount(face[upright], (size * f(turn))[upright], parts) for f in (np.sin, np.cos))
    angle = np.arctan2(sin, cos) / 4 % (np.pi / 2)
    area = np.bincount(face[flat], abs(across[flat, 1]) / 2, parts)
    c, s = np.cos(angle)[part], np.sin(angle)[part]
    along = np.column_stack((points[:, 0] * c + points[:, 2] * s, points[:, 2] * c - points[:, 0] * s))
    first, last = np.full((parts, 2), np.inf), np.full((parts, 2), -np.inf)
    np.minimum.at(first, part, along)
    np.maximum.at(last, part, along)
    middle, half = (first + last) / 2, (last - first) / 2
    # A box as large as the block, for those with wings or a yard.
    half *= np.sqrt(np.clip(area / np.maximum(4 * half.prod(axis=1), 1), .2, 1))[:, None]
    x, z = middle[:, 0] * np.cos(angle) - middle[:, 1] * np.sin(angle), middle[:, 1] * np.cos(angle) + middle[:, 0] * np.sin(angle)

    def mean(chosen):
        weight = np.maximum(np.bincount(face[chosen], size[chosen], parts), .01)
        return np.column_stack([np.bincount(face[chosen], (size * paint[index[:, 0], k])[chosen], parts) / weight for k in range(4)])
    wall, roof = mean(upright), mean(flat)
    wanted = ~tall & (reach > 12) & (area > 40)
    # Few shades pack better. A share of glass of 255 marks a glass front.
    shades = np.hstack((wall, roof[:, :3])).clip(0, 255) // 8 * 8
    shades[wall[:, 3] > 250, 3] = 255
    boxes = np.column_stack((x * 5, z * 5, low * 5, (high - low) * 5, half * 2, angle / (np.pi / 2) * 256, shades))[wanted].round().astype(np.int64)
    boxes[:, 4:6] = boxes[:, 4:6].clip(1, 255)
    boxes[:, 6] %= 256
    boxes[:, :2] = boxes[:, :2].clip(0, CELL * 5)
    return (len(own), len(chosen), len(boxes)), raw, boxes[np.lexsort((boxes[:, 0], boxes[:, 1] // 320))]


def write_square(square, cells, kinds, origin):
    size = SQUARE * STEPS + 1
    height = np.full((size, size), np.nan)
    pixels = np.zeros((SQUARE * PIXELS, SQUARE * PIXELS, 4), np.uint8)
    counts, solid, boxes = [], b"", []
    for column, row, path in cells:
        soil, blocks, trees = read_far(path, kinds)
        mall = shapely.Polygon([(east - origin[0] - CELL * column, origin[1] - CELL * row - north) for east, north in MALL["outline"]])
        u, v = column - SQUARE * square[0], row - SQUARE * square[1]
        pixels[v * PIXELS:(v + 1) * PIXELS, u * PIXELS:(u + 1) * PIXELS] = picture(soil, blocks, trees, kinds, mall)
        ground = levels(soil, kinds)
        part = height[v * STEPS:(v + 1) * STEPS + 1, u * STEPS:(u + 1) * STEPS + 1]
        part[:] = np.fmax(part, ground)
        found, raw, own = buildings(blocks, ground, [(u - SQUARE / 2) * CELL, (v - SQUARE / 2) * CELL])
        counts.append(found)
        solid += raw
        boxes.append(own)
    # A tiny map can lie between all of these points.
    if np.isnan(height).all():
        height[:] = 0
    # Beyond the edge of the map, the ground goes on as high as beside it. The picture leaves it out there.
    height = height[tuple(distance_transform_edt(np.isnan(height), return_distances=False, return_indices=True))]
    boxes = np.concatenate(boxes)
    with MemoryFile() as file:
        with file.open(driver="WEBP", count=4, dtype="uint8", width=pixels.shape[1], height=pixels.shape[0], QUALITY=80) as image:
            image.write(np.moveaxis(pixels, 2, 0))
        shown = file.read()
    data = struct.pack("<2I", len(shown), int(np.isin(pixels[..., 3], (RIVER, LAKE)).any())) + shown + np.array(counts, "<u4").tobytes()
    data += pack((height * 10).round().ravel(), 2) + solid
    data += b"".join(pack(boxes[:, k], 2) for k in range(4)) + boxes[:, 4:].T.astype(np.uint8).tobytes()
    packed = base64.b64encode(gzip.compress(data, 9, mtime=0)).decode("ascii")
    (OUT / f"{square[0]}_{square[1]}.js").write_text(f'document.currentScript.horizon("{packed}")')
    return len(shown), len(solid), 15 * len(boxes), len(packed)


if __name__ == "__main__":
    text = (TILES / "index.js").read_text()
    index = json.loads(text[text.index("(") + 1:text.rindex(")")])
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    squares = defaultdict(list)
    # In the order of the index, by which the page finds each cell in the file.
    for column, row, piece, *_ in index["cells"]:
        squares[column // SQUARE, row // SQUARE].append((column, row, TILES / index["pieces"][piece] / f"far_{column}_{row}.js"))
    with ProcessPoolExecutor() as pool:
        sizes = [job.result() for job in [pool.submit(write_square, square, cells, index["kinds"], index["origin"]) for square, cells in squares.items()]]
    print(f"{len(sizes)} squares for the horizon:", *(f"{sum(part) / 1e6:.1f} MB" for part in zip(*sizes)))
