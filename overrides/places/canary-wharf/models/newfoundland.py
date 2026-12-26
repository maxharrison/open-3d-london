"""Newfoundland, Canary Wharf. The plan is OSM way/532616070, from E537166 N180216.
U counts diamonds round the tower, anticlockwise from the south-east corner: six along each long side and
one across each end. The 1 m survey gives the heights of the crown and the roof. The heights below them come from camera
positions solved for photos 08 and 12 against the OSM plan, stretched by 4.6% to meet the crown."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

MATERIALS = {"slate": (0x4C5E68, .1, .5), "glass": (0x7C97A6, 0, .08), "glass:curtain": (0xB9D0D6, 0, .08),
             "glass:dark": (0x3F5866, 0, .08), "louvre": (0x8F9598, .25, .55), "trim": (0xCDD0D0, .15, .5),
             "steel": (0xD3D5D3, .2, .45), "lamp": (0x75654E, 0, .7)}
T, DIAMOND, FLOOR = 15.25, 27.2, 3.4     # Height of the first node, a diamond of eight floors, and one floor
LOUVRE, DECK, RING, TOP = T + 7*DIAMOND, 216.3, 218.3, 219.8     # The screen, its top and the open ring over it
GLASS, BAND = -.55, -.15               # Depth of the glass and the floor bands, from the edge of the steel

p = np.array([(1.14, -28.95), (11.9, -7.18), (13.44, 4.99), (10, 27.31),
              (-1.33, 29.07), (-12.43, 8.84), (-14.44, -2.85), (-9.85, -27.03)])
for i, j in ((1, 2), (5, 6)):          # The photos put the bends one diamond apart.
    p[i], p[j] = p[i] + .1*(p[j]-p[i]), p[j] + .1*(p[i]-p[j])
U = [0, 2.5, 3.5, 6, 7, 9.5, 10.5, 13, 14]
along = np.roll(p, -1, 0) - p
length = np.linalg.norm(along, axis=1)
out = np.stack([along[:, 1], -along[:, 0]], 1) / length[:, None]
mitre = (out + np.roll(out, 1, 0)) / (1 + (out * np.roll(out, 1, 0)).sum(1))[:, None]
p -= .5*mitre                          # The folds of the steel then lie on the outline, clear of the footway to the west.


def corner(i, d):
    return p[i % 8] + mitre[i % 8]*d


class Tower:
    def __init__(self, m):
        self.m = m

    def points(self, i, uz, d):
        """Positions on facet i from (U, height), at depth d out from the outline."""
        uz = np.asarray(uz, float)
        t = (uz[..., :1] - U[i]) / (U[i+1] - U[i])
        d = np.broadcast_to(np.asarray(d, float), uz.shape[:-1])[..., None]
        q = (1-t)*(p[i] + mitre[i]*d) + t*(p[(i+1) % 8] + mitre[(i+1) % 8]*d)
        return np.stack([q[..., 0], uz[..., 1], -q[..., 1]], -1)

    def flat(self, name, i, shape, depth):
        """depth is a number, or a function of (U, height)."""
        for part in s.get_parts(shape):
            if part.geom_type != "Polygon" or part.area < 1e-6:
                continue
            c = np.array(s.geometry.polygon.orient(part).exterior.coords)[:-1]
            tris = np.array([(c[0], c[k], c[k+1]) for k in range(1, len(c)-1)])
            # Convex shapes only. A corner on a straight edge gives an empty triangle.
            e, f = tris[:, 1]-tris[:, 0], tris[:, 2]-tris[:, 0]
            area = e[:, 0]*f[:, 1] - e[:, 1]*f[:, 0]
            tris = tris[area > 1e-6]
            self.m.add(name, self.points(i, tris, depth(tris) if callable(depth) else depth))

    def quad(self, name, i, a, b, lo, hi, d):
        self.flat(name, i, s.box(a, lo, b, hi), d)

    def level(self, name, h, d0, d1=None, up=True):
        """A flat floor inside the outline at depth d0, or a ring from d0 in to d1."""
        a = np.array([[*corner(i, d0), 0] for i in range(8)])
        a = np.stack([a[:, 0], np.full(8, h), -a[:, 1]], 1)
        if d1 is None:
            t = np.array([(a[0], a[k], a[k+1]) for k in range(1, 7)])
        else:
            b = np.array([(x, h, -y) for x, y in (corner(i, d1) for i in range(8))])
            c, d = np.roll(a, -1, 0), np.roll(b, -1, 0)
            t = np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, b], 1)])
        self.m.add(name, t if up else t[:, ::-1])

    def band(self, name, lo, hi, front, back, faces="tb"):
        """A band round the whole tower, with its top and bottom."""
        for i in range(8):
            self.quad(name, i, U[i], U[i+1], lo, hi, front)
        if "t" in faces:
            self.level(name, hi, front, back)
        if "b" in faces:
            self.level(name, lo, front, back, False)
        if "i" in faces:
            for i in range(8):
                v = self.points(i, [(U[i], lo), (U[i+1], lo), (U[i+1], hi), (U[i], hi)], back)
                self.m.add(name, [v[[2, 1, 0]], v[[3, 2, 0]]])

    def member(self, u0, z0, u1, z1, width, far, edge=0, ridge=.55, back=None):
        """A folded steel bar, cut upright where the facade bends. back closes a bar that stands free."""
        for shift in (-14, 0, 14):
            for i in range(8):
                pitch = length[i] / (U[i+1]-U[i])
                half = width/2/pitch * np.hypot(1, (u1-u0)*pitch/(z1-z0))
                centre = lambda z: u0 + shift + (u1-u0)*(z-z0)/(z1-z0)
                rect = s.box(U[i], min(z0, z1), U[i+1], max(z0, z1))
                strip = lambda a, b: s.Polygon([(centre(z0)+a*half, z0), (centre(z1)+a*half, z1),
                                                (centre(z1)+b*half, z1), (centre(z0)+b*half, z0)])
                if strip(-1, 1).intersection(rect).area < 1e-3:
                    continue
                if far:
                    self.flat("steel", i, strip(-1, 1).intersection(rect), ridge*.5)
                else:
                    slope = lambda uz: ridge + (edge-ridge)*np.abs(uz[..., 0]-centre(uz[..., 1]))/half
                    for a, b in ((-1, 0), (0, 1)):
                        self.flat("steel", i, strip(a, b).intersection(rect), slope)
                inner = BAND if back is None else back
                if far and back is None:
                    continue
                for a in (-1, 1):
                    line = s.LineString([(centre(z0)+a*half, z0), (centre(z1)+a*half, z1)]).intersection(rect)
                    if line.geom_type != "LineString" or line.length < .02:
                        continue
                    lo, hi = sorted(line.coords, key=lambda q: q[1])
                    d = ridge*.5 if far else edge
                    v = [self.points(i, lo, inner), self.points(i, lo, d), self.points(i, hi, d), self.points(i, hi, inner)]
                    t = np.array([(v[0], v[1], v[2]), (v[0], v[2], v[3])])
                    self.m.add("steel", t if a < 0 else t[:, ::-1])
                if back is not None:
                    kept = strip(-1, 1).intersection(rect)
                    before = len(self.m.tris["steel"])
                    self.flat("steel", i, kept, back)
                    for k in range(before, len(self.m.tris["steel"])):
                        self.m.tris["steel"][k] = self.m.tris["steel"][k][:, ::-1]

    def leg(self, u0, u1, width, far):
        """A straight folded leg from the node at T down through the ground, closed behind."""
        ends = []
        for u, h in ((u0, T), (u0 + (u1-u0)*(T+3)/T, -3)):
            u = u % 14
            i = max(k for k in range(8) if U[k] <= u + 1e-9)
            ends.append((self.points(i, (u, h), 0), i))
        (a, i), (b, j) = ends
        normal = out[i] + out[j]
        n = np.array([normal[0], 0, -normal[1]]) / np.linalg.norm(normal)
        t = np.array([-n[2], 0, n[0]]) * -1
        half = width/2 * np.hypot(1, np.hypot(*(a-b)[[0, 2]])/(T+3))
        shape = [(half, -.6), (half, .28), (-half, .28), (-half, -.6)] if far else \
            [(half, -.6), (half, 0), (0, .55), (-half, 0), (-half, -.6)]
        low, high = (np.array([p + x*t + d*n for x, d in shape]) for p in (b, a))
        c, d = np.roll(low, -1, 0), np.roll(high, -1, 0)
        v = np.concatenate([np.stack([low, c, d], 1), np.stack([low, d, high], 1)])
        outward = np.einsum("ij,ij->", v[:, 0] - (a+b)/2, np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0])) > 0
        cap = np.array([(high[0], high[k], high[k+1]) for k in range(1, len(high)-1)])
        cap = cap if np.cross(cap[0, 1]-cap[0, 0], cap[0, 2]-cap[0, 0])[1] > 0 else cap[:, ::-1]
        self.m.add("steel", [*(v if outward else v[:, ::-1]), *cap])

    def post(self, c, lo, hi, far):
        """The upright steel at a sharp corner, 1.25 m on both faces and closed behind."""
        wide, d, inner = 1.25, .3, -1.1
        i, j = (c-1) % 8, c % 8
        a, b = U[i+1] - wide/length[i]*(U[i+1]-U[i]), U[j] + wide/length[j]*(U[j+1]-U[j])
        for f, x, y in ((i, a, U[i+1]), (j, U[j], b)):
            self.quad("steel", f, x, y, lo, hi, d)
        # The two returns run in to the lobby or the glass.
        for f, x, turn in ((i, a, 1), (j, b, -1)):
            v = [self.points(f, (x, z), e) for z, e in ((lo, inner), (lo, d), (hi, d), (hi, inner))]
            t = np.array([(v[0], v[1], v[2]), (v[0], v[2], v[3])])
            self.m.add("steel", t if turn > 0 else t[:, ::-1])
        for f, x, y in ((i, a, U[i+1]), (j, U[j], b)):
            for h0, h1 in ((lo, T), (DECK-1.2, hi)):
                v = self.points(f, [(x, h0), (y, h0), (y, h1), (x, h1)], inner)
                self.m.add("steel", [v[[2, 1, 0]], v[[3, 2, 0]]])


CORNERS = (0, 3, 4, 7)


def windows(t, rng):
    """Each diamond has a stepped group of windows, and slate where the steel crosses."""
    for floor in range(56):
        lo, hi = T + floor*FLOOR + .31, T + (floor+1)*FLOOR - .31
        reach = [((z-T)/DIAMOND) % 1 for z in (lo, hi)]
        for i in range(8):
            pitch = length[i] / (U[i+1]-U[i])
            shut = [(U[i]-1, U[i] + (1.35/pitch if i in CORNERS else 0)),
                    (U[i+1] - (1.35/pitch if (i+1) % 8 in CORNERS else 0), U[i+1]+1)]
            for k in range(int(U[i])-2, int(U[i+1])+3):
                for sign in (-1, 1):
                    ends = [k + sign*r for r in reach]
                    shut.append((min(ends) - .62/pitch, max(ends) + .62/pitch))
            free = s.LineString([(U[i], 0), (U[i+1], 0)]).difference(s.union_all([s.LineString([(a, 0), (b, 0)]) for a, b in shut]))
            for gap in s.get_parts(free):
                a, _, b, _ = gap.bounds
                n = int((b-a)*8 + .3)
                if not n:
                    continue
                middle = (a+b)/2
                if abs(a-U[i]) < 1e-6 and i not in CORNERS:      # A group that goes on round a bend
                    middle = a + n/16
                elif abs(b-U[i+1]) < 1e-6 and (i+1) % 8 not in CORNERS:
                    middle = b - n/16
                left = middle - n/16
                t.quad("trim", i, left, left + n/8, lo-.02, hi+.02, GLASS+.05)
                curtained = rng.random() < .55
                for w in range(n):
                    kind = "glass:curtain" if rng.random() < (.7 if curtained else .15) else ("glass" if rng.random() < .55 else "glass:dark")
                    t.quad(kind, i, left + w/8 + .055/pitch, left + (w+1)/8 - .055/pitch, lo+.03, hi-.07, GLASS+.09)


def lobby(t, far):
    back = -2.4
    for i in range(8):
        t.quad("glass:dark", i, U[i], U[i+1], -3, T-.9, back)
    t.level("trim", T-.9, .12, back, False)
    if far:
        t.band("trim", T-.9, T+.4, .12, GLASS, "")
        return
    t.band("trim", T-.9, T-.3, .02, BAND, "")
    t.band("trim", T-.24, T+.4, .12, BAND, "tb")
    for h in (4.95, 9.7):
        t.band("trim", h, h+.5, back+.12, back)
    for i in range(8):
        n = round((U[i+1]-U[i])*4)
        for k in range(n+1):
            u = U[i] + (U[i+1]-U[i])*k/n
            w = .06/length[i]*(U[i+1]-U[i])
            t.quad("trim", i, max(U[i], u-w), min(U[i+1], u+w), 0, T-.9, back+.1)
    # Warm timber behind the reception, and the doors with their pale portals.
    for i, a, b in ((1, 2.62, 3.38), (0, 1.85, 2.4), (5, 9.62, 10.38)):
        t.quad("lamp", i, a, b, 1.1, 3.5, back+.04)
    for i, u in ((0, 1.05), (2, 4.95), (3, 6.5), (4, 9.05), (6, 11.8)):
        pitch = length[i]/(U[i+1]-U[i])
        a, b = u - 1.9/pitch, u + 1.9/pitch
        thin = .16/pitch
        box(t, "steel", i, a-thin, a, 0, 3, back, back+.9)
        box(t, "steel", i, b, b+thin, 0, 3, back, back+.9)
        box(t, "steel", i, a-thin, b+thin, 3, 3.22, back, back+.9)
        t.quad("slate", i, a, b, 0, 3, back+.13)
        for k in range(4):
            x, y = a + (b-a)*k/4, a + (b-a)*(k+1)/4
            t.quad("glass", i, x+.05/pitch, y-.05/pitch, .12, 2.5, back+.17)
        t.quad("glass", i, a+.05/pitch, b-.05/pitch, 2.6, 2.94, back+.17)


def box(t, name, i, a, b, lo, hi, d0, d1):
    c = [t.points(i, (u, h), d) for h in (lo, hi) for u, d in ((a, d1), (b, d1), (b, d0), (a, d0))]
    t.m.hexa(name, c)


def top(t, far):
    t.band("screen" if far else "louvre", LOUVRE, DECK, -.8, None, "")
    if not far:
        t.level("trim", LOUVRE+.35, BAND, -.8)
        for i in range(8):                               # Upright blades of the screen, and the rail over it
            n = round(length[i]/.95)
            for k in range(n):
                u, w = U[i] + (U[i+1]-U[i])*(k+.5)/n, (U[i+1]-U[i])/n*.27
                t.quad("trim" if k % 3 == 0 else "steel", i, u-w, u+w, LOUVRE+.35, DECK-.9, -.7)
            t.quad("slate", i, U[i], U[i+1], DECK-.9, DECK-.6, -.68)
        for i in range(8):
            v = t.points(i, [(U[i], DECK-.6), (U[i+1], DECK-.6), (U[i+1], DECK), (U[i], DECK)], -.8)
            t.m.add("louvre", [v[[2, 1, 0]], v[[3, 2, 0]]])
    t.band("steel", RING, TOP, .42 if not far else .3, -1.3, "tbi")
    # Behind the screen: a flat roof with a sunken yard at each end and a raised middle.
    inside = lambda d, y0, y1: s.Polygon([corner(i, d) for i in range(8)]).intersection(s.box(-99, y0, 99, y1))
    yards = [inside(-5.5, -24, -10), inside(-5.5, 12, 24)]
    for shape, h in [(inside(-.8, -99, 99).difference(s.union_all(yards)), DECK-.6), *[(yard, 210.2) for yard in yards]]:
        for part in s.get_parts(s.constrained_delaunay_triangles(shape)):
            t.m.add("louvre", [[(x, h, -y) for x, y in list(s.geometry.polygon.orient(part).exterior.coords)[:3]]])
    for yard in yards:
        ring = np.array(s.geometry.polygon.orient(yard).exterior.coords)
        for (x, y), (z, w) in zip(ring, ring[1:]):
            v = np.array([(x, 210.2, -y), (z, 210.2, -w), (z, DECK-.6, -w), (x, DECK-.6, -y)])
            t.m.add("louvre", [v[[2, 1, 0]], v[[3, 2, 0]]])
    t.m.prism("louvre", inside(-5, -9, 11).exterior.coords[:-1], DECK-.6, 217.8)


def tower(far):
    m = Model({"glass:far": (0x8DA2AB, 0, .08), "screen": (0xA2A8AA, .2, .5), **MATERIALS} if far else MATERIALS)
    t = Tower(m)
    for i in range(8):
        t.quad("glass:far" if far else "slate", i, U[i], U[i+1], T-.9, LOUVRE+.1, GLASS)
    if not far:
        windows(t, np.random.default_rng(58))
    for k in range(1, 57):
        h = T + k*FLOOR
        if far:
            t.band("trim", h-.31, h+.31, BAND, None, "")
        else:
            t.band("trim", h-.31, h+(.31 if k < 56 else .4), BAND, GLASS)
    lobby(t, far)
    top(t, far)
    # The diamonds: from every node at T, one line to each side.
    # Above the screen they stand free, so they have backs there.
    for k in range(14):
        for sign in (-1, 1):
            at = lambda h: k + sign*(h-T)/DIAMOND
            t.member(k, T, at(DECK-1.6), DECK-1.6, 1.4, far)
            t.member(at(DECK-1.6), DECK-1.6, at(RING), RING, 1.4, far, back=-.5)
    for k in (1, 3, 5, 8, 10, 12):
        for sign in (-1, 1):
            t.leg(k, k + sign*.88, 1.4, far)
    t.leg(7, 6.1, 1.4, far)
    t.leg(14, 13.1, 1.4, far)
    for k in (2, 4, 9, 11):
        t.leg(k, k, 1.3, far)
    for c in CORNERS:
        t.post(c, -3, RING, far)
    m.save(Path(__file__).with_name("newfoundland-far.glb" if far else "newfoundland.glb"))


tower(False)
tower(True)
