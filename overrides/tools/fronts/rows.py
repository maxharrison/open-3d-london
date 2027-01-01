"""Say what a house looks like in a few numbers, for a row in the map: its height, colours, floors, and where its windows stand.

row() takes what somebody read from photos and says how far the windows are from an even row. likeness() takes a finished model, for the
house that stands in its place from afar. generator/src/packs.py puts both into the map."""

from collections import Counter

import numpy as np
from compare import parts
from house import Side, as_list

FITS = .25                                              # metres, from an even row to the edge of a window
SAME = {"brick": "brick", "stone": "stone"}


class Plan:
    """What Side wants to know of a house."""
    origin = np.zeros(2)


def even(rows):
    """The middle of the first window, the step and the count that fit the windows of all floors best, and the distance of the worst edge.
    rows has the left and right edges of the windows of each floor."""
    count = Counter(map(len, rows)).most_common(1)[0][0]
    if not count or any(len(row) > count for row in rows) or sum(count - len(row) for row in rows) > 1:
        return None
    full = [np.mean(row, axis=1) for row in rows if len(row) == count]
    middles = np.mean(full, axis=0)
    step, first = np.polyfit(range(count), middles, 1) if count > 1 else (0, middles[0])
    worst = 0
    for row in rows:
        wide = np.median([b - a for a, b in row])
        for a, b in row:
            middle = first + step * (round(((a + b) / 2 - first) / step) if step else 0)
            worst = max(worst, abs(middle - wide / 2 - a), abs(middle + wide / 2 - b))
    return float(first), float(step), count, float(worst)


def storeys(levels, ground, top):
    """The height of each floor, from the lower and upper edges of the windows above the ground floor."""
    edges = [0, ground, *(below[1] + .35 * (above[0] - below[1]) for below, above in zip(levels, levels[1:])), top]
    return edges[:-1], np.diff(edges)


def described(plan, fronts, floors, storey, top, cornice, **look):
    """The numbers of a house. floors has the width, lower edge, upper edge and head of the windows of each floor from the ground up. They
    count from the pavement of the main front, and the map counts from the level of the house."""
    lift = plan["fronts"][0]["pavement"] - plan["base"]
    feet, heights = storeys([floor[1:3] for floor in floors[1:]], storey, top - cornice)
    heights = [heights[0] + lift, *heights[1:]]
    sills = [floors[0][1] + lift, *(floor[1] - foot for floor, foot in zip(floors[1:], feet[1:]))]
    return look | {"cornice": round(cornice, 2), "fronts": fronts, "floors": [
        [round(float(v), 2) for v in (high, floor[0], min(floor[2] - floor[1], high - max(sill, 0) - .05), max(sill, 0))] + [floor[3]]
        for high, sill, floor in zip(heights, sills, floors)]}


def row(plan, reads):
    """The numbers of a house from the lists of its fronts, or None, and the reason or the distance of the worst window in metres."""
    sides = [Side(Plan, front, reads[front["key"]]) for front in plan["fronts"] if front["key"] in reads]
    if len(sides) < len(plan["fronts"]):
        return None, "a front has no list"
    main, fronts, worst = sides[0], [], 0
    count = len(main.read["floors"])
    if any(len(side.read["floors"]) != count for side in sides):
        return None, "its fronts have different floors"
    for side in sides:
        found = even([[side.box(window)[:2] for window in floor["windows"]] for floor in side.read["floors"]])
        if not found:
            return None, "its floors have different numbers of windows"
        first, step, windows, off = found
        worst = max(worst, off)
        doors = []
        for door in side.read["ground"]["doors"]:
            x0, x1, _, high = side.box(door[:4])
            doors.append([round((x0 + x1) / 2, 2), round(x1 - x0, 2), round(high, 2), 0, door[4], round(side.plan["pavement"] - plan["base"], 2)])
        fronts.append({"left": side.plan["left"], "right": side.plan["right"], "first": round(first, 2), "step": round(step or side.width, 2), "count": windows, "doors": doors})
    # Rows of one floor at different heights do not fit one row of the table.
    boxes = [[side.box(window) for side in sides for window in side.read["floors"][k]["windows"]] for k in range(count)]
    for level in boxes:
        low, high = (np.median([box[k] for box in level]) for k in (2, 3))
        worst = max(worst, *(max(abs(box[2] - low), abs(box[3] - high)) for box in level))
    if worst > FITS:
        return None, f"a window is {worst:.2f} m beside an even row"
    levels = [[np.median([box[1] - box[0] for box in level]), *(np.median([box[k] for box in level]) for k in (2, 3)), floor["head"]]
              for level, floor in zip(boxes, main.read["floors"])]
    ground = main.read["ground"]
    signs, lowest = as_list(ground["sign"]), levels[0][1]
    shop = any(door[5:] == ["shop"] for door in ground["doors"]) or bool(signs) and all(len(door) < 6 for door in ground["doors"])
    top = main.h(signs[0]["box"][3]) + .08 if signs else min(lowest - .35, 3.6)
    top = float(np.clip(top, 2.6, lowest - .15))
    step = fronts[0]["step"]
    below = [main.box(window) for window in ground["windows"]]
    if shop or not below:
        floor = [min(.9 * step, step - .25), .55, top - .8, "square"]
    else:
        floor = [np.median([box[1] - box[0] for box in below]), *(np.median([box[k] for box in below]) for k in (2, 3)), "square"]
    floor[0] = beside(floor[0], fronts)
    bands = [band for band in main.read["bands"] if main.h(band[1]) > main.top - .4]
    cornice = float(np.clip(main.top - main.h(min(band[0] for band in bands)), .2, 1)) if bands else .3
    awnings = as_list(ground.get("awning"))
    panes = Counter(tuple(min(6, max(1, int(n))) for n in floor["panes"]) for floor in main.read["floors"]).most_common(1)[0][0]
    return described(plan, fronts, [floor, *levels], top, main.top, cornice, material=main.read["material"], colour=main.read["colour"],
                     panes=list(panes), frame=main.read["floors"][0]["frame"] or "#eeeeee", trims=[["none", None], *([floor["trim"], floor["trim_colour"]] for floor in main.read["floors"])],
                     ground={"colour": ground["colour"], "shop": shop, "stall": .5 if shop else 0, "sign": signs[0]["colour"] if signs else None,
                             "awning": awnings[0][4] if awnings else None}), round(worst, 2)


