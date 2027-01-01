"""The houses of Lamb's Conduit Street, one model each, built from two lists.

fronts.json has what somebody read from a photo of each front, in metres: windows, doors, bands, shopfront and name.
houses.json has the plan from OSM and the roofs, chimneys and the pavement from the 1 m survey. x goes along a front from left to
right as seen from the street, h counts from the pavement and d goes out of the wall. The backs are on no photo, so they are plain.

Run it with the number of a house, or without one for all of them."""
import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as s

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "tools")]
from kit import Front, Model
from letters import text

FOOT = -2.6                                             # below the pavement
SLAB = .35                                              # thickness of the front wall
PASS = 2.9                                              # the ceiling of a passage
ROOM = 1.9                                              # how far one can see into a shop
DEEP = .13                                              # from the wall to the panes
ROUGH = {"brick": .9, "stone": .85, "stucco": .85, "glass": .2, "slate": .75, "paint": .6, "clear": .08}
# The grain of the brick in the page makes it darker than its colour in the list.
SUN = {"brick": (1.02, 1.02, 1.05), "paint": (.88, .88, .88)}
GLASS = "glass", "#8a959b"
CLEAR = "clear", "#8fa3a8"                              # shop windows, with a room behind
INSIDE = "stone", "#a09a8c"                            # the walls of a shop, and steps
PALE = "paint", "#dcd6c8"                               # sills and blinds


def corners(polygon):
    return list(s.geometry.polygon.orient(polygon.simplify(.05)).exterior.coords)[:-1]


def number(colour):
    return [int(colour[i:i+2], 16) for i in (1, 3, 5)]


class Parts(Model):
    """A model whose materials are (finish, colour). join() makes the 8 materials that a file may have out of them."""
    def __init__(self):
        self.tris, self.materials = defaultdict(list), {}

    def join(self, most=8):
        area = lambda k: sum(np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1).sum() for t in self.tris[k])
        group = {k: (k, area(k)) for k in self.tris if self.tris[k]}
        while len(group) > most:
            keys = [k for k in group if k[0] not in ("glass", "clear")]
            far = lambda a, b: np.linalg.norm(np.subtract(number(a[1]), number(b[1]))) * min(group[a][1], group[b][1])**.25 + (0 if a[0] == b[0] else 250 if {a[0], b[0]} & {"slate", "brick"} else 60)
            a, b = min(((a, b) for i, a in enumerate(keys) for b in keys[:i]), key=lambda q: far(*q))
            a, b = sorted((a, b), key=lambda k: -group[k][1])
            group[a] = a, group[a][1] + group[b][1]
            self.tris[a] += self.tris.pop(b)
            del group[b]
        tris, self.tris = self.tris, {}
        for (finish, colour) in group:
            grey = np.dot(number(colour), (.3, .59, .11))*(.15 if finish == "brick" else 0)
            r, g, b = (min(255, round((c*(.85 if grey else 1)+grey)*m)) for c, m in zip(number(colour), SUN.get(finish, (1, 1, 1))))
            name = f"{finish}:{colour[1:]}"
            self.materials[name] = (r << 16 | g << 8 | b, 0, ROUGH[finish])
            self.tris[name] = tris[finish, colour]


def shade(colour):
    """A second tone of a colour, for frames, pilasters and stall risers."""
    c = np.array(number(colour), float)
    c = c*.8 if c.mean() > 120 else c*1.2+14
    return "paint", "#%02x%02x%02x" % tuple(int(v) for v in c.clip(0, 255))


def opening(box, head):
    x0, x1, h0, h1 = box
    half, c = (x1-x0)/2, (x0+x1)/2
    if head == "square":
        return s.box(x0, h0, x1, h1)
    rise = min(half, h1-h0) if head == "arch" else min(.22*half, h1-h0)
    t = np.linspace(0, np.pi, 9)
    return s.Polygon([(x0, h0), (x1, h0), *zip(c+half*np.cos(t), h1-rise+rise*np.sin(t))])


