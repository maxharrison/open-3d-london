"""The six styles of tall buildings, as in overrides/docs/FACADES.md. A row of a finished map can get one too."""

import re

import numpy as np

from building_styles import colour, number

STYLES = ("bands", "stacks", "frame", "panels", "fins", "sheet")
# The least height of a part that shows the style, and of a floor where the building has no facade, in metres.
TALL, STOREY = 35, 3.1
KEYS = ("map:tower", "map:tower:colour", "map:tower:every", "map:tower:share", "building:colour", "window:colour")
# What smooth glass mirrors, as light.
AIR = np.array([.045, .06, .075])


def paint(tags, key, usual):
    """A colour as it is given, because people chose it on the page. colour would make a pale one darker."""
    value = tags.get(key) or ""
    found = int(value[1:], 16) if re.fullmatch("#[0-9a-fA-F]{6}", value) else colour(value)
    return usual if found is None else found


def read(tags, part=None):
    """The wall colour, the glass colour and the last value of the facade, or None where the tags name no style. A part
    follows its building, unless a correction gives it a look of its own."""
    if part and any(value and key.startswith("map:") for key, value in part.items()):
        tags = part
    if tags.get("map:tower") not in STYLES:
        return None
    wall = paint(tags, "building:colour", 0x8f8b84)
    return wall, paint(tags, "window:colour", 0x46545c), [
        STYLES.index(tags["map:tower"]) + 1, paint(tags, "map:tower:colour", wall),
        int(tags.get("map:tower:every") or 0), number(tags.get("map:tower:share"))]


def place(pool, value):
    """The number of a value in a list, which gets it if it is new."""
    if value not in pool:
        pool.append(value)
    return pool.index(value)


def put_on(row, tower, styles, facades):
    """Give a row the style of a tower, and say whether it is tall enough to show it."""
    height = row[2] - row[3]
    if height < TALL:
        return False
    wall, glass, look = tower
    style = list(styles[row[5]])
    style[0], style[13] = wall, glass
    if look[0] != 6:
        style[14] = wall
    if row[7] >= 0:
        _, floors, ground, *_ = facades[row[7]]
    else:
        row[9], count = round(height, 2), max(3, round(height / STOREY))
        shares = [round(1 / count, 4)] * (count - 1)
        floors, ground = [[share, 2, .5, .25, 0] for share in [*shares, round(1 - sum(shares), 4)]], 0
    row[5] = place(styles, type(styles[0])(style))
    # The backs look like the front. Ledges and frames of stone would stand round windows that are not there any more.
    row[7] = place(facades, [row[5], floors, ground, [], [], 0, 0, [], look])
    return True


def light(value):
    return np.array([(value >> shift & 255) / 255 for shift in (16, 8, 0)]) ** 2.2


def afar(style, look):
    """The wall colour and the share of glass of a tower in the far file, the average of what the page draws near by.
    Engine worked the numbers out."""
    kind, stands, every, share = look
    wall, glass, paint = light(abs(style[0])), light(style[13]), light(stands)
    if kind == 1:
        seen, part = (paint * .3 + wall * .1) / .4, .58
    elif kind == 2:
        dark = 1 / max(1, every)
        seen, part = (paint * .3 + wall * .1) / .4 * dark + wall * (1 - dark), min(.44, .6 * dark + .25 * (1 - dark))
    elif kind == 3:
        seen, part = wall, .44
    elif kind == 4:
        seen, part = paint, min(.44, .92 * (1 - share))
    else:
        mean = glass * .72 + AIR + paint * .28 if kind == 5 else glass * .95 + AIR + paint * .03
        seen, part = (mean - .0125) / .648, .44
    red, green, blue = np.rint(255 * seen.clip(0, 1) ** (1 / 2.2)).astype(int).tolist()
    return red << 16 | green << 8 | blue, min(250, round(255 * part))
