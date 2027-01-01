"""Helpers for a house with one front: the shell with a shop room, windows, doors, awnings, signs and goods. A modeller wrote them for the
first block in Soho. hand.py copies them into each folder, and sample.py shows how to use them."""
import json
from pathlib import Path

import numpy as np
import shapely as s
import shapely.affinity

import letters
from kit import Front, Model, inset

HERE, DEEP, IN = Path(__file__).parent, -1.7, .12


_box = Front.box


def box(self, name, s0, s1, h0, h1, d0, d1, skip=()):
    """Trim on the wall needs no back face."""
    if not skip and d0 >= -.05:
        skip = (4,) + ((1,) if h0 > 3 and h1 - h0 < .4 else ()) + ((3, 5) if s0 <= .01 and s1 >= self.length - .01 else ())
    _box(self, name, s0, s1, h0, h1, d0, d1, skip)


Front.box = box


def line(f, name, p, q, width, d):
    """A flat thin bar."""
    f.relief(name, s.LineString([p, q]).buffer(width / 2, cap_style="flat"), d, d, "none")


class House:
    def __init__(self, key, mats, px):
        """px is (left, right, ground, top, top height or None) read from the picture."""
        self.key = key
        self.j = json.loads((HERE / f"{key}.json").read_text())
        self.m = m = Model(mats)
        o = self.j["origin"]
        pt = lambda q: (q[0] - o[0], q[1] - o[1])
        self.plan = s.Polygon([pt(q) for q in self.j["plan"]])
        fr = self.j["fronts"][0]
        a, b = pt(fr["left"]), pt(fr["right"])
        c = self.plan.representative_point()
        mid = (c.x, c.y)
        self.f = Front(m, *inset(a, b, mid, IN), inside=mid)
        self.W = self.f.length
        self.left, right, self.y0, top, high = px
        self.kx = self.W / (right - self.left)
        self.ky = (high or fr["height"]) / (self.y0 - top)

    def X(self, p):
        return (p - self.left) * self.kx

    def Y(self, p):
        return (self.y0 - p) * self.ky

    def rect(self, x0, x1, y0, y1):
        """A box from picture pixels, y0 the upper edge."""
        return s.box(self.X(x0), self.Y(y0 if y0 > y1 else y1), self.X(x1), self.Y(y1 if y0 > y1 else y0))

    def slab(self, d0, d1):
        f = self.f
        far = lambda q, d: f.a + f.along * q - f.out * (d - IN)
        return self.plan.intersection(s.Polygon([far(-9, d0), far(19, d0), far(19, d1), far(-9, d1)]))

    def prism(self, name, shape, y0, y1, top=None):
        for p in s.get_parts(shape):
            if p.geom_type == "Polygon" and p.area > .02:
                self.m.prism(name, p.exterior.coords[:-1], y0, y1, top)

    def shell(self, wall, head, H, roof="slate", inner="in", floor="slate"):
        f, W = self.f, self.W
        first = True
        for r in self.j["roofs"]:
            a, b, h = max(r["from_front"], .42), r["to"] if r is not self.j["roofs"][-1] else 60, r["height"]
            if first:
                h = H - .3
                self.prism(wall, self.slab(a, 2.6), head, h, roof)
                self.prism(wall, self.slab(2.6, b), DEEP, h, roof)
                first = False
            else:
                self.prism(wall, self.slab(a, b), DEEP, h, roof)
        self.prism(inner, self.slab(.42, 2.6).difference(self.plan.buffer(-.14, join_style="mitre")), DEEP, head)
        f.box(floor, .1, W - .1, DEEP, .04, -2.5, -.05, (0,))
        f.box(inner, .12, W - .12, .04, head, -2.48, -2.44, (0, 1, 3, 5))
        f.box(inner, .12, W - .12, head - .03, head, -2.48, -.3, (1,))

    def face(self, name, h0, h1, holes, d=0):
        """The front wall between two heights with openings."""
        self.f.relief(name, s.box(0, h0, self.W, h1).difference(s.union_all(holes)), d, d, "none")
        self.f.relief(name, s.box(0, h0, self.W, h1), d - .3, d, "all", False)

    def win(self, shape, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
        f = self.f
        x0, h0, x1, h1 = shape.bounds
        f.reveal(wall, shape, d, 0)
        f.relief(glass, shape, d, d, "none")
        f.relief(wood, shape.difference(shape.buffer(-.06, join_style="mitre")), d, d + .03, "none")
        bars = [s.box(x0 + (x1 - x0) * k / cols - .015, h0 + .05, x0 + (x1 - x0) * k / cols + .015, h1 - .05) for k in range(1, cols)]
        bars += [s.box(x0 + .05, h0 + (h1 - h0) * k / rows - .018, x1 - .05, h0 + (h1 - h0) * k / rows + .018) for k in range(1, rows)]
        for b in bars:
            f.relief(wood, b.intersection(shape), d, d + .025, "none")
        if sill:
            f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09, (0, 4))

    def door(self, shape, wall, leaf, light=0.0, d=-.2, glazed=False, frame="sash", knob="iron"):
        """A door with its frame, panels or glass and a light above it."""
        f = self.f
        x0, h0, x1, h1 = shape.bounds
        top = h1 - light
        f.reveal(wall, shape, d, 0)
        f.relief(frame, shape.difference(s.box(x0 + .06, h0, x1 - .06, h1 - .06)), d, d + .06, "holes")
        if light:
            f.relief("glass", s.box(x0, top, x1, h1), d, d, "none")
            f.box(frame, x0, x1, top - .05, top + .02, d, d + .06)
            f.box(frame, (x0 + x1) / 2 - .015, (x0 + x1) / 2 + .015, top, h1, d, d + .03, (0, 1, 4))
        body = s.box(x0, h0, x1, top)
        if glazed:
            pane = s.box(x0 + .12, h0 + .45, x1 - .12, top - .12)
            f.relief(leaf, body.difference(pane), d, d, "none")
            f.relief("clear", pane, d, d, "none")
            f.relief(frame, pane.buffer(.03, join_style="mitre").difference(pane), d, d + .025)
        else:
            f.relief(leaf, body, d, d, "none")
            for a, b in ((.15, .75), (.9, top - h0 - .15)):
                p = s.box(x0 + .13, h0 + a, x1 - .13, h0 + b)
                f.relief(leaf, p.difference(p.buffer(-.035, join_style="mitre")), d, d + .03)
        f.box(knob, x1 - .17, x1 - .12, h0 + 1.0, h0 + 1.08, d, d + .06, (4,))
        f.box("stone", x0, x1, h0 - .08, h0 + .02, d, .06)

    def sign(self, word, x0, x1, h0, h1, d, name="sash", thick=.15):
        shape = letters.text(word, x0, x1, h0, h1, thick)
        self.f.relief(name, shape.simplify(.022), d, d + .015, "none")

    def goods(self, x0, x1, shelves, names, n=8, d=-2.35, size=.2):
        """Shelves on the back wall with plain goods."""
        f = self.f
        for k, h in enumerate(shelves):
            f.box("wood", x0, x1, h - .04, h, -2.45, d + .08, (0, 3, 4, 5))
            for i in range(n):
                c = x0 + (i + .5) * (x1 - x0) / n
                tall = size * (.7 + .5 * ((i * 7 + k * 3) % 5) / 4)
                f.box(names[(i + k) % len(names)], c - .07, c + .07, h, h + tall, d - .06, d + .04, (0, 3, 4, 5))

    def table(self, c, d, name="wood"):
        f = self.f
        f.box(name, c - .3, c + .3, .72, .76, d - .3, d + .3, (0,))
        f.box("iron", c - .03, c + .03, 0, .72, d - .03, d + .03, (0, 1))
        for q in (-.55, .55):
            f.box(name, c + q - .16, c + q + .16, 0, .46, d - .16, d + .16, (0,))

    def awning(self, name, x0, x1, top, low, out, drop=.18, stripes=None, n=12):
        f = self.f
        f.m.hexa(name, [f.at(x0, top - .04, .02), f.at(x0, low - .04, out), f.at(x1, low - .04, out), f.at(x1, top - .04, .02),
                        f.at(x0, top, .02), f.at(x0, low, out), f.at(x1, low, out), f.at(x1, top, .02)])
        f.box(name, x0, x1, low - drop, low, out - .025, out)
        if stripes:
            step, up = (x1 - x0) / n, .006
            for i in range(1, n, 2):
                a, b = x0 + i * step, x0 + (i + 1) * step
                p = [f.at(a, top + up, .02), f.at(a, low + up, out), f.at(b, low + up, out), f.at(b, top + up, .02)]
                tris = [[p[0], p[1], p[2]], [p[0], p[2], p[3]]]
                f.m.add(stripes, [t if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else t[::-1] for t in tris])
        for a in (x0 + .05, x1 - .05):
            f.m.beam("iron", f.at(a, low - .45, 0), f.at(a, low - .02, out - .05), .03, .03, f.normal)

    def chimneys(self, name, H):
        f, W = self.f, self.W
        for c in self.j["chimneys"]:
            a, b = (0, .45) if c["side"] == "left" else (W - .45, W)
            d0 = c["from_front"]
            d1 = max(c["to"], d0 + .6)
            top = c["top"]
            f.box(name, a, b, H - .35, top - .45, -d1, -d0, (0,))
            f.box("stone", a - .02, b + .02, top - .45, top - .35, -d1 - .04, -d0 + .04)
            for k in range(3):
                f.lathe("brick" if "brick" in self.m.materials else name, (a + b) / 2, -d0 - (k + .5) * (d1 - d0) / 3, [(.11, top - .35), (.08, top)], 4)

    def parapet(self, wall, H, cap="stone"):
        self.f.box(cap, 0, self.W, H, H + .07, -.34, .05)

    def save(self):
        self.m.save(HERE / f"{self.key}.glb")


BASE = {"sash": (0xe8e5dc, 0, .6), "slate": (0x5f6266, .1, .7), "iron": (0x23262a, .3, .5), "glass": (0x8fa2ac, .3, .1),
        "clear": (0xbfd0d4, .1, .05), "stone": (0xd8d4c8, 0, .8), "in": (0xe0d8c8, 0, .9)}
