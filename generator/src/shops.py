"""Write the names of shops, pubs, cafés, restaurants, banks and pharmacies, for the page to put on the boards of the
fronts.

Each name needs a ground floor front in the finished tiles that fits its place and its address, or it is left out.
PIECES.md describes the files. Like names.py, this can add them to finished tiles. Give another extract as the first
argument, and --all to write the cells of every piece in index.js."""

import argparse
import json
import re
import unicodedata
import zlib
from collections import Counter, defaultdict

import numpy as np
import shapely as s

from cells import CELL, ORIGIN, OUT, cell_of, index, load, save
from names import read
from packs import packed

MEALS = ("pub", "cafe", "restaurant", "bar", "fast_food", "bank", "pharmacy", "ice_cream", "bureau_de_change",
         "post_office")
# How far a shop can stand outside an outline, how far behind its front, and how far the street in front can be.
OUTSIDE, DEEP, STREET = 4, 25, 28
# A wall that runs across its street counts as this much further away from it.
ACROSS = 12
# The page draws a board from LOW to HIGH below the top of the ground floor, where that is at least STOREY high, and
# THICK in front of walls at least SHORT wide. See shopfront() in viewer/src/doors.js.
LOW, HIGH, STOREY, THICK, SHORT = .68, .08, 2.4, .12, 1.5
# The ground floor of a building whose tiles do not say how high it is.
GROUND = 3.5
# Each shop has at least LEAST of its wall, and its name goes no further than REACH from it.
LEAST, REACH = 2.2, 6
# A shop that may be upstairs has to be this far from others on its wall.
ALONE = 3
# A capital is CAPITAL of the height of the board, and EDGE stays free at each end. A name that needs capitals under
# SMALL does not fit.
CAPITAL, EDGE, SMALL = .53, .2, .14
# The widths of Arial Bold in thousandths of the size of the letters, and the height of its capitals. Others are OTHER
# wide.
WIDTHS = {letter: width for width, letters in {
    238: "'", 278: "ijlI .,/\\|", 333: "!:;()[]-`ft", 389: "r*", 474: '"', 500: "z", 556: "aceksvxyJ0123456789#$£€",
    584: "+=", 611: "bdghnopquFLTZ?ß", 667: "EPSVXY", 722: "ABCDHKNRU&", 778: "GOQw", 833: "M", 889: "m%", 944: "W",
    975: "@"}.items() for letter in letters}
OTHER, TALL = 650, 716
LIGHT, DARK = 0xf2ead8, 0x1d1d1b
# The colours of a board where the building has none.
BOARDS = 0x26302d, 0x1f2a3c, 0x4a1f24, 0x2b3a35, 0x2c2c2e
# Text that is no name, and words that nobody wants to read on a wall.
NOTICE = re.compile(r"(to let|for sale|vacant|closed|empty|coming soon|unknown|none|shop|fixme|test|n/?a)", re.I)
ADDRESS = re.compile(r"https?:|www\.|\d{7,}|\d{3,} \d{3,} ?\d*", re.I)
RUDE = re.compile(r"fuck|\bcunt|\bwank|\bshit\b|\bsluts?\b|\bwhore|\bnazis?\b", re.I)
OTHER_SCRIPT = re.compile(r"[^ -ɏḀ-ỿ€™•…]")


def clean(tags):
    """The name for the board, in Latin letters and without what is said about the place, or None."""
    for name in (tags["name"], tags.get("name:en", "")):
        name = unicodedata.normalize("NFC", name).translate(str.maketrans("‘’ʼ“”–— ", "'''\"\"-- "))
        if NOTICE.fullmatch(name.strip()) or ADDRESS.search(name) or RUDE.search(name):
            return None
        name = re.sub(r"\([^)]*\)?", " ", OTHER_SCRIPT.sub(" ", name))
        # "Patara - Oxford Circus" and "ICE - International Currency Exchange" have the first part on the board.
        first = re.split(r" +[-|/] +", name.strip(" -|/,"))[0]
        name = first if len(first) > 2 else name
        name = re.sub(r",? +(ltd|limited|plc)\.?$", "", re.sub(r"\s+", " ", name).strip(" -|/,"), flags=re.I)
        if re.search(r"[^\W_]", name):
            return name
    return None