def hides(awning, sign):
    """Whether an awning hangs over a board. Then its front edge has the name."""
    left, right, low, high = sign["box"]
    return awning[0] < (left+right)/2 < awning[1] and awning[2] <= high <= awning[3]


def level(windows):
    """Windows of one row at one height. In a picture that is not quite straight, a row goes up or down a little."""
    out = [list(w) for w in windows]
    for w in out:
        like = [v for v in windows if abs((v[3]-v[2])/(w[3]-w[2])-1) < .2 and abs(v[2]-w[2]) < .7]
        w[2], w[3] = np.median([v[2] for v in like]), np.median([v[3] for v in like])
    return out


class House:
    def __init__(self, plan, front):
        self.plan, self.read, self.m = plan, front, Parts()
        a, b = (np.array(p) for p in plan["front"])
        self.origin = np.round((a+b)/2)
        self.a, self.b, self.width = a-self.origin, b-self.origin, np.linalg.norm(b-a)
        self.along = (self.b-self.a)/self.width
        self.back = np.array([-self.along[1], self.along[0]])
        self.ring = s.Polygon(np.array(plan["ring"])-self.origin)
        self.wall = {"brick": "brick", "stone": "stone", "render": "stucco"}[front["material"]], front["colour"]
        self.rear = self.wall if self.wall[0] == "brick" else ("brick", "#8f7c62")
        left, right = front["wall"]
        scale = self.width/(right-left)
        # On a cut corner, OSM's straight front is much shorter than the wall in the photo. Then keep the end at the neighbour.
        self.x = lambda q: float(np.clip((q-left)*scale if scale > .75 else self.width-(right-q)*.9, 0, self.width))
        # The survey says how high the house is. A photo taken from a little further away than we think makes it look too low.
        high = front["top"]-front["base"]
        main = plan["roofs"][0][2]-.2
        self.steep = any("mansard" in note.lower() for note in front["unsure"])
        tall = main/high if not self.steep and .85 < main/high < 1.3 else scale
        self.h = lambda q: (q-front["base"])*tall
        self.box = lambda r: (self.x(r[0]), self.x(r[1]), self.h(r[2]), self.h(r[3]))
        self.top = self.h(front["top"])

    def at(self, x, d):
        return self.a+self.along*x+self.back*d

    def front(self):
        f, r, w, m = Front(self.m, self.a, self.b, self.at(self.width/2, 5)), self.read, self.width, self.m
        ground, signs, awnings = r["ground"], *([v] if isinstance(v, dict) or v and not isinstance(v[0], (list, dict)) else v or [] for v in map(r["ground"].get, ("sign", "awning")))
        holes, dice = [], random.Random(r["no"])
        for floor in r["floors"]:
            white = "paint", floor["frame"] or "#eeeeee"
            for window in level(floor["windows"]):
                box = self.box(window)
                if box[1]-box[0] < .3 or box[3]-box[2] < .2:
                    continue
                shape, back = opening(box, floor["head"]), 0
                if floor.get("recess"):                 # a shallow blind arch round the window
                    arch = opening((max(.1, box[0]-.24), min(w-.1, box[1]+.24), box[2]-.1, self.h(floor["recess"])), "arch")
                    f.relief(self.wall, arch.difference(shape), -SLAB, -.1)
                    rim = arch.buffer(.05).difference(arch).intersection(s.box(0, self.h(floor["recess"])-(box[1]-box[0])/2-.3, w, 99))
                    f.relief(("slate", "#55585c"), rim, 0, .012, "none")
                    holes.append(arch)
                    back = -.1
                else:
                    holes.append(shape)
                cols, rows = (min(6, max(1, int(n))) for n in floor["panes"])
                f.window(shape, back-DEEP, cols, rows, glass=GLASS, wood=white, split=(box[2]+box[3])/2 if rows % 2 == 0 else None)
                if dice.random() < .25:                  # a blind, part of the way down
                    f.relief(PALE, shape.intersection(s.box(0, box[3]-(box[3]-box[2])*dice.choice((.3, .45, .6)), w, 99)), back-DEEP+.012, back-DEEP+.012, "none")
                f.box(PALE, max(0, box[0]-.07), min(w, box[1]+.07), box[2]-.1, box[2], -.05, .07, (3,))
                if floor.get("key"):
                    c = (box[0]+box[1])/2
                    f.relief(("paint", floor["key"]), s.Polygon([(c-.09, box[3]-.02), (c+.09, box[3]-.02), (c+.15, box[3]+.38), (c-.15, box[3]+.38)]), 0, .05)
                trim, paint = floor["trim"], floor["trim_colour"] or "#e6e2d8"
                if trim == "flat":
                    f.surround(("paint", paint), shape, .12, 0, .04, False)
                elif trim == "brick":
                    ring = shape.buffer(.2, join_style="mitre").difference(shape).intersection(s.box(box[0]-.2, box[3]-.35*(floor["head"] != "square"), box[1]+.2, box[3]+.25))
                    f.relief(("brick", paint), ring.intersection(s.box(0, 0, w, 99)), .008, .012, "none")
                elif trim == "hood":
                    f.surround(("paint", paint), shape, .1, 0, .04, False)
                    f.box(("paint", paint), max(0, box[0]-.22), min(w, box[1]+.22), box[3]+.16, box[3]+.32, 0, .14)
        # The ground floor: a painted front where there is a shop, and else a wall of its own colour.
        lowest = min((q.bounds[1] for q in holes), default=3.6)
        high = max(self.h(sign["box"][3]) for sign in signs)+.06 if signs else min(lowest-.25, 3.6)
        high = float(np.clip(high, 2.4, lowest-.12))
        gap = self.plan.get("passage")
        low, panel = [], ("paint" if signs else {"brick": "brick", "stone": "stone", "render": "stucco"}[r["material"]] if ground["colour"] == r["colour"] else "stucco", ground["colour"])
        out, tone = .06 if signs else .02, shade(ground["colour"])
        shops = []
        for window in ground["windows"]:
            box = self.box(window)
            if gap:                                     # the window ends where the map has a passage
                box = box[0], min(box[1], gap[0]-.1), box[2], box[3]
            box = box[0], box[1], max(box[2], .12), min(box[3], high-.1)
            if box[1]-box[0] < .25 or box[3]-box[2] < .25:
                continue
            shape = s.box(*(box[i] for i in (0, 2, 1, 3)))
            low.append(shape)
            if signs:
                shops.append(box)
                f.window(shape, -DEEP, max(1, round((box[1]-box[0])/1.25)), 1, .05, .07, CLEAR, tone)
                if box[2] > .35:                        # the stall riser and its sill
                    f.box(tone, box[0]+.05, box[1]-.05, .16, box[2]-.12, out, out+.03, (3,))
                    f.box(tone, box[0]-.04, box[1]+.04, box[2]-.06, box[2], -DEEP, out+.07, (3,))
            else:
                f.window(shape, -DEEP, 2, max(1, min(4, round((box[3]-box[2])/.55))), .03, .07, GLASS, ("paint", "#eeeeee"))
        walls = [(b[0], b[1]) for b in shops]
        doors = [(self.box(d[:4]), d[4]) for d in ground["doors"]]
        beside = lambda b: min((max(x0-b[1], b[0]-x1) for x0, x1 in walls), default=9)
        # The door of the shop is the one next to its window. Any other door leads to the flats.
        shop = min(doors, key=lambda d: beside(d[0]))[0] if doors and shops and min(beside(d[0]) for d in doors) < .8 else None
        for box, colour in doors:
            if gap and box[1] > gap[0]:                 # its door stands for the passage
                continue
            entry = box == shop
            box = box[0], box[1], 0, min(box[3], high-.1)
            if box[1]-box[0] < .4:
                continue
            shape = s.box(box[0], FOOT, box[1], box[3])
            shape = shape.difference(s.union_all(low)) if low else shape
            shape = max(s.get_parts(shape), key=lambda q: q.area)
            if shape.area < .8:
                continue
            x0, _, x1, top = shape.bounds
            low.append(shape)
            lead = ("paint", colour)
            f.relief(lead, shape, -.11, -.11, "none")
            f.box(INSIDE, x0, x1, FOOT, .1, -.12, .05, (0, 3))
            frame = s.box(x0, .1, x1, top).difference(s.box(x0+.07, .1, x1-.07, top-.07))
            f.relief(tone if signs else ("paint", "#eeeeee"), frame, -.11, .015)
            if top > 2.35:                              # a light over the door
                f.relief(GLASS, s.box(x0+.07, 2.12, x1-.07, top-.07), -.1, -.1, "none")
                f.box(lead, x0+.07, x1-.07, 2.04, 2.12, -.11, -.05, (3,))
                top = 2.04
            if entry:
                f.relief(GLASS, s.box(x0+.2, .55, x1-.2, top-.2), -.1, -.1, "none")
                f.relief(shade(colour), s.box(x0+.14, .49, x1-.14, top-.14).difference(s.box(x0+.2, .55, x1-.2, top-.2)), -.11, -.08)
            else:
                c = (x0+x1)/2
                for p, q in ((x0+.16, c-.04), (c+.04, x1-.16)):
                    for h0, h1 in ((.28, .95), (1.1, top-.2)):
                        f.relief(shade(colour), s.box(p, h0, q, h1).difference(s.box(p+.035, h0+.035, q-.035, h1-.035)), -.11, -.085, "none")
                f.box(PALE, c-.12, c+.12, 1., 1.05, -.11, -.08, (3,))
        if gap:
            way = s.box(gap[0], FOOT, gap[1], PASS)
            low = [way]+[q.difference(way) for q in low]
        f.relief(self.wall, s.box(0, high, w, self.top).difference(s.union_all(holes)), -SLAB, 0)
        f.relief(panel, s.box(0, FOOT, w, high).difference(s.union_all(low)) if low else s.box(0, FOOT, w, high), -SLAB, out)
        self.room, self.simple = None, dict(high=high, panel=panel, out=out, panes=holes, boards=[], fences=[])
        if signs:
            f.box(panel, 0, w, high, high+.07, 0, .15)
            solid = s.union_all(low) if low else s.Point(-9, 0)
            for x0, x1 in ((0, .22), (w-.22, w)):       # pilasters at both ends
                if not solid.intersects(s.box(x0+.02, .5, x1-.02, high)):
                    f.box(tone, x0, x1, FOOT, high, out-.02, out+.05, (3,))
                    f.box(tone, x0, x1, FOOT, .28, out, .14, (3,))
        if shops:
            # A room behind the windows, with a counter and a few things on show
            x0, x1, top = max(.15, min(b[0] for b in shops)-.2), min(w-.15, max(b[1] for b in shops)+.2), high-.12
            x1 = min(x1, gap[0]-.25) if gap else x1
            self.room = x0, x1, top
            f.relief(INSIDE, s.box(x0, .1, x1, top), -ROOM+.02, -ROOM+.02, "none")
            f.box(INSIDE, x0, x1, .0, .12, -ROOM, -SLAB+.02, (3, 2, 4, 5))
            for x, flat in ((x0, x0+.02), (x1-.02, x1)):
                f.box(INSIDE, x, flat, .1, top, -ROOM, -SLAB, (0, 1))
            n = max(1, int((x1-x0)/.9))
            for k in range(n):
                c, half, deep = x0+(k+.5)*(x1-x0)/n, dice.uniform(.14, .36), dice.uniform(.7, 1.3)
                f.box(dice.choice((tone, panel, PALE)), c-half, c+half, .12, dice.uniform(.7, 1.6), -deep-.35, -deep, (0, 4))
        for sign in signs:
            box = self.box(sign["box"])
            box = box[0], box[1], max(2., min(box[2], high-.2)), high
            f.box(("paint", sign["colour"]), *box, 0, .12)
            self.simple["boards"].append((("paint", sign["colour"]), *box))
            mid, half = (box[2]+box[3])/2, min(.28*(box[3]-box[2]), .16)
            word = text(sign["name"], box[0]+.15, box[1]-.15, mid-half, mid+half) if sign["name"] and not any(hides(a, sign) for a in awnings) else None
            if word:
                f.relief(("paint", sign["letters"]), word, .135, .135, "none")
        for h0, h1, colour in r["bands"]:
            h0, h1 = self.h(h0), self.h(h1)
            look = ("paint" if min(number(colour)) > 150 else self.wall[0]), colour
            if h0 > high and h1 <= self.top+.3 and h1-h0 > .04:
                if h1-h0 > .24 and h0 > 6 and not any(q.intersects(s.box(0, h0, w, h1)) for q in holes):
                    f.cornice(look, 0, w, h0, h1, .3)
                    continue
                free = s.box(0, h0, w, h1).difference(s.union_all([q.buffer(.02) for q in holes]))
                f.relief(look, free, 0, .1 if h1-h0 > .2 else .06)
        for awning in awnings:
            x0, x1, h0, h1 = self.box(awning[:4])
            h0, h1 = max(h0, 2.15), max(h1, 2.5)
            reach, stripe = min(1.2, .7+(h1-h0)*.6), awning[5]
            n = max(1, round((x1-x0)/.22)) if stripe else 1
            over = [g for g in signs if g["name"] and hides(awning, g)]
            edge = .36 if over else .18
            for g in over:
                word = text(g["name"], max(x0+.1, self.x(g["box"][0])-1), min(x1-.1, self.x(g["box"][1])+1), h0+.07, h0+edge-.07)
                f.relief(("paint", g["letters"]), word, reach+.01, reach+.01, "none")
            for k in range(n):
                p, q = x0+(x1-x0)*k/n, x0+(x1-x0)*(k+1)/n
                paint = "paint", stripe if stripe and k % 2 else awning[4]
                lo, hi = h0+edge, max(h1, h0+edge+.17)
                for c in ([(p, hi, .13), (p, lo, reach), (q, lo, reach), (q, hi, .13)], [(p, lo, reach), (p, h0, reach), (q, h0, reach), (q, lo, reach)]):
                    v = np.array([f.at(*c[i]) for i in (0, 1, 2, 0, 2, 3)]).reshape(2, 3, 3)
                    m.add(paint, np.concatenate([v, v[:, ::-1]]))
        if r["railings"]:
            doors = sorted(self.box(d[:4])[:2] for d in ground["doors"])
            at = 0
            for x0, x1 in [*doors, (w, w)]:
                if x0-.15-at > .6:
                    f.railing(("paint", "#1d1f22"), at+.02, x0-.15, 0, 1.05, .7)
                    f.box(("stone", "#a29c90"), at+.02, x0-.15, FOOT, .08, .6, .8, (0,))
                    self.simple["fences"].append((at, x0-.15))
                at = x1+.15

    def far(self):
        """The simple file, which is also the solid shape: walls, roofs and boards, with flat panes and no openings but the passage."""
        self.m, self.room, q, w, gap = Parts(), None, self.simple, self.width, self.plan.get("passage")
        f = Front(self.m, self.a, self.b, self.at(w/2, 5))
        low = s.box(0, FOOT, w, q["high"])
        f.relief(self.wall, s.box(0, q["high"], w, self.top), -SLAB, 0)
        f.relief(q["panel"], low.difference(s.box(gap[0], FOOT, gap[1], PASS)) if gap else low, -SLAB, q["out"])
        for pane in q["panes"]:
            f.relief(GLASS, pane, .03, .03, "none")
        for board in q["boards"]:
            f.box(*board, 0, .12)
        for x0, x1 in q["fences"]:
            f.box(("paint", "#1d1f22"), x0, x1, FOOT, 1.05, .65, .75)
        self.body(pots=False)

    def body(self, pots=True):
        """The rest of the house: the roofs as the survey has them, one behind the other."""
        m, roofs, slate = self.m, self.plan["roofs"], ("slate", "#55585c")
        main, gap = roofs[0], self.plan.get("passage")
        area = lambda x0, x1, d: s.Polygon([self.at(x0, -1), self.at(x1, -1), self.at(x1, d), self.at(x0, d)])
        hollow = [(area(*gap, 40), PASS)] if gap else []
        if self.room:
            hollow.append((area(*self.room[:2], ROOM), self.room[2]))
        level = self.top-.3
        slab = s.Polygon([self.at(0, -20), self.at(self.width, -20), self.at(self.width, SLAB), self.at(0, SLAB)])
        for k, (d0, d1, h) in enumerate(roofs):
            near, back = d0 if k else -20, d1+.6*(k == len(roofs)-1)
            strip = s.Polygon([self.at(-30, near), self.at(60, near), self.at(60, back), self.at(-30, back)]).difference(slab)
            piece = self.ring.intersection(strip)
            h = min(level, max(h, self.top-1.2)) if k == 0 else max(3.3, h)
            for p in s.get_parts(piece):
                if p.geom_type != "Polygon" or p.area < .5:
                    continue
                free, high = p, max((c for _, c in hollow), default=FOOT)
                m.prism(self.rear, corners(p), high, h, slate)
                for q, ceiling in hollow:
                    for t in s.get_parts(p.intersection(q)):
                        if t.geom_type != "Polygon" or t.area < .05:
                            continue
                        if ceiling < high:
                            m.prism(self.rear, corners(t), ceiling, high)
                        for v in s.get_parts(s.constrained_delaunay_triangles(t)):
                            m.add(PALE, [[(x, ceiling, -y) for x, y in s.geometry.polygon.orient(v).exterior.coords[:3]][::-1]])
                    free = free.difference(q)
                for q in s.get_parts(free) if hollow else ():
                    if q.geom_type == "Polygon" and q.area > .1:
                        m.prism(self.rear, corners(q), FOOT, high)
        # A steep slate roof behind the front, where the survey is well above the top of the wall
        if main[2] > self.top+1.2:
            rise, w, deep = min(main[2], self.top+3)-level, self.width-.05, main[1]-.1
            # The roof goes as far back as the plan is as wide as the front.
            full = lambda d: self.ring.buffer(.05).contains(s.Polygon([self.at(.35, 1), self.at(w-.3, 1), self.at(w-.3, d), self.at(.35, d)]))
            deep = max((d for d in np.arange(3, deep, .25) if full(d)), default=3)
            # A mansard is steep at once. Any other roof slopes up to a ridge, so that little of it shows from the street.
            line = [(.5, 0), (1.4, rise), (deep, rise)] if self.steep else [(.5, 0), (max(deep/2, 2), rise), (deep, 0)]
            for (d0, h0), (d1, h1) in zip(line, line[1:]):
                v = [(*self.at(x, d), level+h) for x, d, h in ((.05, d0, h0), (w, d0, h0), (w, d1, h1), (.05, d1, h1))]
                v = np.array([(x, h, -y) for x, y, h in v])[[0, 1, 2, 0, 2, 3]].reshape(2, 3, 3)
                m.add(slate, v if np.cross(v[0][1]-v[0][0], v[0][2]-v[0][0])[1] > 0 else v[:, ::-1])
            for x in (.05, w):
                shape = [(d, level+h) for d, h in [*line, (deep, 0)]]
                for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(shape).buffer(0))):
                    v = np.array([(self.at(x, d)[0], h, -self.at(x, d)[1]) for d, h in t.exterior.coords[:3]])
                    m.add(self.rear, np.array([v, v[::-1]]))
        else:
            for x in (0, self.width-.22):               # party walls that stand above the roof
                q = [self.at(x, SLAB), self.at(x+.22, SLAB), self.at(x+.22, main[1]-.02), self.at(x, main[1]-.02)]
                q = self.ring.intersection(s.Polygon(q))
                if q.geom_type == "Polygon" and q.area > .3:
                    m.prism(self.rear, list(q.exterior.coords)[:-1], level-.5, self.top-.04)
        for x, d0, d1, h in self.plan["chimneys"]:
            x0, x1 = (0, .55) if x < 1 else (self.width-.55, self.width)
            d0, d1, h = d0-.5, max(d1+.5, d0+.8), min(h, self.top+2.6)
            m.prism(self.rear, [self.at(*q) for q in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))], level-.5, h)
            n = max(2, round((d1-d0)/.45))
            for k in range(n if pots else 0):
                c, q = d0+(k+.5)*(d1-d0)/n, (x0+x1)/2
                m.prism(("brick", "#9a5a3c"), [self.at(q+i*.11, c+j*.11) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], h, h+.45)
        # Plain windows at the back and on open sides, as high as those of the front
        rows = [(self.box(f["windows"][0])[2:]) for f in self.read["floors"] if f["windows"]]
        last = [(self.at(self.width, main[1]), self.at(0, main[1]), roofs[1][2] if len(roofs) > 1 else 0)] if len(roofs) > 1 else []
        for p, q in self.plan["sides"]:
            last.append((np.array(p)-self.origin, np.array(q)-self.origin, 0))
        for p, q, above in last:
            long = np.linalg.norm(q-p)
            mid = s.Point((p+q)/2)
            inside = np.array(self.ring.representative_point().coords[0])
            depth = float(((p+q)/2-self.a)@self.back)
            under = next((z[2] for z in roofs if z[0] <= depth <= z[1]+.7), main[2])
            under = self.top if depth < main[1]+.7 else max(3.3, under)
            f = Front(m, p, q, inside)
            n = int(long/2.6)
            for h0, h1 in rows:
                if h1 > under-.3 or h0 < above+.3:
                    continue
                for k in range(n):
                    c = (k+.5)*long/n
                    shape = s.box(c-.5, h0, c+.5, h1)
                    f.relief(GLASS, shape, .03, .03, "none")
                    f.relief(("paint", "#eeeeee"), shape.buffer(.07, join_style="mitre").difference(shape).union(s.box(c-.5, (h0+h1)/2-.03, c+.5, (h0+h1)/2+.03)), .04, .04, "none")

    def save(self, name):
        """Write both files and return what the entry says about them."""
        self.front()
        self.body()
        paths = {"file": HERE / f"{name}.glb", "far": HERE / f"{name}-far.glb"}
        for key, path in paths.items():
            if key == "far":
                self.far()
            self.m.join()
            drop = self.plan["pavement"]-self.plan["base"]
            self.m.tris = {k: [t+[0, drop, 0] for t in v] for k, v in self.m.tris.items()}
            self.m.save(path)
        sha = {key: hashlib.sha256(path.read_bytes()).hexdigest() for key, path in paths.items()}
        return {"file": f"models/{name}.glb", "sha256": sha["file"], "far": f"models/{name}-far.glb", "far_sha256": sha["far"]}


