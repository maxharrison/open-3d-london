"""Golden Jubilee deck panels. A shared edge is internal, even at a stair junction.
All sections use the path ends in the Hungerford build, including the two lift stops."""

import numpy as np

from thames import SIDES, bar, box, tube

LEVEL = 11.98
DEPTH = .79


def railing(m, a, b, far):
    v = np.subtract(b, a)
    normal = np.array([v[1], -v[0], 0]) / np.linalg.norm(v[:2])
    a, b = np.array(a), np.array(b)

    def band(mat, lo, hi, width, offset=0):
        m.hexa(mat, [p + normal*(d+offset) + [0, 0, z] for z in (lo, hi)
                     for p, d in ((a, -width), (b, -width), (b, width), (a, width))])

    if far:
        band("steel", -.13, 1.16, .25)
        return
    band("steel", -.13, .11, .13)
    # Raked uprights carry separate stainless rails below the larger handrail.
    band("silver", 1.07, 1.2, .082, -.14)
    if max(a[0], b[0]) <= -165:
        band("glass", .07, 1.1, .048, -.074)
    else:
        for h in (.225, .43, .635, .84):
            band("steel", h, h+.1, .05, -.135*h)
    for u in np.linspace(0, 1, max(2, round(np.linalg.norm(v[:2])/1.85)+1)):
        p = a + v*u
        bar(m, "silver", p+normal*.06, p-normal*.14+[0, 0, 1.1], .12, .14)


class Walk:
    def __init__(self, m, far):
        self.m, self.far = m, far
        self.rim, self.exits = set(), set()

    def panel(self, a, b, stairs=0):
        """Loft two cross sections. Keep the soffit continuous under the treads."""
        ring = [tuple(round(k, 4) for k in p) for p in (a[0], b[0], b[1], a[1])]
        if np.cross(np.subtract(b[0], a[0]), np.subtract(a[1], a[0]))[2] < 0:
            ring.reverse()
        for p, q in zip(ring, ring[1:]+ring[:1]):
            if (q, p) in self.rim:
                self.rim.remove((q, p))
            else:
                self.rim.add((p, q))
        r = np.array(ring)
        bottom = r - [0, 0, DEPTH]
        self.m.add("concrete", bottom[[[2, 1, 0], [3, 2, 0]]])
        if self.far or not stairs:
            self.m.add("paving", r[[[0, 1, 2], [0, 2, 3]]])
        else:
            # Steps are laid uphill with an open bottom face against the slab.
            start, stop = sorted((a, b), key=lambda row: row[0][2])
            edges = np.linspace(start, stop, stairs+1)
            for u, v in zip(edges, edges[1:]):
                h = v[0, 2]
                self.m.hexa("paving", [(*p[:2], z) for z in (u[0, 2]-.19, h)
                                       for p in (u[0], u[1], v[1], v[0])], (0,))

    def run(self, rows, steps=(), exit=False):
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            self.panel(a, b, steps[i] if steps else 0)
        if exit:
            self.exits.add(frozenset(tuple(round(k, 4) for k in p) for p in rows[-1]))

    def finish(self):
        for a, b in sorted(self.rim):
            c, d = np.array([a, b]) - [0, 0, DEPTH]
            self.m.add("concrete", [[c, d, b], [c, b, a]])
            if frozenset((a, b)) in self.exits:
                continue
            # Stop the handrails at the upper lift doors.
            if a[1] == b[1] and (a[1], min(a[0], b[0])) in ((-22.8, 155.7), (22.35, 155.9)):
                x = (a[0]+b[0])/2
                d = 1.19 if b[0] > a[0] else -1.19
                railing(self.m, a, (x-d, *a[1:]), self.far)
                railing(self.m, (x+d, *a[1:]), b, self.far)
            else:
                railing(self.m, a, b, self.far)


def across(x, y, h=LEVEL, w=4.6):
    return ((x, y-w/2, h), (x, y+w/2, h))


def along(x, y, h=LEVEL, w=4.6):
    return ((x-w/2, y, h), (x+w/2, y, h))