def width(name):
    """How wide a name is for each metre of its capitals."""
    return sum(WIDTHS.get(unicodedata.normalize("NFD", letter)[0], OTHER) for letter in name) / TALL


def plain(street):
    """The name of a street without the signs that people write in different ways."""
    return re.sub(r"[^a-z0-9]", "", street.lower().replace("saint ", "st ").replace("&", "and"))


def numbers(text):
    """The house numbers in an address, such as 4, 6a or 10-14."""
    found = set()
    for part in re.split(r"[;,]", text or ""):
        ends = [int(number) for number in re.findall(r"\d+", part)]
        found |= set(range(ends[0], ends[1] + 1)) if len(ends) == 2 and 0 < ends[1] - ends[0] < 60 else set(ends)
    return found


def on_ground(tags):
    """Whether a shop is on the ground floor, or None where that is open, because some people count from 1."""
    levels = str(tags.get("level", tags.get("addr:floor", ""))).split(";")
    if tags.get("location") == "underground" or tags.get("indoor") == "yes" or str(tags.get("layer", 0))[0] == "-":
        return False
    if not levels[0] or any(re.fullmatch(r"0(\.0|\.5)?|G|ground", level.strip()) for level in levels):
        return True
    return None if levels == ["1"] else False


def shops(extract):
    """Every named shop, as (tags, point, OSM element)."""
    meals = " OR ".join(f"other_tags LIKE '%\"amenity\"%\"{meal}\"%'" for meal in MEALS)
    for layer, where in (("points", f"other_tags LIKE '%\"shop\"%' OR {meals}"),
                         ("multipolygons", f"shop IS NOT NULL OR amenity IN {MEALS}")):
        for tags, shape in read(extract, layer, f"name IS NOT NULL AND ({where})"):
            if tags.get("shop") not in (None, "no", "vacant") or tags.get("amenity") in MEALS:
                way = tags.get("osm_way_id")
                key = f"n{tags['osm_id']}" if layer == "points" else f"w{way}" if way else f"r{tags['osm_id']}"
                yield tags, s.point_on_surface(shape.buffer(0)) if shape.geom_type != "Point" else shape, key


class Front:
    """The ground floor of one row of the tiles, with its front walls."""
    def __init__(self, key, number, row, facade, corner, hidden):
        rings = [np.reshape(ring, (-1, 2)) * [1, -1] + corner for ring in row[0]]
        self.cell, self.number, self.hidden = key, number, hidden
        self.area = s.Polygon(rings[0], rings[1:]).buffer(0)
        self.base, top = row[3], row[2] - row[3]
        self.storey = facade[1][0][0] * row[9] if facade else min(GROUND, top)
        paint = row[10] if len(row) > 10 and row[10] else None
        self.sign = paint[1] if paint and paint[1] >= 0 and row[1] <= row[3] and self.storey > STOREY else None
        self.walls, wall = [], 0
        sides = row[8] if len(row) > 8 and isinstance(row[8], str) else ""
        for ring in rings:
            for a, b in zip(ring, np.roll(ring, -1, axis=0)):
                if (not sides or sides[wall] == "f") and np.linalg.norm(b - a) >= SHORT:
                    self.walls.append((wall, a, b))
                wall += 1


def fronts(path, key, corner, hidden):
    """The ground floors of a cell that somebody can stand in front of, and an STRtree of them."""
    near = json.loads(load(path))
    found = [Front(key, number, row, near[3][row[7]] if row[7] >= 0 else None, corner, number in hidden)
             for number, row in enumerate(near[1])
             if row[1] <= row[3] + 1 and row[2] - row[3] >= STOREY and len(row) > 8 and set(row[8] or "f") != {"p"}]
    found = [front for front in found if not front.area.is_empty]
    return found, s.STRtree([front.area for front in found])


