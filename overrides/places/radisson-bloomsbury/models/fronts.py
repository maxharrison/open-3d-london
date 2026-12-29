"""What the two hotels on the corner of Bloomsbury Street and Great Russell Street share: red brick with bands of stone, sash
windows in stone frames, canted bays, a grey ground floor, a domed corner and slate roofs. Heights count from the pavement."""
import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"brick": (0xB47A60, 0, .9), "stone": (0xCFC8BA, 0, .85), "grey": (0x9A8F87, 0, .8), "glass": (0x4A585F, .3, .12),
             "slate": (0x5A5D61, 0, .8), "lead": (0x90979A, .1, .7), "white": (0xD8D8D4, 0, .7), "iron": (0x26282A, .2, .6)}
FOOT = -4
BAND = 5.0                                                  # The top of the ground floor
ROWS = [5.6, 9.0, 12.05, 15.2]                              # The sills of four floors, from the straightened photos
TALL, WIDE = 1.95, 1.08                                      # A sash window
CORNICE, ATTIC, FLAT = 19.4, 21.5, 24.2


def v(q, h):
    return np.array([q[0], h, -q[1]])


def flat(m, name, shape, h, down=False):
    """A level face."""
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .01:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = [v(q, h) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                m.add(name, [c[::-1] if down else c])


def loft(m, name, low, y0, high, y1, top=None):
    """Slopes between two rings with the same number of corners, anticlockwise, with a flat top."""
    n = len(low)
    for k in range(n):
        a, b, c, d = v(low[k], y0), v(low[(k+1) % n], y0), v(high[(k+1) % n], y1), v(high[k], y1)
        m.add(name, [t for t in ([a, b, c], [a, c, d]) if np.linalg.norm(np.cross(t[1]-t[0], t[2]-t[0])) > 1e-6])
    if top:
        flat(m, top, s.Polygon(high), y1)


def shift(ring, d):
    """The ring with side k moved out by d[k]. It runs anticlockwise."""
    ring = np.array(ring, float)
    d = np.broadcast_to(d, len(ring))
    lines = []
    for k, (a, b) in enumerate(zip(ring, np.roll(ring, -1, axis=0))):
        t = (b-a)/np.linalg.norm(b-a)
        lines.append((a + np.array([t[1], -t[0]])*d[k], t))
    out = []
    for (a, t), (b, u) in zip(lines[-1:] + lines[:-1], lines):
        c = t[0]*u[1] - t[1]*u[0]
        out.append(tuple(b if abs(c) < 1e-3 else a + t*((b-a)[0]*u[1] - (b-a)[1]*u[0])/c))
    return out


class Hotel(Model):
    def __init__(self, far, lift):
        super().__init__(MATERIALS)
        self.far, self.lift = far, lift

    def finish(self):
        for parts in self.tris.values():
            for part in parts:
                part[..., 1] += self.lift
        return self


class Axis:
    """A street line: x along it from the first corner, d out to the street, which is on the right."""
    def __init__(self, a, b):
        self.o = np.array(a, float)
        self.u = (np.array(b)-a)/np.linalg.norm(np.array(b)-a)
        self.n = np.array([self.u[1], -self.u[0]])

    def at(self, x, d):
        return tuple(self.o + self.u*x + self.n*d)

    def of(self, p):
        q = np.array(p)-self.o
        return float(q@self.u), float(q@self.n)


def wall(m, a, b):
    """A wall between two points, with the outside on the right."""
    t = np.array(b)-a
    w = Front(m, a, b, np.array(a) + t/2 + np.array([-t[1], t[0]]))
    w.far = m.far
    return w


def ccw(ring):
    return list(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)[:-1]


def sash(w, c, lo, wide=WIDE, tall=TALL, deep=.25):
    """A white sash window at the back of its opening."""
    hole = s.box(c-wide/2, lo, c+wide/2, lo+tall)
    w.relief("glass", hole, -deep, -deep+.02, "none")
    w.relief("white", hole.difference(hole.buffer(-.08, join_style="mitre")), -deep, -deep+.05, "none")
    w.relief("white", s.box(c-wide/2, lo+tall*.52, c+wide/2, lo+tall*.52+.07), -deep, -deep+.05, "none")
    for x in (-.17, .17):
        w.relief("white", s.box(c+x*wide-.02, lo+tall*.55, c+x*wide+.02, lo+tall), -deep, -deep+.04, "none")
    w.relief("white", s.box(c-wide/2, lo+tall*.78, c+wide/2, lo+tall*.78+.04), -deep, -deep+.04, "none")


def frame(w, c, lo, hood=None, wide=WIDE, tall=TALL):
    """The stone frame round a window, with a flat, a curved or a pointed top."""
    out = s.box(c-wide/2-.24, lo-.14, c+wide/2+.24, lo+tall+.3)
    w.relief("stone", out.difference(s.box(c-wide/2, lo, c+wide/2, lo+tall)), 0, .07)
    w.box("stone", c-wide/2-.3, c+wide/2+.3, lo-.18, lo-.04, 0, .15, (4,))
    top, half = lo+tall+.3, wide/2+.32
    if hood == "arc":
        w.pediment("stone", c-half, c+half, top+.05, .42, 0, .2, True)
    elif hood == "point":
        w.pediment("stone", c-half, c+half, top+.05, .45, 0, .2)
    else:
        w.box("stone", c-half, c+half, top-.02, top+.1, 0, .16, (4,))


def floors(w, name, spots, far, lo=BAND, hi=CORNICE-.8, bands=True, plain=False, rows=ROWS):
    """Brick from lo to hi, with framed windows. spots has (middle, sill, hood)."""
    L = w.width
    holes = [s.box(c-WIDE/2, h, c+WIDE/2, h+TALL) for c, h, _ in spots]
    frames = [s.box(c-WIDE/2-.24, h-.14, c+WIDE/2+.24, h+TALL+.3) for c, h, _ in spots]
    if far:
        for a, b in zip(frames, holes):
            if not plain:
                w.relief("stone", a, 0, .03, "none")
            w.relief("glass", b, 0, .05, "none")
    else:
        w.relief(name, s.box(0, lo, L, hi).difference(s.union_all(holes)), -.25, 0, "holes")
        for c, h, hood in spots:
            sash(w, c, h)
            frame(w, c, h, hood)
    if bands:
        for h in rows:
            strip = s.box(0, h+TALL-.32, L, h+TALL+.06)
            w.relief("stone", strip.difference(s.union_all(frames)) if frames and not far else strip, 0, .02, "none")


def bay(m, ax, c, far, half=1.9, deep=.95, front=1.0, hoods=(None, None, "point", None), rows=ROWS, top=CORNICE-.8):
    """A canted bay of pale stone from the first floor to the cornice."""
    ring = [(c-half, -.1), (c-half, 0), (c-front, deep), (c+front, deep), (c+half, 0), (c+half, -.1)]
    outline = s.Polygon([(x, d if d >= 0 else -.6) for x, d in ring])
    grown = lambda o: ccw([ax.at(*q) for q in outline.buffer(o, join_style="mitre").exterior.coords[:-1]])
    m.prism("stone", grown(0 if far else -.22), BAND-.1, top)
    # The cornice and a low brick wall follow its shape
    for h0, h1, o in ((top, CORNICE+.02, .5),) if far else ((top, CORNICE-.35, .2), (CORNICE-.35, CORNICE+.02, .55)):
        m.prism("stone", grown(o), h0, h1)
        if not far:
            flat(m, "stone", s.Polygon(grown(o)), h0, True)
    m.prism("brick", grown(-.12), CORNICE, 20.35)
    if not far:
        m.prism("stone", grown(0), 20.35, 20.55)
        flat(m, "stone", s.Polygon(grown(.1)), BAND-.1, True)
    for (x0, d0), (x1, d1), wide in ((ring[1], ring[2], .62), (ring[2], ring[3], 1.05), (ring[3], ring[4], .62)):
        w = wall(m, ax.at(x0, d0), ax.at(x1, d1))
        c1 = w.width/2
        if far:
            for h in rows:
                w.relief("glass", s.box(c1-wide/2, h, c1+wide/2, h+TALL), 0, .03, "none")
            continue
        holes = [s.box(c1-wide/2, h, c1+wide/2, h+TALL) for h in rows]
        w.relief("stone", s.box(0, BAND-.1, w.width, top).difference(s.union_all(holes)), -.2, 0, "holes")
        for h, hood in zip(rows, hoods):
            sash(w, c1, h, wide, deep=.18)
            w.box("stone", -.03, w.width+.03, h-.2, h-.06, -.05, .1, (4,))
            w.box("stone", -.03, w.width+.03, h+TALL+.12, h+TALL+.24, -.05, .1, (4,))
            if hood and wide > 1:
                w.pediment("stone", c1-.85, c1+.85, h+TALL+.28, .6, 0, .22, hood == "arc")


def round_bay(m, centre, r, y0, y1, far, name="stone", sides=None):
    n = sides or (14 if far else 24)
    ring = [(centre[0]+r*np.cos(t), centre[1]+r*np.sin(t)) for t in np.arange(n)*2*np.pi/n]
    m.prism(name, ring, y0, y1)
    return ring


def drum(m, centre, r, lows, string, ledge, dome, far, street, sides=24, ribs=False, base=BAND):
    """A round corner of stone, with windows on the part of it that street(angle) names, and a dome of lead."""
    n = 8 if far else sides
    round_bay(m, centre, r+.05, FOOT, base-.25, far, "grey", n)
    round_bay(m, centre, r+.16, base-.25, base, far, "grey", n)
    body = round_bay(m, centre, r, base, ledge, far, "stone", n)
    for h, thick, out in ((string-.3, .3, .3), (ledge-.55, .25, .15), (ledge-.3, .3, .42)):
        if far and thick == .25:
            continue
        ring = [(centre[0]+(r+out)*np.cos(t), centre[1]+(r+out)*np.sin(t)) for t in np.arange(n)*2*np.pi/n]
        m.prism("stone", ring, h, h+thick)
        flat(m, "stone", s.Polygon(ring), h, True)
    size = 2*np.pi*r/n
    wide = min(1.0, size*.62)
    for k in range(n):
        a, b = body[k], body[(k+1) % n]
        t = (k+.5)*2*np.pi/n
        if not street(t) or (n == 24 and k % 2):
            continue
        w = wall(m, a, b)
        for h, tall in lows:
            hole = s.box(w.width/2-wide/2, h, w.width/2+wide/2, h+tall)
            if far:
                w.relief("glass", hole, 0, .04, "none")
                continue
            w.relief("stone", hole.buffer(.14, join_style="mitre").difference(hole), 0, .09)
            w.relief("glass", hole, 0, .02, "none")
            w.relief("white", hole.difference(hole.buffer(-.06, join_style="mitre")).union(s.box(w.width/2-wide/2, h+tall*.52, w.width/2+wide/2, h+tall*.52+.06)), .02, .04, "none")
    # The dome
    q = 3 if far else 8
    foot, high = r*.97, dome-ledge
    rings = [(foot, ledge), (foot, ledge+high*.18)] + [(foot*np.cos(t), ledge+high*.18+high*.82*np.sin(t)) for t in np.linspace(0, np.pi/2, q+1)[1:-1]]
    rings.append((foot*.12, dome))
    circle = lambda rad: [(centre[0]+rad*np.cos(t), centre[1]+rad*np.sin(t)) for t in np.arange(n)*2*np.pi/n]
    for (r0, y0), (r1, y1) in zip(rings, rings[1:]):
        loft(m, "lead", circle(r0), y0, circle(r1), y1)
    flat(m, "lead", s.Polygon(circle(foot*.12)), dome)
    if not far:
        for k in range(16 if ribs else 8):
            t = k*2*np.pi/(16 if ribs else 8)
            out = np.array([np.cos(t), np.sin(t)])
            for (r0, y0), (r1, y1) in zip(rings, rings[1:]):
                p, q_ = np.array(centre)+out*r0, np.array(centre)+out*r1
                m.beam("lead", v(p, y0), v(q_, y1), .12, .14, [out[0], .3, -out[1]])
    return rings


def cornice(w, a, b, far, out=.75, top=CORNICE, name="stone"):
    if far:
        w.box(name, a, b, top-.55, top, -.3, out)
        return
    w.cornice(name, a, b, top-.8, top, out)


def attic(w, spots, far, lo=CORNICE, hi=ATTIC, plain=False):
    """A low brick floor over the cornice."""
    if far and plain:
        return
    holes = [s.box(c-.42, lo+.35, c+.42, hi-.4) for c in spots]
    if far:
        for hole in holes:
            w.relief("glass", hole, 0, .03, "none")
    else:
        for c, hole in zip(spots, holes):
            w.relief("stone", hole.buffer(.18, join_style="mitre").difference(hole), 0, .07)
            w.relief("glass", hole, 0, .02, "none")
            w.relief("white", s.box(c-.42, (lo+hi)/2, c+.42, (lo+hi)/2+.06).union(s.box(c-.03, lo+.35, c+.03, hi-.4)), .02, .04, "none")
            w.relief("stone", s.Polygon([(c-.12, hi-.4), (c+.12, hi-.4), (c+.2, hi-.02), (c-.2, hi-.02)]), 0, .13)
    w.box("stone", 0, w.width, hi-.12, hi+.05, -.2, .1, (4,))


def dormers(w, spots, far, lo=ATTIC, back=2.0):
    for c in spots:
        w.box("slate", c-.75, c+.75, lo+.2, lo+1.6, -back-1, -back+.9, (0, 4))
        w.relief("white", s.box(c-.68, lo+.3, c+.68, lo+1.5), -back+.9, -back+.94, "none")
        w.relief("glass", s.box(c-.58, lo+.42, c-.04, lo+1.4).union(s.box(c+.04, lo+.42, c+.58, lo+1.4)), -back+.94, -back+.96, "none")


def chimney(m, ax, x, d, long, thick, y0, y1, far):
    """A stack of brick with a band and a head of stone, long across the street."""
    q = lambda o: [ax.at(x-thick/2-o, d-o-long), ax.at(x+thick/2+o, d-o*0-long), ax.at(x+thick/2+o, d+o), ax.at(x-thick/2-o, d+o)]
    m.prism("brick", ccw(q(0)), y0, y1)
    m.prism("stone", ccw(q(.14)), y1, y1+.35)
    if not far:
        flat(m, "stone", s.Polygon(q(.14)), y1, True)
        m.prism("stone", ccw(q(.03)), y1-1.3, y1-.95)
        for k in range(3):
            c = ax.at(x, d-long*(k+.5)/3)
            m.prism("brick", ccw([(c[0]+.16*np.cos(t), c[1]+.16*np.sin(t)) for t in np.arange(6)*np.pi/3]), y1+.35, y1+.85)


def gable(m, w, c, half, foot, apex, far, venetian=True):
    """A big gable with curved shoulders, bands and a window of three lights with round top in the middle."""
    d = .02
    side = [(1, 0), (.8, .1)] if far else [(1, 0), (.9, .02), (.8, .1), (.7, .24)]
    rise = apex-foot
    ring = [(c+half*x, foot+rise*y) for x, y in side] + [(c, apex)] + [(c-half*x, foot+rise*y) for x, y in side[::-1]]
    shape = s.Polygon([(c-half, CORNICE-.1), (c+half, CORNICE-.1), *ring])
    holes = []
    if venetian:
        holes = [s.box(c+x-.42, h, c+x+.42, h+1.5) for x in (-1.6, 0, 1.6) for h in (22.6,)] + [s.box(c+x-.4, 20.1, c+x+.4, 21.3) for x in (-1.6, 1.6)]
    w.relief("brick", shape, -.5, d, "all")
    band = lambda h: s.box(-99, h, 199, h+.38).intersection(shape)
    clear = s.box(c-2.4, CORNICE, c+2.4, 25.8) if venetian else s.Polygon()
    for h in (21.2, 23.4, 25.9) if apex > 27 else (21.2, 23.4):
        w.relief("stone", band(h).difference(clear), d, d+.02, "none")
    # The coping
    line = s.LineString(ring)
    cope = line.buffer(.28, cap_style="flat", join_style="mitre")
    w.relief("stone", cope, -.6, d+.22, "all")
    if venetian:
        panel = s.box(c-2.3, CORNICE, c+2.3, 24.5)
        w.relief("stone", panel if far else panel.difference(s.union_all(holes)), d, d+.12)
        for hole in holes:
            w.relief("glass", hole, d, d+(.14 if far else .03), "none")
            if not far:
                x0, y0, x1, y1 = hole.bounds
                w.relief("white", s.box(x0, (y0+y1)/2, x1, (y0+y1)/2+.06), d+.03, d+.05, "none")
        w.box("stone", c-2.45, c+2.45, 24.4, 24.62, 0, .45)
        if not far:
            w.box("stone", c-2.5, c+2.5, 21.95, 22.2, 0, .6)
        w.relief("stone", w.opening(c, .95, 24.6, 25.55, True, 3 if far else 6), d, d+.3)
        if not far:
            for x in (-2.35, -.8, .8, 2.35):
                w.lathe("stone", c+x, .32, [(.13, 22.2), (.12, 24.2), (.19, 24.4)], 6)


def ground(w, spans, far, name="grey", top=BAND):
    """The grey ground floor. spans has (from, to, kind): wall, arch, shop or gap."""
    L = w.width
    if far:
        w.relief(name, s.box(0, FOOT, L, top-.2), 0, .02, "none")
    holes = []
    for a, b, kind in spans:
        c = (a+b)/2
        if kind == "arch":
            t = np.linspace(0, np.pi, 9)
            half = (b-a)/2
            hole = s.Polygon([(a, 1.2), (b, 1.2), *[(c+half*np.cos(q), 3.0+.95*np.sin(q)) for q in t]])
            hole = s.box(a, 1.2, b, 3.75) if far else hole
        elif kind == "shop":
            hole = s.box(a, .9, b, 4.15)
        else:
            continue
        holes.append(hole)
        if far:
            w.relief("glass", hole, 0, .05, "none")
            continue
        w.relief("glass", hole, -.3, -.24, "none")
        for x in np.linspace(a, b, 4 if kind == "arch" else max(2, round((b-a)/.95)+1))[1:-1]:
            w.relief(name, s.box(x-.07, .8, x+.07, 4.3).intersection(hole), -.24, -.08)
        w.relief(name, s.box(a, 2.75, b, 2.92).intersection(hole), -.24, -.08)
        w.box(name, a-.1, b+.1, hole.bounds[1]-.18, hole.bounds[1], -.1, .1, (4,))
        if kind == "arch":
            w.relief(name, s.Polygon([(c-.16, 3.9), (c+.16, 3.9), (c+.26, 4.6), (c-.26, 4.6)]), 0, .14)
    if not far:
        w.relief(name, s.box(0, FOOT, L, top-.2).difference(s.union_all(holes)) if holes else s.box(0, FOOT, L, top-.2), -.3, 0, "holes")
        walls = s.box(0, .6, L, 4.3).difference(s.union_all(holes).buffer(.12, join_style="mitre")) if holes else s.box(0, .6, L, 4.3)
        for k in range(6):                                  # Flat blocks with grooves between
            w.relief(name, s.box(0, .75+k*.62, L, 1.3+k*.62).intersection(walls), 0, .05)
    w.box(name, -.1, L+.1, top-.25, top, -.2, .22, (4,))


def rail(w, a, b, d, far, high=1.25, hedge=False):
    """Iron railings on a low kerb. From far away they are one dark band, which also stops people."""
    if far:
        w.box("iron", a, b, FOOT, high-.15, d-.06, d+.06)
        return
    w.box("grey", a, b, FOOT, .16, d-.12, d+.12)
    for h in (.3, high-.2):
        w.box("iron", a, b, h, h+.05, d-.03, d+.03)
    n = max(1, round((b-a)/.42))
    for k in range(n+1):
        x = a+(b-a)*k/n
        w.box("iron", x-.025, x+.025, .16, high, d-.022, d+.022, (0, 1))