def beside(wide, fronts):
    """The width of the ground floor windows that leaves most of them free of the doors. The page leaves out a window behind a door."""
    def free(width):
        return sum(all(abs(front["first"] + k * front["step"] - door[0]) > (width + door[1]) / 2 for door in front["doors"])
                   for front in fronts for k in range(front["count"]))
    return max((wide * part for part in (1, .9, .8, .7, .6)), key=free)


def joined(boxes, gap):
    """Join boxes of [left, right, low, high] that lie nearer to each other than gap."""
    boxes = [list(box) for box in boxes]
    at = 0
    while at < len(boxes):
        one = boxes[at]
        near = next((k for k in range(at + 1, len(boxes)) if all(one[i] < boxes[k][i + 1] + gap and boxes[k][i] < one[i + 1] + gap for i in (0, 2))), None)
        if near is None:
            at += 1
            continue
        other = boxes.pop(near)
        boxes[at], at = [min(one[0], other[0]), max(one[1], other[1]), min(one[2], other[2]), max(one[3], other[3])], 0
    return boxes


def likeness(plan, path, origin):
    """The numbers of a house from its model, so that the house in the map looks like it from afar, or None where its panes say nothing. The
    model counts its heights from the level of the house."""
    front = plan["fronts"][0]
    a, b = (np.array(front[end]) - origin for end in ("left", "right"))
    way = (b - a) / np.hypot(*(b - a))
    out, lift, panes, paints = np.array([way[1], -way[0]]), front["pavement"] - plan["base"], [], Counter()
    walls = Counter()
    for name, colour, corners in parts(path):
        x, d, y = (corners[..., [0, 2]] * [1, -1] - a) @ way, (corners[..., [0, 2]] * [1, -1] - a) @ out, corners[..., 1] - lift
        normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        ahead = (normal[:, [0, 2]] * [1, -1]) @ out / 2
        for i in np.flatnonzero((ahead > .6 * np.linalg.norm(normal, axis=1) / 2) & (ahead > 1e-4) & (y.min(1) > 2.9) & (d.min(1) > -1) & (d.max(1) < 1)):
            if name == "glass":
                panes.append([x[i].min(), x[i].max(), y[i].min(), y[i].max()])
            else:
                paints[name, tuple(colour)] += ahead[i]
                walls[name, tuple(colour)] = max(walls[name, tuple(colour)], y[i].max())
    if not paints:
        return None
    (name, colour), _ = paints.most_common(1)[0]
    boxes, levels = [box for box in joined(panes, .16) if box[1] - box[0] > .3 and box[3] - box[2] > .4 and box[3] < walls[name, colour]], []
    # The survey can read a low wing or a terrace for the front.
    top = max([front["height"], *(box[3] + .6 for box in boxes)])
    for box in sorted(boxes, key=lambda box: box[2] + box[3]):
        if levels and (box[2] + box[3]) / 2 < levels[-1][0][3]:
            levels[-1].append(box)
        else:
            levels.append([box])
    levels = [sorted(level) for level in levels]
    count = Counter(map(len, levels)).most_common(1)[0][0] if levels else 0
    full = [level for level in levels if len(level) == count]
    if not full:
        return None
    first, step, windows, _ = even([[box[:2] for box in level] for level in full])
    floors = [[np.median([box[1] - box[0] for box in level]), *(np.median([box[k] for box in level]) for k in (2, 3)), "square"] for level in levels]
    ground = float(np.clip(floors[0][1] - .4, 2.6, 4.2))
    step = step or front["width"]
    # Where the windows of a few floors stand on one side only, let the page space them.
    if windows * step < .6 * front["width"]:
        first = windows = 0
    return described(plan, [{"left": front["left"], "right": front["right"], "first": round(first, 2), "step": round(step, 2), "count": windows}],
                     [[min(.9 * step, step - .25), .55, ground - .8, "square"], *floors], ground, top, .3, material=SAME.get(name, "render"),
                     colour="#" + "".join(f"{round(255 * c ** (1 / 2.2)):02x}" for c in colour), panes=[2, 2], frame="#eeeeee", trims=[["none", None]] * (len(floors) + 1))