class Streets:
    """The streets with a name, to ask which one a wall faces."""
    def __init__(self, extract):
        found = list(read(extract, "lines", "highway IS NOT NULL AND name IS NOT NULL"))
        self.names, self.lines = [tags["name"] for tags, _ in found], [line for _, line in found]
        self.tree, self.known = s.STRtree(self.lines), {}

    def facing(self, a, b):
        key = (*a, *b)
        if key not in self.known:
            middle, along, best = s.Point((a + b) / 2), (b - a) / np.linalg.norm(b - a), (np.inf, None)
            for i in self.tree.query(middle, predicate="dwithin", distance=STREET):
                at = self.lines[i].project(middle)
                p, q = (np.array(self.lines[i].interpolate(max(at + step, 0)).coords[0]) for step in (-3, 3))
                straight = abs((q - p) @ along) > .8 * np.linalg.norm(q - p) > 0
                best = min(best, (self.lines[i].distance(middle) + (0 if straight else ACROSS), self.names[i]))
            self.known[key] = best[1]
        return self.known[key]


def place(tags, point, near, streets):
    """The front of a shop and the wall for its name, as (front, wall, a, b), or why there is none."""
    if on_ground(tags) is False:
        return "on another floor"
    around = [front for front in near if front.area.dwithin(point, OUTSIDE)]
    inside = [front for front in around if front.area.dwithin(point, .01)]
    if not around:
        return "not at a building"
    front = min(inside or around, key=lambda front: front.area.area if inside else front.area.distance(point))
    if any(other.hidden for other in inside or [front]):
        return "on a model"
    walls = sorted(((s.LineString([a, b]).distance(point), wall, a, b, streets.facing(a, b))
                    for wall, a, b in front.walls), key=lambda row: row[:2])
    if not walls:
        return "at a building without a front"
    street = plain(tags.get("addr:street", ""))
    own = [row for row in walls if street and row[4] and plain(row[4]) == street]
    away, wall, a, b, facing = (own or walls)[0]
    if street and not own:
        return "not at a front on the street of the address"
    if away > DEEP:
        return "deep in a building"
    if not street and (not facing or any(row[4] != facing and row[0] < away + 2 for row in walls)):
        return "at a corner without an address"
    return front, wall, a, b


class Houses:
    """The house numbers of the buildings."""
    def __init__(self, extract):
        where = "building IS NOT NULL AND other_tags LIKE '%\"addr:housenumber\"%'"
        found = [(numbers(tags["addr:housenumber"]), plain(tags.get("addr:street", "")), shape.buffer(0))
                 for tags, shape in read(extract, "multipolygons", where) if "addr:housenumber" in tags]
        self.rows, self.tree = found, s.STRtree([shape for *_, shape in found])

    def refuse(self, tags, point):
        """Whether the building at a shop has another number."""
        own = numbers(tags.get("addr:housenumber"))
        here = self.tree.query(point, predicate="within")
        if not own or any(self.rows[i][0] & own for i in here):
            return False
        street = plain(tags.get("addr:street", ""))
        return len(here) > 0 or any(street and self.rows[i][1] == street and self.rows[i][0] & own
                                    for i in self.tree.query(point, predicate="dwithin", distance=40))


def sign(front, a, b, low, high, name, key):
    """The row of one sign, on the stretch of its wall from low to high, or None where the name does not fit."""
    along = (b - a) / np.linalg.norm(b - a)
    out = np.array([along[1], -along[0]])
    if front.area.contains(s.Point((a + b) / 2 + out * .05)):
        out = -out
    # From left to right, as somebody in the street sees it.
    if np.array([-out[1], out[0]]) @ along < 0:
        low, high, a, along = -high, -low, a, -along
    top, height = front.base + front.storey - HIGH, LOW - HIGH
    capital = min(CAPITAL * height, (high - low - 2 * EDGE) / width(name))
    if capital < SMALL or front.storey < STOREY:
        return None
    board, paint = -1, front.sign
    if paint is None:
        # A board of its own is only as wide as the name.
        middle, half = (low + high) / 2, capital * width(name) / 2 + EDGE
        low, high = middle - half, middle + half
        board = paint = BOARDS[zlib.crc32(key.encode()) % len(BOARDS)]
    bright = .3 * (paint >> 16) + .59 * (paint >> 8 & 255) + .11 * (paint & 255)
    ends = np.array([a + along * low, a + along * high]) + out * THICK
    return ends, top - height, height, board, DARK if bright > 120 else LIGHT, name, key