def main():
    fronts = {f["no"]: f for f in json.loads((HERE / "fronts.json").read_text())["fronts"]}
    plans = {p["no"]: p for p in json.loads((HERE / "houses.json").read_text())}
    entries = []
    for no, front in fronts.items():
        if sys.argv[1:] and no not in sys.argv[1:]:
            continue
        house = House(plans[no], front)
        name = f"lambs-conduit-{no.lower().replace(', ', '-').replace(' ', '-')}"
        files = house.save(name)
        plan = plans[no]
        entries.append({"type": "Feature", "id": f"local:model-{name}", "geometry": {"type": "Point", "coordinates": [int(v) for v in house.origin]}, "properties": {
            "action": "add", **files, "replaces": {plan["id"]: plan["version"]},
            "source": f"OSM {plan['id']} v{plan['version']} for the plan and the name, EA 1 m LiDAR for the heights, and the listed photo for the front.",
            "photos": front["photos"], "reason": "A real front on Lamb's Conduit Street, read from a photo. The back is a guess."}})
    if not sys.argv[1:]:
        whole = {"type": "FeatureCollection", "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::27700"}}, "features": entries}
        (HERE.parent / "models.geojson").write_text(json.dumps(whole, indent=2, ensure_ascii=False)+"\n")


if __name__ == "__main__":
    main()
