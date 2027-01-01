"""Build a house from what somebody read from photos of its fronts.

    House(plan, lists).save(path)

plan is an entry of houses.json, from prepare.py: the outline from OSM, and the heights from the survey. lists holds the answer of a reader
for each front, in the form of READ.md. Along a front x goes from left to right as seen from the street, h counts from the pavement and d
goes out of the wall. The backs are on no photo, so they are plain."""

import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as s

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
from kit import Front, Model
from letters import text

FOOT = -2.6                                             # below the pavement
SLAB = .35                                              # thickness of a front wall
PASS = 2.9                                              # the ceiling of a passage
ROOM = 1.9                                              # how far one can see into a shop
DEEP = .13                                              # from the wall to the panes
MATERIALS = 12                                          # the most that the build allows in one file
ROUGH = {"brick": .9, "stone": .85, "stucco": .85, "glass": .2, "slate": .75, "paint": .6, "clear": .08}
LIGHT = {"brick": 1.02, "paint": .88}                   # the page shows these darker or brighter than their colour
GLASS, CLEAR = ("glass", "#8a959b"), ("clear", "#8fa3a8")
INSIDE, PALE, SLATE = ("stone", "#a09a8c"), ("paint", "#dcd6c8"), ("slate", "#55585c")
WALLS = {"brick": "brick", "stone": "stone", "render": "stucco"}


def number(colour):
    return [int(colour[i:i + 2], 16) for i in (1, 3, 5)]


def second(colour):
    """A second tone of a paint, for frames, pilasters and stall risers."""
    c = np.array(number(colour), float)
    c = c * .8 if c.mean() > 120 else c * 1.2 + 14
    return "paint", "#" + "".join(f"{int(v):02x}" for v in c.clip(0, 255))


def corners(polygon):
    return list(s.geometry.polygon.orient(polygon.simplify(.05)).exterior.coords)[:-1]


def as_list(value):
    """A sign or an awning can be one thing, several, or nothing."""
    if not value:
        return []
    return value if isinstance(value[0] if isinstance(value, list) else value, (dict, list)) and isinstance(value, list) else [value]


def opening(box, head):
    x0, x1, h0, h1 = box
    half, middle = (x1 - x0) / 2, (x0 + x1) / 2
    if head not in ("arch", "segment"):
        return s.box(x0, h0, x1, h1)
    rise = min(half, h1 - h0) if head == "arch" else min(.22 * half, h1 - h0)
    t = np.linspace(0, np.pi, 9)
    return s.Polygon([(x0, h0), (x1, h0), *zip(middle + half * np.cos(t), h1 - rise + rise * np.sin(t))])


def hides(awning, sign):
    """Whether an awning hangs over a board. Then its front edge has the name."""
    left, right, low, high = sign["box"]
    return awning[0] < (left + right) / 2 < awning[1] and awning[2] <= high <= awning[3]


def level(windows):
    """The windows of one row at one height. In a picture that is not quite straight, a row goes up or down a little."""
    out = [list(window) for window in windows]
    for window in out:
        like = [v for v in windows if abs((v[3] - v[2]) / (window[3] - window[2]) - 1) < .2 and abs(v[2] - window[2]) < .7] or [window]
        window[2], window[3] = (float(np.median([v[k] for v in like])) for k in (2, 3))
    return out


class Parts(Model):
    """A model whose materials are (finish, colour). join() makes as many materials of them as a file may have."""
    def __init__(self):
        self.tris, self.materials = defaultdict(list), {}

    def join(self):
        area = lambda key: sum(np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum() for t in self.tris[key])
        size = {key: area(key) for key in self.tris if self.tris[key]}

        def far(a, b):
            apart = 0 if a[0] == b[0] else 250 if {a[0], b[0]} & {"slate", "brick"} else 60
            return np.linalg.norm(np.subtract(number(a[1]), number(b[1]))) * min(size[a], size[b]) ** .25 + apart
        while len(size) > MATERIALS:
            keys = [key for key in size if key[0] not in ("glass", "clear")]
            a, b = sorted(min(((a, b) for i, a in enumerate(keys) for b in keys[:i]), key=lambda pair: far(*pair)), key=lambda key: -size[key])
            size[a] += size.pop(b)
            self.tris[a] += self.tris.pop(b)
        tris, self.tris = self.tris, {}
        for finish, colour in size:
            grey = np.dot(number(colour), (.3, .59, .11)) * .15
            mixed = [c * .85 + grey for c in number(colour)] if finish == "brick" else number(colour)
            r, g, b = (min(255, round(c * LIGHT.get(finish, 1))) for c in mixed)
            self.materials[f"{finish}:{colour[1:]}"] = (r << 16 | g << 8 | b, 0, ROUGH[finish])
            self.tris[f"{finish}:{colour[1:]}"] = tris[finish, colour]


