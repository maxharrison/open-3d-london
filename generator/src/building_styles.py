"""Resolve OSM and local facade tags before batching the City into one mesh."""

import re
from datetime import date


def preset(wall, roof, pattern, panes, bay, storey, ratio, base, base_height, top, top_height):
    return {"building:colour": wall, "roof:colour": roof, "map:window:pattern": pattern,
            "window:panes": panes, "map:bay:width": bay, "map:storey:height": storey,
            "map:window:ratio": ratio, "map:base:type": base, "map:base:height": base_height,
            "map:top:type": top, "map:top:height": top_height}


# Target bay and storey pitches in metres, then the glazed fraction of a bay.
PRESETS = {
    "plain": preset(0xbcb5a9, 0x888783, "punched", "1x1", 2.8, 3.4, .28, "plain", .45, "parapet", .25),
    "glass": preset(0x8099a6, 0x838e94, "curtain", "1x1", 1.5, 3.9, .78, "lobby", 4.5, "fascia", .4),
    "stone": preset(0xd5ccbb, 0x767e83, "punched", "2x1", 3.15, 3.8, .34, "rusticated", 4.2, "cornice", .65),
    "brick": preset(0xa35d48, 0x565e67, "sash", "2x2", 2.55, 3.45, .31, "plinth", .65, "cornice", .45),
    "terrace": preset(0xac9066, 0x555d66, "sash", "3x2", 2.35, 3.1, .26, "plinth", .75, "parapet", .55),
    "church": preset(0xd8d0bf, 0x818c94, "arch", "2x3", 5.2, 8, .16, "plinth", 1.2, "cornice", .8),
    "monument": preset(0xd6cdb9, 0xbcb6aa, "none", "1x1", 3, 3.4, 0, "plinth", .9, "cap", .55),
    "mixed": preset(0xb9b4a8, 0x878984, "ribbon", "2x1", 3, 3.2, .43, "lobby", 3.6, "parapet", .35),
    "warehouse": preset(0x865c49, 0x768086, "multi", "4x3", 4.2, 4.5, .38, "loading", 4, "fascia", .3),
    "station": preset(0x59666a, 0x788386, "clerestory", "4x2", 5.5, 6, .32, "plinth", 1.5, "fascia", .6),
}
# Opening height as a fraction of one storey and default divisions for a pattern override.
PATTERNS = {"none": (0, "1x1"), "punched": (.6, "1x1"), "curtain": (.9, "1x1"), "sash": (.7, "2x2"),
            "arch": (.68, "2x3"), "ribbon": (.65, "2x1"), "multi": (.62, "4x3"), "clerestory": (.42, "4x2")}
BASES = ("plain", "plinth", "rusticated", "shopfront", "lobby", "loading", "pubfront")
TOPS = ("none", "parapet", "cornice", "fascia", "cap")
BRICK = {"red": 0xa35d48, "stock": 0xac9066, "brown": 0x88614d}
MATERIALS = {
    "brick": BRICK["red"], "brick;stone": BRICK["red"], "stone": 0xd5ccbb, "limestone": 0xdad1bf,
    "sandstone": 0xd3b898, "masonry": 0xc3b6a1, "plaster": 0xe1dacb, "timber_framing": 0xb8a68e,
    "concrete": 0xbcb9b0, "glass": 0x8099a6, "metal": 0x838e94, "copper": 0x72978a,
    "lead": 0x767e83, "slate": 0x565e67, "plants": 0x728558, "gold": 0xe3b746,
}
ROOFS = MATERIALS | {
    "concrete": 0x888783, "glass": 0x93a6aa, "stone": 0xbcb6aa, "gravel": 0x87847c,
    "bitumen": 0x525558, "paving": 0xa39e91, "tile": 0x9c5940, "zinc": 0x858f91,
}
ROOF_ALIASES = {
    "ballast": "gravel", "asphalt": "bitumen", "tar_paper": "bitumen", "membrane": "bitumen",
    "paving_stones": "paving", "tiles": "tile", "roof_tiles": "tile", "clay_tiles": "tile", "clay": "tile",
    "grass": "plants", "green_roof": "plants", "sedum": "plants", "vegetation": "plants",
}
ROOF_FINISHES = ("plain", "gravel", "bitumen", "paving", "plants", "slate", "tile", "metal", "glass")
COLOURS = {
    "white": 0xe8e6df, "black": 0x34373a, "grey": 0xa7a7a3, "lightgrey": 0xcccac6, "darkgrey": 0x616568,
    "brown": 0x916b53, "lightbrown": 0xb79474, "darkbrown": 0x694a39, "yellowbrown": 0xad8959,
    "red": 0xa84f41, "brickred": BRICK["red"], "darkred": 0x823f37, "cream": 0xe4d8bb,
    "yellow": 0xe2c155, "khaki": 0xbcb184, "darkkhaki": 0x998f67, "green": 0x577968,
    "lightgreen": 0x91ad8d, "blue": 0x648aa4,
}


