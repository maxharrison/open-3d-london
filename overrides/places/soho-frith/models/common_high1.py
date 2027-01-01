"""Shared parts for the houses in this folder."""
import json
from pathlib import Path

import shapely as s
from kit import Front, Model, inset
from letters import text

DEEP = -1.7


class House:
    def __init__(self, key, materials, left_px, right_px, ground_px, top_px):
        self.j = j = json.loads((Path(__file__).parent / f"{key}.json").read_text())
        self.key, o = key, j["origin"]
        self.m = Model(materials)
        rel = lambda q: (q[0] - o[0], q[1] - o[1])
        self.foot = s.Polygon([rel(q) for q in j["plan"]])
        mid = self.foot.representative_point().coords[0]
        fr = j["fronts"][0]
        self.f = Front(self.m, *inset(rel(fr["left"]), rel(fr["right"]), mid, .12), inside=mid)
        box, lathe = self.f.box, self.f.lathe
        # Leave out backs that face into the wall, and turn small round things with fewer sides.
        self.f.box = lambda n, a, b, c, d, e, g, skip=(): box(n, a, b, c, d, e, g, (*skip, 4))
        self.f.lathe = lambda n, q, d, rings, sides=10: lathe(n, q, d, rings, 5 if sides < 9 else 6)
        self.W, self.TOP = self.f.length, fr["height"]
        self.X = lambda px: (px - left_px) * self.W / (right_px - left_px)
        self.Y = lambda px: (ground_px - px) * self.TOP / (ground_px - top_px)

    def box(self, mat, x0, x1, h0, h1, d0, d1, skip=()):
        self.f.box(mat, x0, x1, h0, h1, d0, d1, skip)

    def rect(self, x0, x1, y0, y1):
        """A box from picture pixels; y0 is the upper edge."""
        return s.box(self.X(x0), self.Y(y1), self.X(x1), self.Y(y0))

    def seg(self, x0, x1, y0, y1, rise, n=4):
        """An opening with a segmental or round head, from picture pixels. rise is in metres."""
        a, b, lo, hi = self.X(x0), self.X(x1), self.Y(y1), self.Y(y0)
        pts = [(a, lo), (b, lo)]
        for k in range(n + 1):
            u = 1 - 2 * k / n
            pts.append(((a + b) / 2 + u * (b - a) / 2, hi - rise + rise * (1 - u * u) ** .5))
        return s.Polygon(pts)

    def strip(self, d0, d1):
        f = self.f
        far = lambda q, d: f.a + f.along * q - f.out * d
        cut = self.foot.intersection(s.Polygon([far(-15, d0), far(20, d0), far(20, d1), far(-15, d1)]))
        return [p.exterior.coords[:-1] for p in s.get_parts(cut) if p.geom_type == "Polygon" and p.area > .05]

    def body(self, wall, roof, head, room=2.6):
        """The mass behind the front, open behind the shop, with the roofs of the survey and a parapet."""
        for i, r in enumerate(self.j["roofs"]):
            a, b, h = r["from_front"], r["to"], r["height"] - .25
            parts = []
            if i == 0:
                h = self.TOP - .35
                parts = [(.3, room, head), (room, b, DEEP)]
            else:
                parts = [(a, 40 if r is self.j["roofs"][-1] else b, DEEP)]
            for d0, d1, y0 in parts:
                for ring in self.strip(d0, d1):
                    self.m.prism(wall, ring, y0, h, roof)
        W, T = self.W, self.TOP
        self.box(wall, 0, W, T - .35, T - .08, -.3, 0, (0,))
        self.box("stone" if "stone" in self.m.materials else wall, -.0, W, T - .08, T, -.36, .04)
        back = self.j["roofs"][0]["to"]
        for a, b in ((0, .22), (W - .22, W)):
            self.box(wall, a, b, T - .35, T, -back + .2, -.36, (0,))
            self.box(wall, a, b, DEEP, head, -room, -.3, (0, 1))

    def wall(self, mat, h0, h1, holes, depth=.24):
        self.f.relief(mat, s.box(0, h0, self.W, h1).difference(s.union_all(holes)), -depth, 0)

    def sash(self, shape, cols=2, rows=2, d=-.16, frame="sash", sill=None, split=True):
        x0, h0, x1, h1 = shape.bounds
        self.f.window(shape, d, cols, rows, .03, .065, wood=frame, split=h0 + (h1 - h0) * .52 if split else None)
        if sill:
            self.box(sill, x0 - .08, x1 + .08, h0 - .11, h0, -.22, .09)

    def head(self, mat, shape, width=.12, proud=.035):
        """A raised band over the head of a window."""
        x0, h0, x1, h1 = shape.bounds
        ring = shape.buffer(width, join_style="mitre").difference(shape)
        self.f.relief(mat, ring.intersection(s.box(x0 - 1, h1 - min(.22, (h1 - h0) / 3), x1 + 1, h1 + 1)), 0, proud)

    def words(self, mat, word, x0, x1, h0, h1, d, thick=.17):
        self.f.relief(mat, text(word, x0, x1, h0, h1, thick), d, d + .008, "none")

    def door(self, mat, x0, x1, h0, h1, d, light=.0, glazed=False, knob="brass"):
        """A door with a frame, panels or panes, a handle, a step and a light above."""
        f = self.f
        top = h1 - light
        f.relief(mat, s.box(x0, h0, x1, h1).difference(s.box(x0 + .07, h0, x1 - .07, h1 - .07)), d - .04, d + .07)
        if light:
            self.box(mat, x0, x1, top - .08, top, d - .04, d + .05)
            f.window(s.box(x0 + .07, top, x1 - .07, h1 - .07), d - .02, 3, 1, .025, .035, "clear", mat)
        a, b, mid = x0 + .07, x1 - .07, (x0 + x1) / 2
        if glazed:
            low = h0 + (top - h0) * .36
            f.window(s.box(a, low, b, top - .08), d, 3, 3, .025, .08, "clear", mat)
            self.box(mat, a, b, h0, low, d - .04, d, (0,))
            panels = [(h0 + .14, low - .1)]
        else:
            self.box(mat, a, b, h0, top - .08, d - .05, d, (0,))
            t = top - .08 - h0
            panels = [(h0 + t * p, h0 + t * q) for p, q in ((.08, .36), (.43, .74), (.8, .93))]
        for p, q in panels:
            for u, v in ((a + .05, mid - .03), (mid + .03, b - .05)):
                sh = s.box(u, p, v, q)
                f.relief(mat, sh.difference(sh.buffer(-.035, join_style="mitre")), d, d + .03)
        f.bump(knob, b - .09, h0 + 1.0, .04, d, .07, 6)
        self.box("stone" if "stone" in self.m.materials else mat, x0, x1, DEEP, h0, d - .15, d + .1, (0,))

    def room(self, x0, x1, h0, h1, front=-.3, back=-2.45, wall="room"):
        self.box(wall, x0, x1, DEEP, h0, back, front, (0,))
        self.box(wall, x0, x1, h0, h1, back - .1, back)
        self.box(wall, x0 - .05, x0, h0, h1, back, front - .1)
        self.box(wall, x1, x1 + .05, h0, h1, back, front - .1)
        self.box(wall, x0, x1, h1, h1 + .05, back, front)

    def shelves(self, x0, x1, heights, goods, mats, d=-2.3, shelf="wood"):
        k = 0
        for h in heights:
            self.box(shelf, x0, x1, h, h + .04, d - .14, d + .1)
            x = x0 + .08
            while x < x1 - .15 and goods:
                w, t = (.09, .13, .07, .11)[k % 4], (.2, .28, .15, .24, .18)[k % 5]
                self.box(mats[k % len(mats)], x, x + w, h + .04, h + .04 + t, d - w / 2, d + w / 2, (0, 2))
                x += w + .1
                k += 1

    def table(self, x, h0, d, mat="wood", high=.75):
        self.f.lathe(mat, x, d, [(.16, h0), (.03, h0 + .03), (.03, h0 + high - .05), (.3, h0 + high - .04), (.3, h0 + high), (0, h0 + high)], 8)

    def stool(self, x, h0, d, mat="wood", seat="iron"):
        self.f.lathe(mat, x, d, [(.14, h0), (.03, h0 + .05), (.03, h0 + .44)], 6)
        self.f.lathe(seat, x, d, [(.15, h0 + .44), (.15, h0 + .5), (0, h0 + .5)], 8)

    def lamp(self, x, h, mat="iron", glow="brass", d=.13):
        """A goose-neck lamp over a board."""
        self.f.beam(mat, (x, h + .02), (x, h + .14), .025, .025, .02)
        self.box(mat, x - .012, x + .012, h + .12, h + .145, 0, d)
        self.f.lathe(mat, x, d, [(.1, h + .02), (.07, h + .1), (.02, h + .14)], 8)
        self.f.lathe(glow, x, d, [(0, h), (.04, h + .02), (.05, h + .05)], 6)

    def pipe(self, mat, x, h0, h1):
        self.f.lathe(mat, x, .07, [(.06, h0), (.06, h1)], 7)
        self.box(mat, x - .13, x + .13, h1, h1 + .2, 0, .15)
        for k in range(1, 3):
            h = h0 + (h1 - h0) * k / 3
            self.box(mat, x - .09, x + .09, h, h + .05, 0, .14)

    def chimneys(self, brick, pot):
        for c in self.j["chimneys"]:
            a, b = c["from_front"], max(c["to"], c["from_front"] + .7)
            x0, x1 = (0, .55) if c["side"] == "left" else (self.W - .55, self.W)
            t = c["top"]
            self.box(brick, x0, x1, self.TOP - 1, t - .5, -b, -a, (0,))
            self.box(brick, x0 - .03, x1 + .03, t - .5, t - .4, -b - .05, -a + .05)
            n = max(2, min(4, round((b - a) / .4)))
            for k in range(n):
                self.f.lathe(pot, (x0 + x1) / 2, -a - (k + .5) * (b - a) / n, [(.13, t - .4), (.1, t), (0, t)], 7)

    def save(self):
        self.chimneys_done = True
        self.m.save(Path(__file__).parent / f"{self.key}.glb")
