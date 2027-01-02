"""Helpers for the modern blocks: everything in metres along a front."""
from big_r3 import *
from big_r3 import _plain


class Mod(Big):
    def __init__(self, key, mats, fronts="a"):
        o = {f["key"][-1]: f for f in json.loads((HERE / f"{key}.json").read_text())["fronts"]}
        super().__init__(key, BASE | mats, {n: (key + n, key + n, 0, o[n]["width"]) for n in fronts})
        self.rooms = []

    def quad(self, name, a, b, h0, h1, d=.02):
        self.f.relief(name, s.box(a, h0, b, h1), d, d, "none")

    def sub(self, n, d):
        """A wall line d metres behind a front."""
        f = self.sides[n][0]
        return Front(self.m, f.a - f.out * d, f.b - f.out * d, inside=f.a + f.along - f.out * (d + 5))

    table = lamps = True

    def wall(self, name, a, b, h0, h1, holes=(), d=0, ends=True):
        f = self.f
        f.relief(name, s.box(a, h0, b, h1).difference(s.union_all(list(holes))), d, d, "none")
        _plain(f, name, a, b, h0, h1, -.45, d, (0, 2, 4) if ends else (0, 2, 3, 4, 5))

    def sign(self, word, x0, x1, h0, h1, d, name="sash", thick=.15):
        shape = letters.text(word, x0, x1, h0, h1, thick)
        self.f.relief(name, shape.simplify(.045 * (h1 - h0)), d + .015, d + .015, "none")

    def column(self, pairs, rows, wall, d=-.3, edge=.07, cols=lambda w: 1, sash="iron"):
        """Windows above each other in one opening, with pieces of wall between them. Returns the holes."""
        out = []
        for a, b in pairs:
            w = s.box(a, rows[0][0], b, rows[-1][1])
            out.append(w)
            self.cheeks(wall, w, d)
            self.f.relief(sash, w, d, d, "none")
            for (y0, y1), up in zip(rows, [*rows[1:], None]):
                n = cols(b - a)
                for k in range(n):
                    p = a + edge + k * (b - a - edge) / n
                    self.quad("glass", p, p + (b - a - edge) / n - edge, y0 + edge, y1 - edge, d + .025)
                if up:
                    _plain(self.f, wall, a, b, y1, up[0], d, 0, (1, 3, 4, 5))
        return out

    def wins(self, pairs, rows):
        return [s.box(a, y0, b, y1) for y0, y1 in rows for a, b in pairs]

    def dark(self, w, wall, back="iron", low=None, d=-.36, share=.4):
        """A deep opening without glass, with a low wall at its back."""
        self.cheeks(wall, w, d)
        a, y0, b, y1 = w.bounds
        self.quad(back, a, b, y0, y1, d)
        if low:
            self.quad(low, a, b, y0, y0 + (y1 - y0) * share, d + .03)

    def shop(self, n, a, b, head, wall, frame="iron", cols=2, door=None, g=0, riser=.3, d=-.16, trans=0, inner="in", floor="slate", goods=("sash", "red", "blue"), count=6, room=True):
        """A shop window with a room. door is (left, right) in metres. Returns its hole."""
        f, w = self.f, s.box(a, g, b, head)
        if room:
            self.rooms.append((n, a, b, head, inner, floor, g))
        if d > -.4:
            self.cheeks(wall, w, d)
        cells = []
        segs = [(a, b)] if not door else [q for q in ((a, door[0]), (door[1], b)) if q[1] - q[0] > .3]
        for x0, x1 in segs:
            k = max(1, round(cols * (x1 - x0) / (b - a)))
            for i in range(k):
                cells.append((x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k, g + riser))
        if door:
            k = 2 if door[1] - door[0] > 1.3 else 1
            for i in range(k):
                cells.append((door[0] + (door[1] - door[0]) * i / k, door[0] + (door[1] - door[0]) * (i + 1) / k, g + .12))
        t = head - trans
        for p in sorted({round(x, 3) for c in cells for x in c[:2]}):
            self.quad(frame, max(a, p - .05), min(b, p + .05), g, head, d)
        for x0, x1 in segs:
            self.quad(frame, x0, x1, g, g + riser, d)
        self.quad(frame, a, b, head - .07, head, d)
        if trans:
            self.quad(frame, a, b, t - .05, t + .03, d)
        if door and len(segs) < 2:      # a narrow pier beside the door
            for p, q in ((a, door[0]), (door[1], b)):
                if .05 < q - p <= .3:
                    self.quad(frame, p, q, g, head, d)
        self.quad("clear", a, b, g + .05, head, d - .02)
        if door:
            m = (door[0] + door[1]) / 2
            for c in ((m - .13, m + .13) if door[1] - door[0] > 1.3 else (door[1] - .2,)):
                self.quad("sash", c - .025, c + .025, g + .7, g + 1.9, d + .04)
        if count:
            self.stuff(a + .25, b - .25, g, goods, count)
        k = max(1, round((b - a) / 2.5))
        for i in range(k if self.lamps else 0):
            c = a + (i + .5) * (b - a) / k
            self.quad("lamp", c - .4, c + .4, head - .32, head - .24, -2.5)
        return w

    def stuff(self, a, b, g, names, n):
        """Plain goods on two boards, and a low table."""
        f = self.f
        for k, h in enumerate((.95, 1.75)):
            f.box("sash", a, b, g + h - .05, g + h, -2.5, -2.15, (0, 1, 3, 4, 5) if k else (0, 3, 4, 5))
            for i in range(n):
                c = a + (i + .5) * (b - a) / n
                e = .16 + .1 * ((i * 5 + k * 3) % 4) / 3
                self.quad(names[(i + k) % len(names)], c - e, c + e, g + h, g + h + .28 + .3 * ((i * 7 + k) % 3) / 3, -2.3)
        c = a + (b - a) * .35
        if self.table:
            f.box("sash", c - .45, c + .45, g + .04, g + .7, -1.5, -.9, (0, 3, 4, 5))

    def greens(self, a, b, h0, h1, d=.06, step=.36):
        """A hanging strip of plants in two layers."""
        for k, (e, m) in enumerate((("green", d), ("green:light", d + .07))):
            n = max(3, round((b - a) / step / (1 + k * .35)))
            x = np.linspace(a, b, n + 1)
            r = lambda i, q: ((i * 37 + q * 17 + k * 11) % 13) / 13
            t = (h1 - h0) * (1 - .35 * k)
            up = [(x[i], h0 + (h1 - h0) * .1 * k + t * (.78 + .22 * r(i, 1))) for i in range(n + 1)]
            lo = [(x[i], h0 + (h1 - h0) * .25 * k + t * .4 * r(i, 2)) for i in range(n + 1)]
            self.f.relief(e, s.Polygon(up + lo[::-1]), m, m, "none")
        
    def finish(self, zones):
        self.mass(zones, self.rooms)
        self.save()


GREEN = {"green": (0x2f4029, 0, .9), "green:light": (0x4a6138, 0, .9)}
LAMP = {"lamp": (0xffe2b0, 0, .4)}