def number(value):
    value = (value or "").removesuffix("m").strip()
    return float(value) if value.replace(".", "", 1).isdigit() else 0


def colour(value):
    value = value.strip()
    if re.fullmatch("#[0-9a-fA-F]{6}", value):
        paint = int(value[1:], 16)
    else:
        paint = COLOURS.get(re.sub("[-_ ]", "", value.lower()).replace("gray", "grey"))
    if paint is None:
        return None
    # Mapped near-white reads as glare in sunlight, so cap luminance at weathered stone.
    rgb = [paint >> 16, paint >> 8 & 255, paint & 255]
    scale = min(1, 196 / (.2126 * rgb[0] + .7152 * rgb[1] + .0722 * rgb[2] or 1))
    return sum(round(c * scale) << shift for c, shift in zip(rgb, (16, 8, 0)))


def shade(paint, scan):
    """Sunlight makes these scans brighter than a mapped colour, so darken it. building_types.json has this already."""
    factors = {1: (.84, .87, .92), 3: (.84, .84, .84)}.get(scan, (1, 1, 1))
    rgb = (abs(paint) >> 16, abs(paint) >> 8 & 255, abs(paint) & 255)
    dark = sum(round(c * factor) << shift for c, factor, shift in zip(rgb, factors, (16, 8, 0)))
    return dark if paint > 0 else -dark


def material(tags, surface):
    value = tags.get(surface + ":material")
    if not value:
        value = tags.get("building:facade:material" if surface == "building" else "roof:surface")
    value = (value or "").strip().lower().replace("; ", ";")
    return ROOF_ALIASES.get(value, value) if surface == "roof" else value


def roof_finish(tags, parent, name, style, pitched, seed, usual=None, paint=None):
    """Keep explicit paint and choose the scan once the actual roof shape is known. usual is the finish of a
    pitched roof on this type of building, and paint its colour where that is not the one of the finish."""
    mat = material(tags, "roof") or material(parent, "roof")
    if not mat and name != "monument":
        if usual:
            mat = usual if pitched else "bitumen"
        elif name in ("church", "stone"):
            mat = "lead"
        elif pitched and name in ("glass", "warehouse", "station"):
            mat = "zinc"
        elif pitched:
            mat = "tile" if seed % 4 == 0 else "slate"
        elif name in ("brick", "terrace", "warehouse"):
            mat = "bitumen"
        else:
            mat = ("gravel", "bitumen", "gravel", "paving", "gravel")[seed % 5]
    scan = {"copper": "metal", "lead": "metal", "zinc": "metal", "concrete": "paving"}.get(mat, mat)
    covering = -ROOFS[mat] if style[1] < 0 and mat in ROOFS else style[1]
    if style[1] < 0 and paint is not None and mat == usual:
        covering = -paint
    return mat, (style[0], covering, *style[2:], ROOF_FINISHES.index(scan) if scan in ROOF_FINISHES else 0)


