"""Give every building a type, such as a pub or a Victorian terrace, and the look that goes with it.
overrides/docs/FACADES.md has the rules, and overrides/rules/building_types.json the looks."""

import json
import re
import zlib
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as s
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from building_styles import BASES, MATERIALS, TOPS, colour, material, number, shade, year
from sides import SIZES

NAMES = ("victorian", "terrace", "period", "shop", "outbuilding", "stucco", "office", "cafe", "estate", "mews",
         "mansion", "house", "flats", "pub", "school", "hotel", "church", "glass", "hospital", "corner_shop",
         "tower_flats", "theatre", "bank", "warehouse", "station", "semi")
SETTINGS = {"weight", "like", "wall", "floors", "bay", "panes", "frame", "surround", "first_surround", "base", "shop",
            "door", "ledges", "top", "roof", "bay_windows", "balcony", "pilasters", "gables", "chimneys", "corner_door",
            "loading_bay", "canopy", "bands", "panels", "strips", "garage", "reveal", "set_back_top", "wall_piers",
            "buttresses"}
# The older classes that overrides can still name, with the wall that each one asks for.
CLASSES = {"brick": ("period", "brick"), "stone": ("period", "stone"), "mixed": ("office", None)}
HEADS = {"square": 0, "arch": 1, "circle": 2, "segment": 3, "point": 4}
# Wall scans in buildingLayer order.
SCANS = {"brick": 1, "stone": 2, "concrete": 3, "stucco": 4, "render": 4}
WALLS = {"brick;stone": "brick", "limestone": "stone", "sandstone": "stone", "masonry": "stone", "plaster": "stucco"}
FLOOR = 3.3
# A detached house is like the semi-detached ones around it where so many of the nearest homes that touch another are of
# that type, and all of them are this near, in metres.
AMONG, MOST, AWAY = 20, 14, 200
# How wide one house of a terrace is.
HOUSE = {"victorian": 5.5, "terrace": 6.5, "stucco": 6.5, "semi": 6.8}
# The most houses in a short row of a suburb, and the greatest area, depth and height of each in metres.
SHORT, SEMI, DEEP, LOW = 4, 200, 11.5, 9.5
DOORS = ("single", "double", "arch")
PORCHES = ("none", "hood", "columns")
DORMERS = ("none", "gable", "arc", "flat")
SURROUNDS = ("none", "flat", "hood", "pediment", "segment", "mixed")
# The stone of a surround, and how thick a ledge is in metres.
PALE = 0xd9d2c3
LEDGE = .15

HOMES = {"house", "residential", "apartments", "terrace", "flats", "detached", "semidetached_house", "dormitory"}
HOUSES = {"house", "terrace", "detached", "semidetached_house"}
SMALL = {"garage", "garages", "shed", "hut", "kiosk", "greenhouse", "carport", "roof", "service", "toilets",
         "air_shaft", "houseboat", "boat"}
CHURCHES = {"church", "cathedral", "chapel", "synagogue", "mosque", "temple", "bell_tower"}
MEALS = {"cafe", "restaurant", "bar", "fast_food", "ice_cream"}
LOCAL = {"convenience", "newsagent", "laundry", "dry_cleaning", "alcohol", "supermarket", "greengrocer", "butcher",
         "bakery", "deli", "grocery"}


def load():
    """The looks of each type, the colour of a plain back wall, and the areas of the 1980s."""
    data = json.loads(Path("overrides/rules/building_types.json").read_text())
    types = data["types"]
    if set(types) != set(NAMES):
        raise ValueError(f"building_types.json: check the types {', '.join(sorted(set(types) ^ set(NAMES)))}")
    for name, entry in types.items():
        for look in entry["looks"]:
            if set(look) - SETTINGS:
                raise ValueError(f"building_types.json: {name} has unknown settings {set(look) - SETTINGS}")
    late = [s.box(*area) for area in data["late"].values()]
    return {name: [types[look["like"]]["looks"][0] | look if "like" in look else look for look in entry["looks"]]
            for name, entry in types.items()} | {"back": data["back"], "late": late}