def station_gate(m, far):
    """Close the end of the landing until the covered station walk exists."""
    x, y = -163.2, 24.65
    if far:
        box(m, "steel", x-.25, x+.25, y-2.3, y+2.3, LEVEL-.13, LEVEL+1.8)
        return

    for side in SIDES:
        post = y+side*2.17
        box(m, "steel", x-.11, x+.11, post-.11, post+.11, LEVEL-.08, LEVEL+1.85)
        box(m, "silver", x-.14, x+.14, post-.14, post+.14, LEVEL+1.83, LEVEL+1.93)
        # Each leaf repeats the balustrade's horizontal rails between silver stiles.
        a, b = sorted((y+side*.025, y+side*2))
        for u in (a, b-.11):
            box(m, "silver", x-.07, x+.07, u, u+.11, LEVEL+.08, LEVEL+1.79)
        for h in (.08, 1.68):
            box(m, "silver", x-.07, x+.07, a+.11, b-.11, LEVEL+h, LEVEL+h+.11)
        for h in np.linspace(.31, 1.46, 6):
            box(m, "steel", x-.05, x+.05, a+.11, b-.11, LEVEL+h, LEVEL+h+.1)
        hinge = y+side*2.03
        for h in (.25, 1.36):
            tube(m, "dark", (x, hinge, LEVEL+h), (x, hinge, LEVEL+h+.25), .085)
    box(m, "dark", x+.06, x+.16, y-.22, y+.22, LEVEL+.89, LEVEL+1.09)
    box(m, "silver", x+.15, x+.25, y-.16, y+.16, LEVEL+.94, LEVEL+1.04)


def terrace(w):
    # 4337023 leads to Festival Terrace. 151793294 descends at its far end.
    w.run([across(160.5, 24.65), across(161.5, 24.65), across(169.5, 26.1, 8.5)],
          [0, 32])
    w.run([across(169.5, 26.1, 8.5), across(174.1, 26.1, 8.5),
           across(180, 30, 8.5, 4), across(187.6, 29.8, 8.45, 4), across(191, 29.67, 8.45, 4),
           across(261.42, 27.03, 8.4, 4), across(266.25, 26.9, 6.45, 4),
           across(268.6, 26.85, 6.45, 4), across(275, 26.67, 3.95, 4)],
          [0, 0, 0, 0, 0, 12, 0, 15], exit=True)
    # The layer 1 path (768890336) branches towards Royal Festival Hall.
    w.exits.add(frozenset(((187.6, 31.8, 8.45), (191, 31.67, 8.45))))
    # The walkway under the railway turns back onto the South Bank path.
    w.run([along(171.8, 23.8, 8.5), along(164.6, 13.8, 8.25, 3),
           along(164.6, -16.5, 6.66, 3), along(164.975, -22.25, 4.26, 3.75),
           along(164.975, -25.25, 4.26, 3.75)], exit=True)
    # Both ground paths join the splayed landing.
    w.exits.add(frozenset(across(166.85, -23.75, 4.26, 3)))


def floors(m, q, far):
    w = Walk(m, far)
    y = -25.1 if q < 0 else 24.65
    if q < 0:
        w.run([across(-165, y), across(-170, -25.5, 10.05), across(-171.7, -25.68, 10.05),
               across(-177.7, -26.2, 7.77), across(-179.4, -26.35, 7.77),
               across(-186.6, -26.84, 5.42)], [12, 0, 14, 0, 14], exit=True)
        w.run([across(-165, y), across(155.7, y), across(160.3, y)])
        # 186931866. The two breaks in the flight are level landings.
        w.run([along(158, -27.4), along(158, -31.9, 9.76), along(158, -33, 9.76),
               along(158, -37.5, 7.54), along(158, -38.7, 7.54),
               along(158, -43.45, 5.29)], [13, 0, 13, 0, 13], exit=True)
    else:
        w.run([across(-163.2, y), across(-158.6, y), across(155.9, y), across(160.5, y)])
        # 4254121 descends to Embankment station.
        w.run([along(-160.9, 26.95), along(-160.9, 31, 9.46), along(-160.9, 31.85, 9.46),
               along(-160.9, 35.35, 7.12), along(-160.9, 36.17, 7.12),
               along(-160.9, 39.97, 4.44)], [14, 0, 13, 0, 14], exit=True)
        w.exits.add(frozenset(((-163.2, 22.35, LEVEL), (-163.2, 26.95, LEVEL))))
        station_gate(m, far)
        # 4338128, 186931878 and 186931868, separated by two mapped landings.
        w.run([along(158.2, 26.95), along(158.2, 30.9, 9.78), along(158.2, 32.5, 9.78),
               along(158.2, 36.8, 7.41), along(158.2, 38.4, 7.41),
               along(158.2, 42.45, 5.16)], [14, 0, 15, 0, 14], exit=True)
        terrace(w)
    w.finish()