def finish(tags, parent, surface, name):
    own, inherited = material(tags, surface), material(parent, surface)
    key = surface + ":colour"
    for source in (tags, parent):
        if source is parent and own and own != inherited:
            break
        paint = colour(source.get(key, ""))
        if paint is None and surface == "building":
            paint = colour(source.get("building:facade:colour", ""))
        if paint is not None:
            return paint
    # Only inferred colours (negative) get a small seeded variation in the viewer.
    mat = own or inherited
    if surface == "building" and (mat in ("brick", "brick;stone") or (not mat and name in ("brick", "terrace"))):
        brick = tags.get("map:brick:type") or parent.get("map:brick:type")
        return -BRICK[brick or ("stock" if name == "terrace" else "red")]
    palette = MATERIALS if surface == "building" else ROOFS
    return -palette.get(mat, PRESETS[name][key])


def year(tags):
    years = set()
    for key in ("start_date", "building:start_date", "year_of_construction"):
        value = tags.get(key)
        if not value:
            continue
        if re.fullmatch(r"\d{4}", value):
            years.add(int(value))
        elif re.fullmatch(r"\d{4}-\d\d-\d\d", value):
            try:
                years.add(date.fromisoformat(value).year)
            except ValueError:
                return None
        else:
            return None
    return years.pop() if len(years) == 1 else None


def building_use(tags):
    kind = tags.get("building:part")
    if kind in (None, "yes", "no"):
        kind = tags.get("building")
    if kind == "construction":
        kind = tags.get("construction")
    if kind in ("air_vent", "vent_shaft"):
        return "air_shaft"
    if kind in (None, "yes"):
        return tags.get("building:use") or ("office" if tags.get("office") else "yes")
    return kind


def building_class(tags, parent, parent_class):
    kind = building_use(tags)
    if tags.get("map:building:class") in PRESETS:
        return tags["map:building:class"]
    # What stands on the pier of a bridge is not a pier.
    if parent.get("bridge:support"):
        parent_class = None
    if (kind in ("column", "monument", "ruins") or tags.get("man_made") in ("column", "obelisk", "chimney")
            or tags.get("historic") in ("monument", "memorial", "tomb", "city_gate", "ruins", "statue", "pillory")
            or tags.get("tourism") == "artwork" or tags.get("memorial")
            or tags.get("tower:type") == "monument" or tags.get("bridge:support")):
        return "monument"
    if kind == "roof":
        return parent_class or "plain"
    if kind in ("air_shaft", "elevator"):
        return "plain"
    if parent.get("map:building:class") in PRESETS or parent_class in ("church", "monument", "station", "warehouse"):
        return parent_class
    if (kind in ("church", "cathedral", "chapel", "synagogue", "bell_tower", "churchtower")
            or tags.get("tower:type") in ("bell_tower", "churchtower") or tags.get("historic") == "church"
            or (kind == "yes" and tags.get("amenity") == "place_of_worship")):
        return "church"
    if kind == "train_station" or tags.get("railway") == "station":
        return "station"
    if kind in ("industrial", "warehouse", "shed"):
        return "warehouse"
    mat = material(tags, "building")
    if mat == "glass":
        return "glass"

    context = parent | tags
    arch = context.get("building:architecture")
    built = year(context)
    protected = context.get("heritage") or context.get("listed_status")
    height, levels = number(tags.get("height")), number(tags.get("building:levels"))
    modern = arch in ("modernism", "modern", "postmodern", "high-tech")
    domestic = kind in ("house", "terrace")
    if (not mat and not protected and (not arch or modern) and (not built or built >= 1945)
            and ((arch == "high-tech" and kind == "office")
                 or (kind in ("commercial", "office") and (height >= 60 or levels >= 15)))):
        return "glass"
    if domestic and (arch in ("georgian", "georgian architecture") or (not arch and built and 1714 <= built <= 1836)):
        return "terrace"
    stock = domestic or kind in ("commercial", "residential", "apartments", "retail")
    if mat in ("brick", "brick;stone") or (stock and not mat and not arch and built
            and 1837 <= built <= 1914 and levels <= 6 and height <= 24):
        return "brick"
    classical = arch in ("classicism", "classical", "georgian architecture", "baroque")
    if (mat in ("stone", "limestone", "sandstone") or (classical and kind in ("public", "government", "civic"))
            or (kind == "office" and (classical or mat == "masonry" or (protected and not modern)))):
        return "stone"
    if modern or kind in ("apartments", "residential", "hotel", "office") or (kind == "retail" and built and built >= 1945):
        return "mixed"
    return parent_class or "plain"