def looks_at(kind, looks, polygon):
    """The looks that a building of a type can have at its place. Semi-detached houses of the 1980s have the last."""
    late = kind == "semi" and any(area.contains(polygon.centroid) for area in looks["late"])
    return looks[kind][-1:] if late else looks[kind]


def pick_types(rows, heights, uses, streets, stucco):
    """The type of each building, whether it stands in a stucco area, and a number for the row of homes that it belongs
    to. rows start with a polygon and its tags, uses are the mapped points and areas that say what goes on inside, and
    stucco holds the areas."""
    if not rows:
        return [], np.zeros(0, dtype=bool), np.zeros(0, dtype=int)
    shapes = np.array([row[0] for row in rows])
    tags = [row[1] for row in rows]
    count, area = len(rows), s.area(shapes)
    floors = np.array([row[2] or max(1, round((height - 1) / FLOOR)) for row, height in zip(rows, heights)])
    tree, inside = s.STRtree(shapes), s.point_on_surface(shapes)
    a, b = tree.query(shapes, predicate="dwithin", distance=.4)
    keep = (a != b) & (area[b] > 25)
    a, b = a[keep], b[keep]
    joined = np.bincount(a, minlength=count)

    within = [set() for _ in rows]
    small = [(t, g if g.geom_type == "Point" else g.representative_point()) for t, g in uses
             if g.area < 3000 and t.get("building", "no") == "no" and t.get("level", "0").split(";")[0] in ("0", "0.0")]
    for i, k in zip(*tree.query(np.array([g for _, g in small], dtype=object), predicate="within")):
        within[k] |= {(key, small[i][0][key]) for key in ("shop", "amenity") if small[i][0].get(key)}

    def covered(chosen):
        found = np.zeros(count, dtype=bool)
        found[s.STRtree(chosen).query(inside, predicate="within")[0]] = True
        return found

    estates = covered([g for t, g in uses if g.area and t.get("landuse") == "residential"
                       and ("Estate" in (t.get("name") or "") or t.get("residential") == "estate")])
    hospitals, schools = (covered([g for t, g in uses if g.area and t.get("amenity") == kind])
                          for kind in ("hospital", "school"))
    kinds = [t.get("building") or "yes" for t in tags]
    # A building=yes is likely to be a home where 4 of the 10 nearest buildings with a clear tag are.
    clear = np.array([k for k, kind in enumerate(kinds) if kind not in SMALL | {"yes", "construction"}])
    centres = s.get_coordinates(s.centroid(shapes))
    home = np.array([kind in HOMES for kind in kinds])
    likely = np.zeros(count, dtype=bool)
    if len(clear):
        near = cKDTree(centres[clear]).query(centres, k=min(11, len(clear)))[1].reshape(count, -1)
        others = clear[near] != np.arange(count)[:, None]
        likely = (home[clear[near]] & others & (others.cumsum(axis=1) <= 10)).sum(axis=1) >= 4

    # A pair of houses or a short row, in a street where most homes stand like that, belongs to a suburb.
    homely = (home | likely & np.array([kind == "yes" for kind in kinds])) & (area > 30) & (area < SEMI)
    linked = homely[a] & homely[b]
    rowed = connected_components(coo_matrix((np.ones(linked.sum()), (a[linked], b[linked])), shape=(count, count)))[1]
    length = np.bincount(rowed)[rowed]
    grouped = np.flatnonzero(homely & (length > 1) & (length <= SHORT))
    paired = np.zeros(count, dtype=bool)
    if len(grouped):
        with np.errstate(divide="ignore", invalid="ignore"):  # GEOS warns on axis-aligned edges.
            box = s.get_coordinates(s.oriented_envelope(shapes[grouped])).reshape(-1, 5, 2)
        shallow = np.linalg.norm(np.diff(box[:, :3], axis=1), axis=2).max(axis=1) <= DEEP
        # Older pairs have a long wing at the back, and so do most of their neighbours.
        around = cKDTree(centres[grouped]).query(centres[grouped], k=min(11, len(grouped)))[1].reshape(len(grouped), -1)
        paired[grouped] = shallow & (shallow[around].mean(axis=1) > .8)

    # The wall of a terrace, from its own tag, then the row, then the nearest tagged houses, then the stucco areas.
    own = [WALLS.get(material(t, "building"), material(t, "building")) for t in tags]
    district = np.zeros(count, dtype=bool)
    district[s.STRtree(stucco).query(s.centroid(shapes), predicate="within")[0]] = True
    beside = [[] for _ in rows]
    for i, k in zip(a, b):
        beside[i].append(k)
    tagged = np.array([k for k in range(count) if own[k] and home[k]], dtype=int)
    houses = cKDTree(centres[tagged]) if len(tagged) else None
    street_tree = s.STRtree([line for _, line in streets])

    def wall(k):
        if own[k]:
            return own[k]
        seen, edge, found = {k}, [k], []
        for _ in range(4):
            edge = [j for i in edge for j in beside[i] if j not in seen and not seen.add(j)]
            found += [own[j] for j in edge if own[j]]
        if not found and houses:
            away, i = houses.query(centres[k], k=min(3, len(tagged)), distance_upper_bound=60)
            found = [own[tagged[j]] for d, j in zip(np.atleast_1d(away), np.atleast_1d(i)) if np.isfinite(d)]
        return Counter(found).most_common(1)[0][0] if found else "stucco" if district[k] else "brick"

    def street(k):
        if tags[k].get("addr:street"):
            return tags[k]["addr:street"]
        i = street_tree.nearest(shapes[k])
        return streets[i][0] if i is not None else ""

    def choose(k):
        t, kind, size, height, storeys = tags[k], kinds[k], area[k], heights[k], floors[k]
        name, amenity, built = t.get("name") or "", t.get("amenity"), year(t)
        named = t.get("map:building:class")
        if named in NAMES or named in CLASSES:
            return CLASSES[named][0] if named in CLASSES else named
        shops = {value for key, value in within[k] if key == "shop"} | ({t["shop"]} if t.get("shop") else set())
        places = {value for key, value in within[k] if key == "amenity"}
        meals = (places | {amenity}) & MEALS
        if kind in CHURCHES or kind == "yes" and amenity == "place_of_worship":
            return "church"
        if kind == "train_station" or t.get("railway") == "station":
            return "station"
        if kind in SMALL and height < 12:
            return "outbuilding"
        if amenity in ("theatre", "cinema") or (
                places & {"theatre", "cinema"} and size > 300 and not home[k] and kind != "office"):
            return "theatre"
        if "hospital" in (kind, amenity) or size > 200 and not home[k] and hospitals[k]:
            return "hospital"
        if kind in ("school", "kindergarten") or kind == "yes" and size > 80 and schools[k]:
            return "school"
        if size < 30 or height < 4:
            return "outbuilding"
        if "pub" in (kind, amenity) or (
                "pub" in places and size < 700 and storeys <= 10 and kind not in ("office", "hotel")):
            return "pub"
        if kind == "hotel" or t.get("tourism") == "hotel" and size > 250:
            return "hotel"
        if amenity == "bank" or "bank" in places and size < 900 and storeys <= 10:
            return "bank"
        if kind in ("warehouse", "industrial"):
            return "warehouse"
        if height >= 60 or storeys >= 18:
            if home[k] or estates[k]:
                return "tower_flats"
            if built and built < 1935 or not built and (t.get("heritage") or t.get("listed_status")):
                return "period"
            return "office" if own[k] in ("brick", "stone") else "glass"
        if own[k] == "glass":
            return "glass"
        if size < 600 and storeys <= 7 and (kind == "retail" or shops or meals):
            if shops & LOCAL and joined[k] <= 1:
                return "corner_shop"
            return "cafe" if meals and not shops else "shop"
        if home[k] and kind not in HOUSES and (kind != "residential" or size > 280):
            if estates[k]:
                return "estate"
            if re.search("Mansions|Chambers", name):
                return "mansion"
            if built and built >= 1980:
                return "flats"
            if re.search("(House|Tower|Point|Heights|Walk)$", name) and storeys >= 3 and joined[k] <= 1:
                return "estate"
            if size >= 200 or not joined[k]:
                # Mansion blocks are older than the first towers.
                if height >= 36 or storeys > 10:
                    return "tower_flats"
                if joined[k] and storeys >= 5 or re.search("(Court|Gardens|Lodge)$", name):
                    return "mansion"
                return "estate" if joined[k] <= 1 and storeys >= 4 else "flats"
        if estates[k] and size > 120:
            return "estate"
        if home[k] or kind == "yes" and likely[k] and joined[k] and size <= 260 and height <= 22:
            if paired[k] and height <= LOW and not district[k] and not (built and built < 1919):
                return "semi"
            if kind == "detached" or not joined[k]:
                return "house"
            if height < 10 and kind != "terrace" and re.search(r"\b(Mews|Yard|Stables|Cottages)\b", street(k)):
                return "mews"
            if wall(k) == "stucco":
                return "stucco"
            return "terrace" if built and built < 1840 or storeys >= 4 and height >= 12.5 else "victorian"
        if built and built >= 1935:
            return "office"
        if (t.get("heritage") or t.get("listed_status") or own[k] == "stone" or built
                or joined[k] and height <= 30 and size <= 1200):
            return "period"
        return "outbuilding" if size < 150 and height < 6 else "office"

    result = [choose(k) for k in range(count)]
    fixed = np.array(["map:building:class" in t for t in tags])
    # Both halves of a pair are of the same type, and so is a short row.
    halves = np.array([kind == "semi" for kind in result])
    share = np.bincount(rowed, halves) / np.bincount(rowed, homely).clip(1)
    for k in np.flatnonzero(homely & (share[rowed] > 0) & ~fixed):
        if result[k] in ("semi", "victorian", "terrace", "mews"):
            result[k] = "semi" if share[rowed[k]] >= .5 else "victorian"
    # A detached house among them is from the same time.
    halves = np.array([kind == "semi" for kind in result])
    touching = np.flatnonzero(homely & (length > 1))
    alone = np.array([k for k in range(count) if result[k] == "house" and not district[k] and heights[k] <= LOW], int)
    alone = alone[~fixed[alone]]
    if len(touching) >= AMONG and len(alone):
        away, around = cKDTree(centres[touching]).query(centres[alone], k=AMONG)
        alone = alone[(away[:, -1] <= AWAY) & (halves[touching][around].sum(axis=1) >= MOST)]
        for k in alone:
            box = s.get_coordinates(s.oriented_envelope(shapes[k]))[:3]
            if np.linalg.norm(np.diff(box, axis=0), axis=1).min() <= DEEP:
                result[k] = "semi"
    # Some whole blocks of stucco houses are mapped as one outline.
    for k in np.flatnonzero(district & ~fixed):
        if (result[k] in ("period", "office", "flats", "mansion", "estate") and kinds[k] in ("yes", "residential")
                and not (tags[k].get("name") or own[k] or year(tags[k])) and 7.6 <= heights[k] <= 24):
            result[k] = "stucco"
    # Every terrace in a row gets the more common of its two types.
    old = np.array([kind == "terrace" for kind in result])
    terraced = old | np.array([kind == "victorian" for kind in result])
    pair = terraced[a] & terraced[b]
    row = connected_components(coo_matrix((np.ones(pair.sum()), (a[pair], b[pair])), shape=(count, count)))[1]
    most = np.bincount(row[old], minlength=count) * 2 > np.bincount(row[terraced], minlength=count)
    for k in np.flatnonzero(terraced & ~fixed):
        result[k] = "terrace" if most[row[k]] else "victorian"
    return result, district, rowed


