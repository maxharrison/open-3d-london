"""The shared parts of the brown brick houses 9 to 17 Meard Street. Used by 119.py to 123.py."""
import block
import common
from block import *

# The pavement in the facts lies too low here, in the areas in front of the cellars. Each house is drawn from the real pavement, which is
# "ground" metres higher, and save() lifts it. So the walls start lower.
DEEP = common.DEEP = block.DEEP = -3.3

B, R = "brick", "brick:red"
MATS = BASE | {B: (0x5a4d45, 0, .9), R: (0x6c4a41, 0, .9), "slate": (0x66686a, 0, .8)}
H, GROUND, FIRST, SECOND, BAND = 10.1, (1.3, 3.1), (4.2, 6.15), (7.1, 8.8), 6.62


class Terrace(Block):
    def __init__(self, key, ground, mats={}):
        super().__init__(key, MATS | mats, [(0, 1000, 1000, 0)], H)
        self.ground = ground
        for r in self.j["roofs"]:
            r["height"] -= ground
        for c in self.j["chimneys"]:
            c["top"] -= ground

    def save(self):
        for parts in self.m.tris.values():
            for t in parts:
                t[..., 1] += self.ground
        super().save()

    def section(self, d, y):
        """The two ends of the house at a depth behind the front."""
        f, far = self.f, 30
        q = lambda t: f.a + f.along * t - f.out * (d - IN)
        ends = self.plan.intersection(s.LineString([q(-far), q(far)])).bounds
        a, b = (ends[0], ends[1]), (ends[2], ends[3])
        pts = [(x, yy) for x in (ends[0], ends[2]) for yy in (ends[1], ends[3])]
        line = s.LineString([q(-far), q(far)])
        a, b = sorted(sorted(pts, key=lambda p: line.distance(s.Point(p)))[:2], key=lambda p: line.project(s.Point(p)))
        return [(a[0], y, -a[1]), (b[0], y, -b[1])]

    def roof(self, top, d1=2.4, d2=9.4, back=10.8):
        """A slate roof behind the parapet."""
        low, up = self.H - .32, top
        a, b, c, e = self.section(.8, low), self.section(back, low), self.section(d1, up), self.section(d2, up)
        self.m.hexa("slate", [a[0], a[1], b[1], b[0], c[0], c[1], e[1], e[0]], (0,))

    def sash(self, c, rows, blind=(), half=.42, cols=3):
        """Sash windows with white frames and red brick round them. Returns the holes for the wall."""
        out = []
        f = self.f
        for h0, h1 in rows:
            w = s.box(c - half, h0, c + half, h1)
            frame = s.box(c - half - .1, h0, c + half + .1, h1 + .1)
            red = s.box(max(c - half - .31, .01), h0, min(c + half + .31, self.W - .01), h1 + .4)
            out.append(red)
            f.relief(R, red.difference(w if blind else frame), 0, 0, "none")
            if blind:
                f.reveal(R, w, -.1)
                f.relief(B, w, -.1, -.1, "none")
                f.box("stone", c - half - .08, c + half + .08, h0 - .1, h0, -.05, .08, (0, 4))
            else:
                f.relief("sash", frame.difference(w), 0, 0, "none")
                self.win(w, "sash", cols, 4, -.09, "sash")
        return out

    def doorcase(self, c, half, top, width, kind="pilaster", bottom=.15):
        """A black panelled door in a pale case with a cornice. Returns the hole."""
        f = self.f
        hole = s.box(c - half, bottom, c + half, top)
        self.door(hole, "stone", "iron", .42, -.22, knob="stone")
        f.box("stone", c - half, c + half, -.3, bottom, 0, .12, (0, 4))
        x0, x1 = c - half - width, c + half + width
        f.box("stone", x0, x1, top, top + .3, 0, .07, (4,))
        f.cornice("stone", max(x0 - .08, 0), x1 + .08, top + .28, top + .5, .22)
        for a, b in ((x0, c - half), (c + half, x1)):
            if kind == "pilaster":
                f.box("stone", a, b, -.3, top, 0, .06, (4,))
                f.box("stone", a - .02, b + .02, top - .16, top, 0, .1, (4,))
                f.box("stone", a - .02, b + .02, -.3, .25, 0, .09, (1, 4))
            else:
                f.box("stone", a, b, -.3, top, 0, .03, (4,))
                f.box("stone", a + .02, b - .02, top - .45, top + .3, .03, .12, (4,))
                f.box("stone", a + .02, b - .02, top - .1, top + .3, .12, .2, (4,))
        return hole

    def pipe(self, x, low=.1, top=9.2):
        f = self.f
        f.box("iron", x - .045, x + .045, low, top, 0, .09, (0, 1, 4))
        f.box("iron", x - .14, x + .14, top, top + .28, 0, .16, (4,))

    def finish(self, top, bays, holes, head=3.75, low=DEEP, inner="in", **kw):
        """The upper floors, the shell, the roof and the parapet. holes are those of the ground floor."""
        f, W, H = self.f, self.W, self.H
        self.body(B, head, inner=inner, cap=0)
        self.roof(top, **kw)
        for k, c in enumerate(bays):
            holes = holes + self.sash(c, (FIRST, SECOND), k in getattr(self, "blind", ()))
        self.face(B, low, H, holes)
        f.box(B, 0, W, BAND, BAND + .18, 0, .04, (4,))
        self.parapet(B, H)
        self.chimneys(B, H)
        self.save()