def main(extract, every):
    found = index(every)
    folders = {(col, row): OUT / found["pieces"][piece] for col, row, piece, *_ in found["cells"]}
    hidden = defaultdict(set)
    text = (OUT / "models.js").read_text()
    for row in json.loads(text[text.index("(") + 1:text.rindex(")")]):
        for key, rows in row[9].items():
            hidden[key] |= set(rows)
    for _, rows in packed(OUT, found):
        for key, numbers in rows.items():
            hidden[key] |= set(numbers)
    near, own, why = {}, defaultdict(list), Counter()
    streets, houses = Streets(extract), Houses(extract)
    for tags, point, key in shops(extract):
        x, y = np.array(point.coords[0])
        cells = {cell_of((x + dx, y + dy)) for dx in (-OUTSIDE, OUTSIDE) for dy in (-OUTSIDE, OUTSIDE)}
        if cell_of((x, y)) not in folders:
            continue
        for col, row in cells & folders.keys() - near.keys():
            near[col, row] = fronts(folders[col, row] / f"near_{col}_{row}.js", f"{col}_{row}",
                                    ORIGIN + np.multiply((col, row), CELL) * [1, -1], hidden[f"{col}_{row}"])
        around = [near[cell][0][i] for cell in sorted(cells & folders.keys())
                  for i in near[cell][1].query(point, predicate="dwithin", distance=OUTSIDE)]
        spot, name = place(tags, point, around, streets), clean(tags)
        if isinstance(spot, str):
            why[spot] += 1
        elif houses.refuse(tags, point):
            why["at another house number"] += 1
        elif not name:
            why["without a name for a board"] += 1
        else:
            front, wall, a, b = spot
            at = float(np.clip((np.array([x, y]) - a) @ (b - a) / np.linalg.norm(b - a), 0, np.linalg.norm(b - a)))
            unsure = on_ground(tags) is None
            own[front.cell, front.number, wall].append((at, name, key, front, a, b, unsure))

    signs = defaultdict(list)
    for (cell, *_), here in sorted(own.items()):
        # A shop on level 1 is most likely on the ground floor where no other shop has the same piece of a shopfront.
        below = [row for row in here if not row[6] or row[3].sign is not None and not any(
            abs(row[0] - other[0]) < ALONE for other in here if other is not row)]
        why["on another floor"] += len(here) - len(below)
        once = {name.lower(): row for row in sorted(below, key=lambda row: row[:3], reverse=True) for name in [row[1]]}
        here = sorted(once.values(), key=lambda row: row[:3])
        for i, (at, name, key, front, a, b, _) in enumerate(here):
            # Shops beside each other share the wall, each up to the middle between two of them.
            low = (here[i - 1][0] + at) / 2 if i else 0
            high = (here[i + 1][0] + at) / 2 if i + 1 < len(here) else float(np.linalg.norm(b - a))
            if high - low < LEAST and len(here) > 1:
                why["with too little of the front"] += 1
                continue
            middle = np.clip(at, low + min(REACH, (high - low) / 2), high - min(REACH, (high - low) / 2))
            row = sign(front, a, b, max(low, middle - REACH), min(high, middle + REACH), name, key)
            if row:
                signs[cell].append(row)
            else:
                why["with a name that does not fit"] += 1

    sizes = []
    for (col, row), folder in folders.items():
        corner, rows = ORIGIN + np.multiply((col, row), CELL) * [1, -1], []
        for ends, *heights, board, letters, name, key in signs[f"{col}_{row}"]:
            flat = np.rint((ends - corner) * [100, -100]).astype(int).ravel().tolist()
            rows.append([*flat, *(round(height * 100) for height in heights), board, letters, name, key])
        path = folder / f"shops_{col}_{row}.js"
        save(path, "shops", json.dumps(rows, separators=(",", ":"), ensure_ascii=False).encode())
        sizes.append(path.stat().st_size)
    path, value = OUT / "index.js", index(True) | {"shops": True}
    path.write_text(f"showMap({json.dumps(value, separators=(',', ':'))})\n")
    for reason, count in why.most_common():
        print(f"{count} names left out {reason}")
    print(f"{sum(map(len, signs.values()))} names on fronts, {sum(sizes) / 1e6:.2f} MB, "
          f"the largest {max(sizes) / 1e3:.0f} kB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extract", nargs="?", default="data/build/centre.osm.pbf")
    parser.add_argument("--all", action="store_true", help="write the cells of every piece")
    options = parser.parse_args()
    main(options.extract, options.all)