def resolve(tags, parent=None, parent_class=None):
    parent = parent or {}
    name = building_class(tags, parent, parent_class)
    defaults = PRESETS[name]
    kind = building_use(tags)
    values = tags if kind in ("roof", "column", "air_shaft", "elevator") else parent | tags

    wall = finish(tags, parent, "building", name)
    roof = finish(tags, parent, "roof", name)
    base, top = defaults["map:base:type"], defaults["map:top:type"]
    base_height = defaults["map:base:height"]
    if name == "mixed" and (kind == "retail" or building_use(parent) == "retail"):
        base, base_height = "shopfront", 3.8
    if values.get("historic") == "city_gate":
        base = "rusticated"
    if name == "monument" and tags.get("building:part"):
        top = "none"
    if kind == "roof":
        wall, base_height, top = roof, 0, "none"

    window = values.get("window")
    pattern = values.get("map:window:pattern", "curtain" if window == "display_window" else defaults["map:window:pattern"])
    plant = kind == "service" and (tags.get("power") == "substation" or tags.get("building:levels") == "1")
    if window == "no" or plant or kind in ("roof", "air_shaft", "elevator", "column"):
        pattern = "none"
    ratio = float(values.get("map:window:ratio", defaults["map:window:ratio"])) if pattern != "none" else 0
    fraction, divisions = PATTERNS[pattern]
    panes = values.get("window:panes", defaults["window:panes"] if pattern == defaults["map:window:pattern"] else divisions)
    if not re.fullmatch(r"[1-9]x[1-9]", panes):
        panes = defaults["window:panes"]
    cols, rows = map(int, panes.split("x"))
    shape = values.get("window:shape") or values.get("window:top:shape")
    head = 2 if shape == "circle" else int(shape in ("arc", "semicircular") or (not shape and pattern == "arch"))
    glass = colour(values.get("window:colour", ""))
    frame = colour(values.get("window:frame:colour", ""))
    if glass is None:
        glass = {"curtain": 0x527587, "arch": 0x39464c, "clerestory": 0x91aab4}.get(pattern, 0x46545c)
    if frame is None:
        frame = 0xded8c9 if pattern == "sash" else 0x595b59
    # Wall scans in buildingLayer order. Keep cladding independent of mapped paint.
    mat = material(tags, "building") or material(parent, "building")
    if not mat:
        mat = {"brick": "brick", "terrace": "brick", "warehouse": "brick", "stone": "stone",
               "church": "stone", "monument": "stone", "glass": "glass", "mixed": "concrete"}.get(name, "plaster")
    scan = {"brick": 1, "brick;stone": 1, "stone": 2, "limestone": 2, "sandstone": 2,
            "masonry": 2, "concrete": 3, "plaster": 4, "render": 4}.get(mat, 0)
    # Pooled numeric record read by buildingLayer. Heights and widths are in metres.
    style = (wall if kind == "roof" else shade(wall, scan), roof,
             float(values.get("map:bay:width", defaults["map:bay:width"])), ratio, fraction, int(pattern == "clerestory"), head, cols, rows,
             BASES.index(values.get("map:base:type", base)), float(values.get("map:base:height", base_height)),
             TOPS.index(values.get("map:top:type", top)), float(values.get("map:top:height", defaults["map:top:height"])),
             glass, frame, number(values.get("window:width")), number(values.get("window:height")),
             number(values["window:breast"]) if "window:breast" in values else -1, int(mat == "brick;stone"),
             0 if kind == "roof" else scan, int(pattern == "curtain"))
    return name, float(values.get("map:storey:height", defaults["map:storey:height"])), style