class Side:
    """One front of a house, with the numbers of its list turned into metres on the wall."""
    def __init__(self, house, plan, read):
        self.plan, self.read = plan, read
        self.a, self.b = (np.array(plan[end]) - house.origin for end in ("left", "right"))
        self.width = float(np.linalg.norm(self.b - self.a))
        self.along = (self.b - self.a) / self.width
        self.back = np.array([-self.along[1], self.along[0]])
        left, right = read["wall"]
        across = self.width / (right - left)
        # On a cut corner the straight wall of OSM can be much shorter than the one in the photo. Then keep the end at the neighbour.
        self.x = lambda q: float(np.clip((q - left) * across if across > .75 else self.width - (right - q) * .9, 0, self.width))
        # The survey says how high the house is. The ruler of a photo can be a fifth wrong.
        self.steep = any("mansard" in note.lower() for note in read["unsure"])
        up = plan["height"] / (read["top"] - read["base"])
        up = up if not self.steep and .8 < up < 1.35 else across
        self.h = lambda q: (q - read["base"]) * up
        self.box = lambda r: (self.x(r[0]), self.x(r[1]), self.h(r[2]), self.h(r[3]))
        self.top = self.h(read["top"])
        self.wall = WALLS[read["material"]], read["colour"]
        self.room, self.gap, self.start, self.end = None, plan.get("passage"), 0., self.width

    def at(self, x, d):
        return self.a + self.along * x + self.back * d