def read_floors(text):
    """The floors listed in map:floors, as (height, window height, window width, head), with None where left out."""
    result = []
    for floor in filter(None, text.split(";")):
        high, *rest = floor.split("/")
        window, width, head, *more = (*rest, None, None, None)
        if any(more) or head and head not in HEADS:
            raise ValueError("map:floors lists height/window height/window width/head")
        high, window, width = (float(value) if value else None for value in (high, window, width))
        if not high or not 1 <= high <= 20 or window and not 0 < window < high or width and not 0 < width <= 20:
            raise ValueError("map:floors has a size out of range")
        result.append((high, window, width, head))
    return result


def rises(kind, tags, part, height, body):
    """The type of a tall part that rises well above the body of its building, or None if it keeps the look of the
    rest. A church tower or the tower of a grand old building belongs to the rest."""
    if (kind in ("church", "station", "theatre", "hospital", "school", "hotel", "warehouse", "period", "glass")
            or "map:building:class" in tags or height < 25 or height < 1.5 * body):
        return None
    if kind in ("estate", "tower_flats") or {tags.get("building"), part.get("building:part")} & HOMES:
        return "tower_flats"
    return "office" if height < 60 or material(part, "building") else "glass"


def read_ledges(text):
    """The ledges listed in map:ledges, as (floor, depth). A negative floor counts from the top."""
    result = []
    for ledge in filter(None, text.split(";")):
        floor, _, depth = ledge.partition(":")
        if not re.fullmatch(r"-?[1-9]\d?", floor) or not re.fullmatch(r"\d*\.?\d+", depth) or float(depth) > 1.5:
            raise ValueError("map:ledges lists floor:depth, with a depth up to 1.5 m")
        result.append((int(floor), float(depth)))
    return result