class House:
    def __init__(self, plan, lists):
        self.plan, self.m = plan, Parts()
        fronts = [front for front in plan["fronts"] if front["key"] in lists]
        ends = np.array([[front["left"], front["right"]] for front in fronts])
        self.origin = np.round(ends[0].mean(0))
        self.ring = s.Polygon(np.array(plan["plan"]) - self.origin)
        self.sides = [Side(self, front, lists[front["key"]]) for front in fronts]
        self.main = self.sides[0]
        self.level = self.main.plan["pavement"]         # h = 0 of the main front, above the sea
        self.rear = self.main.wall if self.main.wall[0] == "brick" else ("brick", "#8f7c62")
        # Where two fronts meet at a corner, the later one begins behind the wall of the earlier one.
        for k, side in enumerate(self.sides):
            for other in self.sides[:k]:
                if min(np.hypot(*(side.a - end)) for end in (other.a, other.b)) < .3:
                    side.start = SLAB
                if min(np.hypot(*(side.b - end)) for end in (other.a, other.b)) < .3:
                    side.end = side.width - SLAB

    def window(self, f, side, shape, floor, blind, back):
        x0, h0, x1, h1 = shape.bounds
        cols, rows = (min(6, max(1, int(n))) for n in floor["panes"])
        f.window(shape, back - DEEP, cols, rows, glass=GLASS, wood=("paint", floor["frame"] or "#eeeeee"), split=(h0 + h1) / 2 if rows % 2 == 0 else None)
        if blind:
            f.relief(PALE, shape.intersection(s.box(0, h1 - (h1 - h0) * blind, side.width, 99)), back - DEEP + .012, back - DEEP + .012, "none")
        f.box(PALE, max(side.start, x0 - .07), min(side.end, x1 + .07), h0 - .1, h0, -.05, .07, (3,))

    def floors(self, f, side):
        """The windows above the ground floor. Returns the holes that they need in the wall."""
        holes, dice, wide = [], random.Random(side.plan["key"]), s.box(side.start, 0, side.end, 99)
        for floor in side.read["floors"]:
            trim, paint = floor["trim"], ("paint", floor["trim_colour"] or "#e6e2d8")
            for window in level(floor["windows"]):
                box = side.box(window)
                box = max(box[0], side.start + .05), min(box[1], side.end - .05), *box[2:]
                if box[1] - box[0] < .3 or box[3] - box[2] < .2:
                    continue
                shape, back, middle = opening(box, floor["head"]), 0, (box[0] + box[1]) / 2
                if floor.get("recess"):                 # a shallow blind arch round the window
                    arch = opening((max(side.start + .1, box[0] - .24), min(side.end - .1, box[1] + .24), box[2] - .1, side.h(floor["recess"])), "arch")
                    f.relief(side.wall, arch.difference(shape), -SLAB, -.1)
                    f.relief(SLATE, arch.buffer(.05).difference(arch).intersection(s.box(0, arch.bounds[3] - (box[1] - box[0]) / 2 - .3, 99, 99)), 0, .012, "none")
                    back = -.1
                holes.append(arch if back else shape)
                self.window(f, side, shape, floor, dice.choice((.3, .45, .6)) if dice.random() < .25 else 0, back)
                if floor.get("keystone"):
                    f.relief(("paint", floor["keystone"]), s.Polygon([(middle - .09, box[3] - .02), (middle + .09, box[3] - .02), (middle + .15, box[3] + .38), (middle - .15, box[3] + .38)]), 0, .05)
                if trim == "flat":
                    f.surround(paint, shape, .12, 0, .04, False)
                elif trim == "brick":
                    ring = shape.buffer(.2, join_style="mitre").difference(shape)
                    f.relief(("brick", paint[1]), ring.intersection(s.box(box[0] - .2, box[3] - .35 * (floor["head"] != "square"), box[1] + .2, box[3] + .25)).intersection(wide), .008, .012, "none")
                elif trim == "hood":
                    f.surround(paint, shape, .1, 0, .04, False)
                    f.box(paint, max(side.start, box[0] - .22), min(side.end, box[1] + .22), box[3] + .16, box[3] + .32, 0, .14)
        return holes

    def door(self, f, shape, colour, tone, glazed):
        """A door in its opening, with a frame, a light above when it is high, and a glass pane or panels."""
        x0, _, x1, top = shape.bounds
        leaf, edge = ("paint", colour), second(colour)
        f.relief(leaf, shape, -.11, -.11, "none")
        f.box(INSIDE, x0, x1, FOOT, .1, -.12, .05, (0, 3))
        f.relief(tone, s.box(x0, .1, x1, top).difference(s.box(x0 + .07, .1, x1 - .07, top - .07)), -.11, .015)
        if top > 2.35:
            f.relief(GLASS, s.box(x0 + .07, 2.12, x1 - .07, top - .07), -.1, -.1, "none")
            f.box(leaf, x0 + .07, x1 - .07, 2.04, 2.12, -.11, -.05, (3,))
            top = 2.04
        if glazed:
            pane = s.box(x0 + .2, .55, x1 - .2, top - .2)
            f.relief(GLASS, pane, -.1, -.1, "none")
            f.relief(edge, pane.buffer(.06, join_style="mitre").difference(pane), -.11, -.08)
            return
        middle = (x0 + x1) / 2
        for p, q in ((x0 + .16, middle - .04), (middle + .04, x1 - .16)):
            for h0, h1 in ((.28, .95), (1.1, top - .2)):
                panel = s.box(p, h0, q, h1)
                f.relief(edge, panel.difference(panel.buffer(-.035, join_style="mitre")), -.11, -.085, "none")
        f.box(PALE, middle - .12, middle + .12, 1., 1.05, -.11, -.08, (3,))

    def ground(self, f, side, lowest):
        """The ground floor. Returns how high it goes."""
        ground, gap, start, end = side.read["ground"], side.gap, side.start, side.end
        signs, tone, shops, low = as_list(ground.get("sign")), second(ground["colour"]), [], []
        high = max(side.h(sign["box"][3]) for sign in signs) + .06 if signs else min(lowest - .25, 3.6)
        high = float(np.clip(high, 2.4, lowest - .12))
        panel = ("paint" if signs else WALLS[side.read["material"]] if ground["colour"] == side.read["colour"] else "stucco"), ground["colour"]
        out = .06 if signs else .02
        for window in ground["windows"]:
            x0, x1, h0, h1 = side.box(window)
            x0, x1, h0, h1 = max(x0, start + .05), min(x1, end - .05, gap[0] - .1 if gap else 99), max(h0, .12), min(h1, high - .1)
            if x1 - x0 < .25 or h1 - h0 < .25:
                continue
            shape = s.box(x0, h0, x1, h1)
            low.append(shape)
            if not signs:
                f.window(shape, -DEEP, 2, max(1, min(4, round((h1 - h0) / .55))), .03, .07, GLASS, ("paint", "#eeeeee"))
                continue
            shops.append((x0, x1))
            f.window(shape, -DEEP, max(1, round((x1 - x0) / 1.25)), 1, .05, .07, CLEAR, tone)
            if h0 > .35:                                # the stall riser and its sill
                f.box(tone, x0 + .05, x1 - .05, .16, h0 - .12, out, out + .03, (3,))
                f.box(tone, x0 - .04, x1 + .04, h0 - .06, h0, -DEEP, out + .07, (3,))
        beside = lambda box: min((max(x0 - box[1], box[0] - x1) for x0, x1 in shops), default=9)
        doors = [(side.box(door[:4]), door[4], door[5] if len(door) > 5 else None) for door in ground["doors"]]
        # When the list does not say it, the door of the shop is the one next to its window.
        nearest = min(doors, key=lambda door: beside(door[0]), default=None)
        for door in doors:
            box, colour, kind = door
            if gap and box[1] > gap[0]:                 # this door stands for the passage
                continue
            shape = s.box(max(box[0], start + .03), FOOT, min(box[1], end - .03), min(box[3], high - .1))
            shape = shape.difference(s.union_all(low)) if low else shape
            shape = max(s.get_parts(shape), key=lambda part: part.area)
            if shape.area < .8 or shape.bounds[2] - shape.bounds[0] < .4:
                continue
            low.append(shape)
            self.door(f, shape, colour, tone if signs else ("paint", "#eeeeee"), kind == "shop" or kind is None and door is nearest and beside(box) < .8)
        if gap:
            way = s.box(gap[0], FOOT, gap[1], PASS)
            low = [way] + [shape.difference(way) for shape in low]
        holes = s.union_all(low) if low else s.Point(-9, 0)
        f.relief(panel, s.box(start, FOOT, end, high).difference(holes), -SLAB, out)
        if signs:
            f.box(panel, start, end, high, high + .07, 0, .15)
            for x0, x1 in ((start, start + .22), (end - .22, end)):     # pilasters at both ends
                if not holes.intersects(s.box(x0 + .02, .5, x1 - .02, high)):
                    f.box(tone, x0, x1, FOOT, high, out - .02, out + .05, (3,))
                    f.box(tone, x0, x1, FOOT, .28, out, .14, (3,))
        for sign in signs:
            x0, x1, h0, _ = side.box(sign["box"])
            x0, x1, h0 = max(x0, start), min(x1, end), max(2., min(h0, high - .2))
            f.box(("paint", sign["colour"]), x0, x1, h0, high, 0, .12)
            middle, half = (h0 + high) / 2, min(.28 * (high - h0), .16)
            hidden = any(hides(awning, sign) for awning in as_list(ground.get("awning")))
            word = text(sign["name"], x0 + .15, x1 - .15, middle - half, middle + half) if sign["name"] and x1 - x0 > .6 and not hidden else None
            if word:
                f.relief(("paint", sign["letters"] or "#ffffff"), word, .135, .135, "none")
        if shops:
            self.shop(f, side, shops, high, (tone, panel, PALE))
        return high

    def shop(self, f, side, shops, high, colours):
        """A room behind the shop windows, with a few plain things on show."""
        x0, x1 = max(side.start + .15, min(x for x, _ in shops) - .2), min(side.end - .15, max(x for _, x in shops) + .2)
        x1, top = min(x1, side.gap[0] - .25) if side.gap else x1, high - .12
        side.room, dice = (x0, x1, top), random.Random(side.plan["key"])
        f.relief(INSIDE, s.box(x0, .1, x1, top), -ROOM + .02, -ROOM + .02, "none")
        f.box(INSIDE, x0, x1, 0, .12, -ROOM, -SLAB + .02, (3, 2, 4, 5))
        for x in (x0, x1 - .02):
            f.box(INSIDE, x, x + .02, .1, top, -ROOM, -SLAB, (0, 1))
        for h in (1.15, 1.65, 2.15):                    # shelves at the back, with goods
            f.box(PALE, x0 + .1, x1 - .1, h, h + .04, -ROOM + .03, -ROOM + .3, (3,))
        n = max(1, int((x1 - x0) / .5))
        for k in range(n):
            c, half = x0 + (k + .5) * (x1 - x0) / n, dice.uniform(.07, .16)
            h = dice.choice((1.19, 1.69, 2.19))
            f.box(dice.choice(colours), c - half, c + half, h, h + dice.uniform(.15, .32), -ROOM + .05, -ROOM + .25, (0, 3))
        for k in range(max(1, int((x1 - x0) / 1.1))):
            c, half, deep = x0 + (k + .5) * 1.1, dice.uniform(.16, .36), dice.uniform(.6, 1.1)
            if c + half < x1:
                f.box(dice.choice(colours), c - half, c + half, .12, dice.uniform(.6, 1.), -deep - .35, -deep, (0,))

    def front(self, side):
        """Draw one front. Returns its barriers, for what stands out of the plan."""
        f = Front(self.m, side.a, side.b, side.at(side.width / 2, 5))
        lift = side.plan["pavement"] - self.level       # another street can lie a little higher
        f.at, f.map = (lambda q, at=f.at: lambda x, h, d: at(x, h + q, d))(lift), (lambda q, draw=f.map: lambda points, d: draw(np.asarray(points, float) + [0, q], d))(lift)
        holes = self.floors(f, side)
        high = self.ground(f, side, min((hole.bounds[1] for hole in holes), default=3.9))
        f.relief(side.wall, s.box(side.start, high, side.end, side.top).difference(s.union_all(holes)), -SLAB, 0)
        for h0, h1, colour in side.read["bands"]:
            h0, h1 = side.h(h0), min(side.h(h1), side.top + .3)
            if h0 < high or h1 - h0 < .04:
                continue
            look, band = ("paint" if min(number(colour)) > 150 else side.wall[0], colour), s.box(side.start, h0, side.end, h1)
            if h1 - h0 > .24 and h0 > 6 and not any(hole.intersects(band) for hole in holes):
                f.cornice(look, side.start, side.end, h0, h1, .3)
            else:
                f.relief(look, band.difference(s.union_all([hole.buffer(.02) for hole in holes])), 0, .1 if h1 - h0 > .2 else .06)
        barriers = []
        for awning in as_list(side.read["ground"].get("awning")):
            x0, x1, h0, h1 = side.box(awning[:4])
            h0, h1, stripe = max(h0, 2.15), max(h1, 2.5), awning[5]
            reach, n = min(1.2, .7 + (h1 - h0) * .6), max(1, round((x1 - x0) / .22)) if awning[5] else 1
            over = [sign for sign in as_list(side.read["ground"].get("sign")) if sign["name"] and hides(awning, sign)]
            edge = .36 if over else .18
            for sign in over:
                word = text(sign["name"], max(x0 + .1, side.x(sign["box"][0]) - 1), min(x1 - .1, side.x(sign["box"][1]) + 1), h0 + .07, h0 + edge - .07)
                f.relief(("paint", sign["letters"] or "#ffffff"), word, reach + .01, reach + .01, "none")
            for k in range(n):
                p, q = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
                low, top = h0 + edge, max(h1, h0 + edge + .17)
                for c in ([(p, top, .13), (p, low, reach), (q, low, reach), (q, top, .13)], [(p, low, reach), (p, h0, reach), (q, h0, reach), (q, low, reach)]):
                    face = np.array([f.at(*c[i]) for i in (0, 1, 2, 0, 2, 3)]).reshape(2, 3, 3)
                    self.m.add(("paint", stripe if stripe and k % 2 else awning[4]), np.concatenate([face, face[:, ::-1]]))
            barriers.append((side, x0, x1, reach, 2.1, 2.6))
        if side.read["railings"]:
            at = side.start
            for x0, x1 in [*sorted(side.box(door[:4])[:2] for door in side.read["ground"]["doors"]), (side.end, side.end)]:
                if x0 - .15 - at > .6:
                    f.railing(("paint", "#1d1f22"), at + .02, x0 - .15, 0, 1.05, .7)
                    f.box(("stone", "#a29c90"), at + .02, x0 - .15, FOOT, .08, .6, .8, (0,))
                    barriers.append((side, at, x0 - .15, .7, 0, 1.1))
                at = x1 + .15
        return barriers

    def body(self):
        """The rest of the house: the roofs as the survey has them, one behind the other."""
        m, main = self.m, self.main
        roofs, level = main.plan["roofs"], main.top - .3
        slabs = s.union_all([s.Polygon([side.at(0, -20), side.at(side.width, -20), side.at(side.width, SLAB), side.at(0, SLAB)]) for side in self.sides])
        area = lambda side, x0, x1, d: s.Polygon([side.at(x0, -1), side.at(x1, -1), side.at(x1, d), side.at(x0, d)])
        hollow = [(area(side, *side.gap, 40), PASS) for side in self.sides if side.gap] + [(area(side, *side.room[:2], ROOM), side.room[2]) for side in self.sides if side.room]
        for k, (near, far, high) in enumerate(roofs):
            near, far = near if k else -20, far + .6 * (k == len(roofs) - 1)
            strip = s.Polygon([main.at(-30, near), main.at(60, near), main.at(60, far), main.at(-30, far)])
            high = min(level, max(high, main.top - 1.2)) if k == 0 else max(3.3, high)
            for part in s.get_parts(self.ring.intersection(strip).difference(slabs)):
                if part.geom_type == "Polygon" and part.area > .5:
                    self.block(part, high, hollow)
        deep = roofs[0][1] - .1
        full = lambda d: self.ring.buffer(.05).contains(s.Polygon([main.at(.35, 1), main.at(main.width - .35, 1), main.at(main.width - .35, d), main.at(.35, d)]))
        deep = max((d for d in np.arange(3, max(deep, 3.1), .25) if full(d)), default=3)
        rise = min(roofs[0][2], main.top + 3) - level
        if rise > 1.5:
            self.slope([(.5, 0), (1.4, rise), (deep, rise)] if main.steep else [(.5, 0), (max(deep / 2, 2), rise), (deep, 0)], level)
        else:
            for x in (0, main.width - .22):             # party walls that stand above the roof
                wall = self.ring.intersection(s.Polygon([main.at(x, SLAB), main.at(x + .22, SLAB), main.at(x + .22, deep), main.at(x, deep)]))
                if wall.geom_type == "Polygon" and wall.area > .3:
                    m.prism(self.rear, corners(wall), level - .5, main.top - .04)
        for x, near, far, high in main.plan["chimneys"]:
            x0, x1 = (0, .55) if x < 1 else (main.width - .55, main.width)
            near, far, high = near - .5, max(far + .5, near + .8), min(high, main.top + 2.6)
            m.prism(self.rear, [main.at(*q) for q in ((x0, near), (x1, near), (x1, far), (x0, far))], level - .5, high)
            n = max(2, round((far - near) / .45))
            for k in range(n):
                c, q = near + (k + .5) * (far - near) / n, (x0 + x1) / 2
                m.prism(("brick", "#9a5a3c"), [main.at(q + i * .11, c + j * .11) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], high, high + .45)

    def plain(self):
        """Plain windows at the back and on open sides, as high as those of the main front."""
        main, roofs = self.main, self.main.plan["roofs"]
        rows = [main.box(floor["windows"][0])[2:] for floor in main.read["floors"] if floor["windows"]]
        walls = [(main.at(main.width, roofs[0][1]), main.at(0, roofs[0][1]), roofs[1][2])] if len(roofs) > 1 else []
        walls += [(np.array(p) - self.origin, np.array(q) - self.origin, 0) for p, q in self.plan["open"]]
        inside = np.array(self.ring.representative_point().coords[0])
        for p, q, above in walls:
            long, depth = np.linalg.norm(q - p), float(((p + q) / 2 - main.a) @ main.back)
            top = main.top if depth < roofs[0][1] + .7 else max(3.3, next((high for near, far, high in roofs if near <= depth <= far + .7), 0))
            f = Front(self.m, p, q, inside)
            for h0, h1 in rows:
                for k in range(int(long / 2.6)) if above + .3 < h0 and h1 < top - .3 else ():
                    c = (k + .5) * long / int(long / 2.6)
                    shape = s.box(c - .5, h0, c + .5, h1)
                    f.relief(GLASS, shape, .03, .03, "none")
                    frame = shape.buffer(.07, join_style="mitre").difference(shape).union(s.box(c - .5, (h0 + h1) / 2 - .03, c + .5, (h0 + h1) / 2 + .03))
                    f.relief(("paint", "#eeeeee"), frame, .04, .04, "none")

    def block(self, part, high, hollow):
        """A piece of the house up to its roof, without the passages and the rooms of the shops."""
        ceiling = max((top for _, top in hollow), default=FOOT)
        self.m.prism(self.rear, corners(part), ceiling, high, SLATE)
        rest = part
        for room, top in hollow:
            for piece in s.get_parts(part.intersection(room)):
                if piece.geom_type != "Polygon" or piece.area < .05:
                    continue
                if top < ceiling:
                    self.m.prism(self.rear, corners(piece), top, ceiling)
                for t in s.get_parts(s.constrained_delaunay_triangles(piece)):
                    self.m.add(PALE, [[(x, top, -y) for x, y in s.geometry.polygon.orient(t).exterior.coords[:3]][::-1]])
            rest = rest.difference(room)
        for piece in s.get_parts(rest) if hollow else ():
            if piece.geom_type == "Polygon" and piece.area > .1:
                self.m.prism(self.rear, corners(piece), FOOT, ceiling)

    def slope(self, line, level):
        """A slate roof along the main front. line goes from its foot behind the wall to the back, as (depth, height)."""
        main, x0, x1 = self.main, .05, self.main.width - .05
        point = lambda x, d, h: (main.at(x, d)[0], level + h, -main.at(x, d)[1])
        for (d0, h0), (d1, h1) in zip(line, line[1:]):
            face = np.array([point(x0, d0, h0), point(x1, d0, h0), point(x1, d1, h1), point(x0, d1, h1)])[[0, 1, 2, 0, 2, 3]].reshape(2, 3, 3)
            self.m.add(SLATE, face if np.cross(face[0][1] - face[0][0], face[0][2] - face[0][0])[1] > 0 else face[:, ::-1])
        for x in (x0, x1):
            for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon([*line, (line[-1][0], 0)]).buffer(0))):
                face = np.array([point(x, d, h) for d, h in t.exterior.coords[:3]])
                self.m.add(self.rear, np.array([face, face[::-1]]))

    def save(self, path):
        """Write the GLB. Returns the barriers for its entry. y = 0 is the level that the build gives the house."""
        barriers = [barrier for side in self.sides for barrier in self.front(side)]
        self.body()
        self.plain()
        self.m.join()
        drop = self.level - self.plan["base"]
        self.m.tris = {key: [t + [0, drop, 0] for t in tris] for key, tris in self.m.tris.items()}
        self.m.save(path)
        place = lambda side, x, d: [round(float(v), 2) for v in side.at(x, -d) + self.origin]
        up = lambda side: side.plan["pavement"] - self.plan["base"]
        return [{"line": [place(side, x0, d), place(side, x1, d)], "base": round(low + up(side), 2), "height": round(high + up(side), 2)}
                for side, x0, x1, d, low, high in barriers]