def grand(kind, tags, area, precinct):
    """Whether a building was made to be seen from every side: a church, a palace, a museum or a big listed one.
    precinct says that it is joined to a cathedral or an abbey."""
    if kind == "church" or precinct:
        return True
    if kind not in ("period", "office", "station", "theatre", "hospital", "school", "hotel", "bank", "warehouse"):
        return False
    return (tags.get("building") in ("palace", "castle", "museum", "government", "public", "civic")
            or tags.get("tourism") in ("museum", "gallery") or tags.get("historic") in ("castle", "palace")
            or area > 1500 and any(tags.get(key) for key in ("heritage", "listed_status")))


def pale(value):
    """Whether a mapped colour is too light for brick."""
    paint = colour(value)
    return paint is not None and .2126 * (paint >> 16) + .7152 * (paint >> 8 & 255) + .0722 * (paint & 255) > 165


class Look:
    """One look of a type, with everything that a seed decides settled. key names the building, and likely is what its
    walls are probably made of, or None."""
    def __init__(self, kind, looks, key, tags, likely):
        self.kind, self.key = kind, key
        # Backs of brick, stone and stucco houses are in plain stock brick.
        self.stock = -int(looks["back"][1:], 16)
        looks = looks[kind]
        mapped = material(tags, "building")
        mapped = CLASSES.get(tags.get("map:building:class"), (None, None))[1] or WALLS.get(mapped, mapped)
        # Every look of a semi-detached house can stand beside every other.
        wanted = {mapped} if mapped else {None if kind == "semi" else likely}
        if not mapped and not likely and pale(tags.get("building:colour", "")):
            wanted = {"stone", "stucco"}
        looks = [look for look in looks if look["wall"]["material"] in wanted] or looks
        at = self.draw("look") % sum(look["weight"] for look in looks)
        for look in looks:
            at -= look["weight"]
            if at < 0:
                break
        self.look = look

    def draw(self, what):
        return zlib.crc32(f"{self.key} {what}".encode())

    def one_of(self, what, colours):
        return int(colours[self.draw(what) % len(colours)][1:], 16)

    def style(self, tags, parent, roof):
        """The pooled record of a wall. Engine reads the windows from the facade, so they stay 0 here."""
        look, values = self.look, parent | tags
        painted = next((paint for source in (tags, parent) for key in ("building:colour", "building:facade:colour")
                        if (paint := colour(source.get(key, ""))) is not None), None)
        mapped = material(tags, "building") or material(parent, "building")
        wall, scan = -self.one_of("wall", look["wall"]["colours"]), look["wall"]["material"]
        if mapped and WALLS.get(mapped, mapped) != scan:
            scan = WALLS.get(mapped, mapped)
            wall = shade(-MATERIALS[mapped], SCANS.get(scan)) if mapped in MATERIALS else wall
        base, top = look.get("base") or {"type": "plain"}, look["top"]
        kind = BASES.index(values.get("map:base:type", base["type"]))
        height = float(values.get("map:base:height", base.get("height", 0))) if kind < 2 else 0
        cols, rows = map(int, self.panes(values))
        glass, frame = colour(values.get("window:colour", "")), colour(values.get("window:frame:colour", ""))
        return (wall if painted is None else shade(painted, SCANS.get(scan)), roof,
                min(float(values.get("map:bay:width", look["bay"])), 7.9), 0, 0, 0, 0, cols, rows, kind,
                min(height, 2.55), TOPS.index(values.get("map:top:type", top["type"])),
                float(values.get("map:top:height", top["height"])), 0x46545c if glass is None else glass,
                int(look["frame"][1:], 16) if frame is None else frame, 0, 0, -1, int(mapped == "brick;stone"),
                SCANS.get(scan, 0), 0)

    def back(self, values, front, stately):
        """The wall of a side that faces no street. Its windows are smaller, by the two shares after the bay. A stately
        building has the same wall all round."""
        mapped = material(values, "map:back")
        paint, scan = front[0], front[19]
        if mapped:
            scan = SCANS.get(WALLS.get(mapped, mapped), 0)
            paint = shade(-MATERIALS.get(mapped, abs(paint)), scan)
        # The gap beside a pair of houses shows its sides from the street.
        elif scan in (1, 2, 4) and not stately and self.kind != "semi":
            paint, scan = self.stock, 1
        painted = colour(values.get("map:back:colour", ""))
        small = (float(values["map:back:window:ratio"]) if "map:back:window:ratio" in values else .5) ** .5
        return (paint if painted is None else shade(painted, scan), 0, front[2], round(small, 2), round(small, 2),
                0, 0, *front[7:9], 0, 0, 0, 0, *front[13:15], 0, 0, -1, 0, scan, 0)

    def stack(self, values):
        """The width of one house, for a building with chimneys, or None. Only a terrace has several houses. A pair of
        houses shares one stack in the middle."""
        if values.get("map:chimneys", "yes" if self.look.get("chimneys") else "no") == "no":
            return None
        return "middle" if self.kind == "semi" else HOUSE.get(self.kind, 0)

    def door(self, values):
        """What the main door looks like, or None. house is the width of one house, where an outline can hold a row."""
        usual = self.look["door"]
        kind = values.get("map:door", usual["type"])
        if kind == "no":
            return None
        kind = DOORS.index(kind)
        painted = colour(values.get("map:door:colour", ""))
        return {"type": kind, "colour": self.one_of("door", usual["colours"]) if painted is None else painted,
                "steps": int(values.get("map:door:steps", usual["steps"])),
                "porch": PORCHES.index(values.get("map:door:porch", usual["porch"])),
                "width": float(values.get("map:door:width", SIZES[kind][0])),
                "height": float(values.get("map:door:height", SIZES[kind][1])),
                "bay": int(values.get("map:door:bay", 0)), "corner": bool(self.look.get("corner_door")),
                "garages": values.get("building") in ("garage", "garages", "carport"),
                "garage": self.kind != "outbuilding" and self.draw("garage") % 100 < 100 * self.look.get("garage", 0),
                "house": HOUSE.get(self.kind), "homes": 0}

    def tiles(self):
        """The colour of the roof, where the look has its own."""
        colours = self.look["roof"].get("colours")
        return self.one_of("roof", colours) if colours else None

    def bays(self):
        """Whether the building has bay windows that are drawn as parts of it."""
        wanted = self.look.get("bay_windows") if self.kind == "semi" else None
        return bool(wanted) and self.draw("bays") % 100 < 100 * wanted["share"]

    def panes(self, values):
        mapped = values.get("window:panes", "")
        return (mapped if re.fullmatch(r"[1-9]x[1-9]", mapped) else self.look["panes"]).split("x")

    def facade(self, values, style, floors, tall, steep=0):
        """The windows of a front of so many floors, and its ground floor. steep is the height of a mansard, where
        dormers stand. See FACADES.md for the layout."""
        look = self.look
        names = ["ground", "first", *["middle"] * (floors - 3), "top"] if floors > 2 else ["ground", "top"][:floors]
        rows = [look["floors"][name] for name in names]
        listed = read_floors(values.get("map:floors", ""))
        if listed:
            listed = (listed + [listed[-1]] * floors)[:floors]
            rows = [(high, width or row[1], window / high if window else row[2], head or row[3])
                    for (high, window, width, head), row in zip(listed, rows)]
        shares = [round(row[0] / sum(row[0] for row in rows), 4) for row in rows]
        shares[-1] = round(1 - sum(shares[:-1]), 4)
        shape = values.get("window:shape") or values.get("window:top:shape")
        arched = shape in ("arc", "semicircular") or not shape and values.get("map:window:pattern") == "arch"
        result = []
        for share, (_, width, part, head) in zip(shares, rows):
            if look.get("strips") and not listed:
                width = 99
            if values.get("map:window:pattern"):
                width = 99 if values["map:window:pattern"] == "ribbon" else min(width, .8 * style[2])
            if number(values.get("window:height")):
                part = min(number(values["window:height"]) / (share * tall), .95)
            if "map:window:ratio" in values:
                width = min(float(values["map:window:ratio"]) * style[2] / part, .95 * style[2])
            if number(values.get("window:width")):
                width = number(values["window:width"])
            head = 2 if shape == "circle" else 1 if arched else HEADS[head]
            result.append([share, round(width, 2), round(part, 3), round((1 - part) / 2, 3), head])
        kind, paint, scan, stall = style[9], -1, 0, 0
        if kind == 3:
            stall = float(values.get("map:shop:stall", look.get("shop", {}).get("stall", 0)))
            paint = colour(values.get("map:shop:frame:colour", ""))
            if paint is None:
                paint = self.one_of("base", look["shop"]["frames"]) if "shop" in look else 0x2b3a35
        elif kind > 1:
            colours = (look.get("base") or {}).get("colours")
            if colours:
                paint, scan = self.one_of("base", colours), 2 if kind == 2 else 0
                scan = SCANS.get(look["base"].get("material"), scan)
            elif kind == 4:
                paint = 0x4a4e51
            mapped = material(values, "map:base")
            if mapped:
                scan = SCANS.get(WALLS.get(mapped, mapped), 0)
                paint = shade(MATERIALS.get(mapped, 0xbcb5a9), scan)
            if (painted := colour(values.get("map:base:colour", ""))) is not None:
                paint = shade(painted, scan)
        opening = values.get("map:base:opening", "arch" if result[0][4] == 1 else "square")
        result[0][4] = int(opening == "arch") if "map:base:opening" in values else result[0][4]
        return [0, result, [kind, paint, scan, int(opening == "arch"), stall], self.ledges(values, style, floors),
                self.surrounds(values, kind, floors), 0, self.dormers(values, steep), []]

    def dormers(self, values, steep):
        kind = values.get("map:dormer", self.look["roof"].get("dormer") or "none")
        if kind == "none" or steep < 1.5:
            return 0
        return [DORMERS.index(kind), int(values.get("map:dormer:every", 1)), 1.2, round(min(1.4, steep - .4), 1)]

    def ledges(self, values, style, floors):
        """The ledges and the cornice of a front. Each sits at the top of its floor, and the last floor has the
        cornice, as thick as the top of the wall is high."""
        found = {}
        for floor, depth in read_ledges(values.get("map:ledges", self.look.get("ledges", ""))):
            floor += floors if floor < 0 else 0
            if 0 < floor < floors:
                found[floor] = [floor, depth, LEDGE, 0]
        depth = float(values.get("map:top:depth", self.look["top"]["depth"]))
        if style[11] and style[12] and depth:
            found[floors] = [floors, depth, style[12], int(values.get("map:top:brackets") == "yes")]
        return [found[floor] for floor in sorted(found)]

    def surrounds(self, values, base, floors):
        """What frames the windows of each floor. A dressed ground floor has none of its own."""
        kinds = [self.look["surround"]] * floors
        if floors > 1:
            kinds[1] = self.look["first_surround"]
        if "map:window:surround" in values:
            chosen = {int(floor) for floor in values.get("map:window:surround:floors", "2").split(";")}
            kinds = [values["map:window:surround"] if floor + 1 in chosen else "flat" for floor in range(floors)]
        if base > 1:
            kinds[0] = "none"
        if set(kinds) == {"none"}:
            return []
        paint = colour(values.get("map:window:surround:colour", ""))
        return [[SURROUNDS.index(kind), PALE if paint is None else paint] for kind in kinds]

    def paint(self, values, style):
        """The sign and awning of a shop, and the sign of a pub, or 0 where there is none."""
        if style[9] == 6 and "colours" in self.look.get("base", {}):
            return [-1, self.one_of("sign", self.look["base"]["colours"]), -1, -1]
        if style[9] != 3:
            return 0
        shop = self.look.get("shop", {"signs": ["#2b3a35"], "awning": 0})
        sign = colour(values.get("map:shop:sign:colour", ""))
        awning = values.get("map:shop:awning")
        if awning is None:
            shown = self.draw("awning") % 100 < 100 * shop["awning"]
            awning = self.one_of("awning colour", shop["signs"]) if shown else -1
        else:
            awning = -1 if awning == "no" else colour(awning)
        return [-1, self.one_of("sign", shop["signs"]) if sign is None else sign, awning, -1]


def dress(look, plain, tags, parent=None):
    """The style of a building or part, with the usual finish of its pitched roof, or None where it has no floors
    of windows. plain is what building_styles.py makes of it, which such a wall keeps."""
    name, _, style = plain
    values = (parent or {}) | tags
    if (name == "monument" or not style[3] or material(tags, "building") == "glass"
            or values.get("map:window:pattern") in ("curtain", "clerestory") or values.get("window") == "display_window"
            or look.kind == "glass"):
        return None
    return look.style(tags, parent or {}, style[1])


def storeys(kind, tall, floors, storey, values):
    """How many floors of windows fit a front."""
    if kind == "church":
        return 1 if tall <= 12 else max(2, round(tall / 9))
    if kind == "semi":
        return max(1, round(tall / 2.7))
    if "map:storey:height" in values:
        return max(1, round(tall / float(values["map:storey:height"])))
    # Beyond these heights the floor count is wrong, or the survey shows something else. A palace can have both mapped.
    if floors and 2.2 <= tall / floors <= (9 if number(values.get("height")) else 5.5):
        return max(1, int(floors))
    return max(1, round(tall / (storey if 2.2 <= storey <= 5.5 else FLOOR)))
