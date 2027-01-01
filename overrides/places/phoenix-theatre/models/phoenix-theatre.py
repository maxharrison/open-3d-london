"""The Phoenix Theatre of 1930: a narrow white front that bows out over Charing Cross Road, and a brick and terracotta front in Phoenix Street.

OSM way/107056902 gives the plan and the 1 m survey the roofs. A camera fitted to one photo of each front gives their parts, within about
.3 m. The ground is 24.1 m above the sea.
The plan leaves a corner of 3 m2 open between the white front and the flats next to it. The front fills it, as in the photos.
Posters, names and the lit arch over the canopy are left out. The four columns behind the large poster come from an older photo.
No photo shows Flitcroft Street or the yards, so the walls there are plain."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

WHITE, STUCCO, BRICK = "stone", "stucco", "brick"
MATERIALS = {WHITE: (0xC9C3B4, 0, .7), STUCCO: (0xCBC9C2, 0, .85), BRICK: (0x946252, 0, .9), "glass": (0x343B40, .15, .2), "door": (0x3E211C, 0, .5),
             "iron": (0x2B2F33, .2, .6), "lead": (0x6F6E6B, 0, .9), "gold": (0xB8903C, .5, .4)}
FOOT = -3
O = np.array([529880-529900, 181140-181168])            # the points below are read from a plan with its corner at 529880, 181140
at = lambda *q: np.array(q, float)+O
OUTLINE = s.Polygon([at(*q) for q in ((1.84, 29.9), (2.5, 31.05), (3.68, 32.26), (13.94, 43), (15.7, 40.39), (25.24, 46.29), (35.77, 30.28), (26.65, 25.08),
                                      (31.72, 16.42), (19.76, 9.32), (14.9, 18.32), (18.82, 20.57), (14.78, 25.32), (14.25, 26.66), (4.23, 26), (1.89, 27.01), (1.64, 28.52))])
FLATS = s.Polygon([at(*q) for q in ((2.01, 24.07), (4.36, 25.92), (9.83, 27.15), (11, 26), (15, 11), (7.4, 4.4))])
L, R = at(19.76, 9.32), at(31.72, 16.42)                # Phoenix Street, from the flats to the east end
ALONG = (R-L)/np.linalg.norm(R-L)
IN = np.array([-ALONG[1], ALONG[0]])
# The white front from north to south: a wing, a bow and a wing
N0, B0, B1, S0 = at(3.68, 32.26), at(2.35, 31), at(1.95, 26.1), at(2.03, 24.12)


def bow(n, out=0.):
    """Points along the bow. out moves them towards the road."""
    t = np.linspace(-1, 1, n+1)
    chord = B1-B0
    side = np.array([chord[1], -chord[0]])/np.linalg.norm(chord)
    side *= np.sign(-side[0])
    return [B0+chord*(q+1)/2+side*(.8*(1-q*q)+out) for q in t]


def slab(m, name, shape, lo, hi, top=None, under=True):
    """An upright solid with a top, and a face below where it hangs free."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .02:
            continue
        m.prism(name, list(part.exterior.coords)[:-1], lo, hi, top)
        if under:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = [(q[0], lo, -q[1]) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                m.add(name, [c[::-1]])


def arch(c, half, lo, spring, n=8):
    t = np.linspace(0, np.pi, n+1)
    return s.Polygon([(c-half, lo), (c+half, lo), *zip(c+half*np.cos(t), spring+half*np.sin(t))])


def twisted(m, f, c, lo, hi, r, d):
    """A column with four thick strands that wind round it."""
    rows, n = 15, 8
    x, z = np.array([f.along[0], 0, -f.along[1]]), f.normal
    ring = []
    for k in range(rows+1):
        a = np.arange(n+1)*2*np.pi/n + k*.42
        q = np.where(np.arange(n+1) % 2, .74, 1.08)*r
        ring.append(f.at(c, lo+(hi-lo)*k/rows, d) + (q*np.cos(a))[:, None]*x + (q*np.sin(a))[:, None]*z)
    for p, q in zip(ring, ring[1:]):
        v = np.concatenate([np.stack([p[1:], p[:-1], q[:-1]], 1), np.stack([p[1:], q[:-1], q[1:]], 1)])
        m.add(WHITE, v[:, ::-1] if f.flip else v)


def phoenix_street(m, far):
    f = Front(m, L, R, L+IN)
    w, mid = f.width, 7.1
    wide, foot, head = 4.45, 4.85, 9.9                  # half the terracotta centre, and its pilasters
    a, b = mid-wide, mid+wide
    glass = [arch(mid+q, .7, foot, 8.9, 4 if far else 10) for q in (-1.82, 0, 1.82)]
    sides = [s.box(c-.48, lo, c+.48, hi) for c in (1.35, 12.8) for lo, hi in ((5.5, 7.15), (8.6, 9.7))]
    doors = s.box(3.3, 0, 9.25, 3.4)
    exits = [s.box(.35, 0, 1.15, 2.4), s.box(11.8, 0, 13.4, 2.4)]
    lattice = [s.box(1.75, .75, 2.85, 3.2), s.box(9.8, .75, 10.9, 3.2)]
    wall = s.box(0, FOOT, w, 11.2)
    if far:
        f.relief(BRICK, wall, 0, 0, "none")
        f.relief("door", doors, .04, .04, "none")
        for q in exits+lattice:
            f.relief("iron", q, .04, .04, "none")
        for q in sides:
            f.relief("glass", q, .05, .05, "none")
        f.box(WHITE, a, b, foot-.3, 11.9, -.3, .25, (0,))
        for q in glass:
            f.relief("glass", q, .3, .3, "none")
        f.box(WHITE, a-.4, b+.4, 11.1, 11.6, .2, .95)
    else:
        centre = s.box(a, 4.2, b, 11)
        holes = [*sides, doors, *exits, *lattice]
        f.relief(BRICK, wall.difference(s.union_all([*holes, centre])), 0, 0, "none")
        for q in holes:
            f.reveal(BRICK, q, -.5 if q in (doors, *exits) else -.22)
        f.box("iron", 0, 3.3, FOOT, .75, 0, .05, (0, 4))
        f.box("iron", 9.25, 11.6, FOOT, .75, 0, .05, (0, 4))
        # Three pairs of doors with round fans of glass above
        f.relief("door", doors, -.5, -.5, "none")
        f.box(WHITE, 3.3, 9.25, FOOT, .05, -.5, .02, (0, 4))
        for k in range(3):
            c = 3.3+5.95*(k+.5)/3
            t = np.linspace(0, np.pi, 9)
            f.relief("glass", s.Polygon([(c+.88*np.cos(q), 2.45+.72*np.sin(q)) for q in t]), -.46, -.46, "none")
            f.box("gold", c-.015, c+.015, 2.45, 3.1, -.47, -.43, (4,))
            for j in (-1, 1):
                f.relief("iron", s.box(c+j*.48-.36, .3, c+j*.48+.36, 1.15), -.47, -.47, "none")
                f.relief("iron", s.box(c+j*.48-.36, 1.35, c+j*.48+.36, 2.2), -.47, -.47, "none")
            if k:
                f.box("door", 3.3+5.95*k/3-.09, 3.3+5.95*k/3+.09, 0, 3.4, -.5, -.3, (0, 1, 4))
        for q in exits:
            f.relief("iron", q, -.5, -.5, "none")
        for q in lattice:                               # iron screens with a pattern in gold
            f.relief("iron", q, -.22, -.22, "none")
            x0, y0, x1, y1 = q.bounds
            for h in (y0+.65, y1-.65):
                p = s.Point((x0+x1)/2, h)
                f.relief("gold", p.buffer(.36, quad_segs=2).difference(p.buffer(.27, quad_segs=2)), -.2, -.2, "none")
        for q in sides:
            f.window(q, -.22, 3, 4 if q.bounds[1] < 6 else 3, wood="iron")
            x0, y0, x1, y1 = q.bounds
            f.surround(BRICK, q, .2, 0, .1)
        for c in (1.35, 12.8):
            f.pediment(BRICK, c-.95, c+.95, 7.55, .6, 0, .24)
        # The terracotta centre
        face = s.box(a, 4.1, b, head)
        f.relief(WHITE, face.difference(s.union_all(glass)), 0, .15, "all")
        for q in glass:
            f.reveal(WHITE, q, -.25, .15)
            x0, y0, x1, y1 = q.bounds
            f.window(q, -.25, 4, 9, .035, .06, wood="iron")
            f.box("iron", x0, x1, 6.95, 7.5, -.25, -.1, (4,))
            f.garland("gold", x0+.25, x1-.25, 7.3, .12, -.1, .06, 5)
            c = (x0+x1)/2
            ring = arch(c, .9, 8.9, 8.9, 10).difference(arch(c, .7, 8.8, 8.9, 10))
            f.relief(WHITE, ring, .15, .3)
            f.balustrade(WHITE, x0, x1, 4.3, 4.95, .22, .2, .07)
        for c in (mid-2.73, mid-.91, mid+.91, mid+2.73):
            f.box(WHITE, c-.24, c+.24, 4.2, 5.0, -.02, .5, (0,))
            f.lathe(WHITE, c, .27, [(.2, 5.0), (.2, 5.1), (.15, 5.18)], 8)
            twisted(m, f, c, 5.18, 8.6, .15, .27)
            f.lathe(WHITE, c, .27, [(.15, 8.6), (.18, 8.66), (.14, 8.72), (.25, 8.92)], 6, True)
            f.box(WHITE, c-.25, c+.25, 8.9, 9.0, .1, .52)
        for c in (3.1, 4.0, 10.2, 11.1):                # two fluted pilasters on each side
            f.box(WHITE, c-.42, c+.42, 4.2, 4.85, 0, .42, (0, 4))
            f.box(WHITE, c-.4, c+.4, 4.85, 5.0, .1, .4, (0, 4))
            f.box(WHITE, c-.33, c+.33, 5.0, 9.45, .1, .25, (0, 4))
            for k in range(5):
                x = c-.33+.66*(k+.5)/5
                f.box(WHITE, x-.045, x+.045, 5.1, 9.4, .25, .31, (4,))
            f.box(WHITE, c-.34, c+.34, 9.45, 9.75, .1, .34, (0, 4))
            f.box(WHITE, c-.4, c+.4, 9.75, 9.9, .1, .4, (4,))
        for x0, x1, d in ((a, b, .2), (a, 4.42, .36), (9.78, b, .36)):
            f.box(WHITE, x0, x1, head, 10.2, 0, d, (4,))
            f.box(WHITE, x0, x1, 10.2, 10.85, 0, d-.06, (4, 0))
        for k in range(17):                             # the carved frieze, as rows of bumps
            f.bump(WHITE, a+.4+(b-a-.8)*k/16, 10.52+.07*(-1)**k, .19, .13 if 2 < k < 14 else .3, .09)
        f.cornice(WHITE, a, b, 10.85, 11.6, .8, .12)
        f.row(WHITE, a, b, .5, .2, 11.0, 11.3, .3, .68)
        f.box(WHITE, a, b, 11.55, 11.9, -.4, .2)
        for x0, x1 in ((0, a), (b, w)):                 # brick to both sides
            f.box(WHITE, x0, x1, 11.2, 11.3, -.4, .08)
            f.box(BRICK, x0, x1, 10.35, 10.55, 0, .1, (4,))
    for x in (0, w-.12):
        f.box(BRICK, x, x+.12, FOOT, 11.2, -.7, -.01, (0,))
    # The dark roof with four dormers
    f.box(BRICK, 0, w, 10.6, 11.2, -.4, -.02, (0,))
    f.sweep("lead", [(-.35, 11.15), (-1.3, 13)], 0, w, False)
    for x in (0, w-.3):
        f.box(BRICK, x, x+.3, 11.15, 13.1, -1.35, -.3, (0,))
    for c in (1.7, 5.3, 8.9, 12.5):
        f.box(BRICK, c-.65, c+.65, 11.15, 12.55, -1.3, -.35, (0, 4))
        f.box("lead", c-.8, c+.8, 12.5, 12.68, -1.3, -.15)
        f.relief("glass", s.box(c-.45, 11.75, c+.45, 12.4), -.32, -.32, "none")
        if not far:
            f.box("iron", c-.03, c+.03, 11.75, 12.4, -.35, -.28, (4,))
            f.box("iron", c-.45, c+.45, 12.05, 12.1, -.35, -.28, (4,))
    # The canopy: a dark iron edge with pale panels, and gilt birds on top
    f.box("iron", 0, w, 3.65, 4.1, -.05, 1.6)
    if far:
        return
    f.relief(STUCCO, s.box(.1, 3.7, w-.1, 4.0), 1.6, 1.61, "none")
    n = 10
    for k in range(n):
        x0, x1 = w*k/n, w*(k+1)/n
        f.box("iron", x0-.06 if k else 0, x0+.06, 3.65, 4.1, 1.6, 1.66, (4,))
        for p, q in (((x0, 3.72), (x1, 3.98)), ((x0, 3.98), (x1, 3.72))):
            line = s.LineString([p, q]).buffer(.028, cap_style="flat")
            f.relief("iron", line, 1.63, 1.63, "none")
        c = (x0+x1)/2
        f.bump("gold", c, 4.24, .1, 1.45, .12)
        for j in (-1, 1):
            f.relief("gold", s.Polygon([(c, 4.1), (c+j*.2, 4.25), (c+j*.17, 4.5), (c+j*.06, 4.3)]), 1.44, 1.5)


def charing_cross(m, far):
    n = 4 if far else 12
    path = [N0, *bow(n), S0]
    back = [at(4.34, 25.95), at(5.0, 26.15), at(5.6, 31.4), at(4.9, 33.5)]
    whole = s.Polygon([*path, *back]).buffer(0)
    zone = s.Polygon([*path, at(2.03, 20), at(-4, 20), at(-4, 38), at(3.68, 36)]).buffer(0)

    def ledge(out):
        """The front with an edge that hangs out over the road."""
        return whole.union(whole.buffer(out, join_style="mitre").intersection(zone.union(whole))).difference(FLATS.buffer(.02))
    if far:
        slab(m, STUCCO, whole, FOOT, 13.5, under=False)
        slab(m, STUCCO, ledge(.55), 13.5, 14.3, "lead")
        for k, (a, b) in enumerate(zip(path, path[1:])):
            f = Front(m, a, b, at(4, 28))
            f.relief("glass", s.box(.25 if k in (0, 5) else 0, 12.1, f.width-(.25 if k in (0, 5) else 0), 13.1), .04, .04, "none")
            if 0 < k < 5:
                f.relief("lead", s.box(0, 4.7, f.width, 9.4), .04, .04, "none")
                f.box(STUCCO, f.width/2-.18, f.width/2+.18, 4.7, 9.4, 0, .2, (0, 1, 4))
                f.box(STUCCO, 0, f.width, 9.9, 10.8, 0, .2, (4,))
            if k in (2, 4):
                f.relief("door", s.box(.1, 0, f.width-.1, 2.9), .04, .04, "none")
    else:
        slab(m, STUCCO, whole, FOOT, 4.7, under=False)
        room = s.Polygon([*bow(n, .5), *bow(n, -1.1)[::-1]]).buffer(0)
        slab(m, STUCCO, whole.difference(room), 4.7, 9.5, under=False)
        slab(m, STUCCO, whole, 9.5, 12.0)
        loggia = s.Polygon([*path, S0+(.6, .5), *bow(n, -.7)[::-1], N0+(.75, -.2)]).buffer(0)
        deep = loggia.buffer(.05, join_style="mitre")
        slab(m, STUCCO, whole.difference(deep), 12.0, 13.2, under=False)
        slab(m, "glass", whole.intersection(deep).difference(loggia), 12.0, 13.2, under=False)
        slab(m, STUCCO, whole, 13.2, 13.5)
        slab(m, STUCCO, ledge(.35), 13.5, 13.7, under=True)
        slab(m, STUCCO, ledge(.65), 13.7, 14.2, "lead")
        for lo, hi, out in ((9.7, 9.95, .1), (10.35, 10.6, .22), (10.6, 10.8, .38)):   # mouldings over the columns
            slab(m, STUCCO, s.Polygon([*bow(n, out), *bow(n, -.1)[::-1]]).buffer(0), lo, hi)
        slab(m, STUCCO, ledge(.12), 11.85, 12.05)
        # The columns, two half ones at the ends, and dark tall windows behind them
        rows = bow(100, -.45)
        for q in (3, 22, 41, 59, 78, 97):
            f = Front(m, rows[q-3], rows[q+3], at(4, 28))
            f.column(STUCCO, f.width/2, 4.7, 9.5, .2, 0, "corinthian", sides=10, cap="gold")
        rows = bow(8, -1.08)
        for k in (1, 3, 4, 6):
            f = Front(m, rows[k], rows[k+1], at(4, 28))
            f.relief("glass", s.box(.08, 4.9, f.width-.08, 8.4), .03, .03, "none")
        # Piers between the openings below the roof
        rows = bow(100, -.2)
        for q in (3, 26.5, 50, 73.5, 97):
            f = Front(m, rows[int(q)-3], rows[int(q)+3], at(4, 28))
            c = f.width/2
            f.box(STUCCO, c-.19, c+.19, 12.0, 13.25, -.25, .2, (0, 1))
            f.relief(WHITE, s.box(c-.09, 12.2, c+.09, 13.0), .2, .24)
        for a, b, one in ((N0, B0, 0), (B1, S0, 1)):
            f = Front(m, a, b, at(4, 28))
            w = f.width
            for x0, x1 in ((0, .3), (w-.3, w)):
                f.box(STUCCO, x0, x1, 12.0, 13.25, -.4, .02, (0, 1))
                f.relief(WHITE, s.box(x0+.07, 12.2, x1-.07, 13.0), .02, .06)
            f.relief(WHITE, s.box(.25, 5, w-.25, 10.8).difference(s.box(.33, 5.08, w-.33, 10.72)), 0, .04)   # the frames where posters hang
            f.box("iron", 0, w, FOOT, 1.0, 0, .03, (0, 4))
        rows = bow(n)
        for k in range(n):                              # doors in the bow, and the dark foot of the wall
            f = Front(m, rows[k], rows[k+1], at(4, 28))
            if k in (1, 2, 3, 6, 7, 8, 9):
                f.relief("door", s.box(0, 0, f.width, 3.0), .03, .03, "none")
                for lo, hi in ((.25, .8), (.95, 1.5), (1.65, 2.2), (2.35, 2.85)):
                    f.relief("iron", s.box(.08, lo, f.width-.08, hi), .04, .04, "none")
            else:
                f.box("iron", 0, f.width, FOOT, 1.0, 0, .03, (0, 4))
        for k in (1, 6):                                # the frames of the doors
            for p, q in ((rows[k], rows[k+1]), (rows[4 if k == 1 else 10], rows[3 if k == 1 else 9])):
                t = (q-p)/np.linalg.norm(q-p)
                slab(m, STUCCO, s.Point(p-t*.06).buffer(.09, quad_segs=1), 0, 3.1, under=False)
    # The canopy round the front
    reach = s.Polygon([at(2.03, 24.15), at(-4, 24.15), at(-4, 38), at(4.2, 35), at(4.9, 33.5)])
    lid = whole.buffer(1.5, join_style="mitre", mitre_limit=2).intersection(reach).difference(FLATS.buffer(.02)).difference(whole.buffer(-.1))
    slab(m, "iron", lid, 3.45, 4.2, "lead")
    if not far:
        slab(m, "lead", lid.buffer(.05, join_style="mitre").difference(FLATS.buffer(.02)).difference(whole.buffer(-.05)), 3.6, 4.05)
    return whole


def body(m, far, front):
    """The roofs behind both fronts, with heights from the survey."""
    box = lambda s0, s1, d0, d1: s.Polygon([L+ALONG*x+IN*y for x, y in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))])
    shape = OUTLINE.difference(box(-1, 15, -2, .04 if far else .6)).difference(front.buffer(.01)).buffer(0)
    face = box(-1, 15, 0, 1.3).intersection(shape)
    street = box(-6, 15, 1.3, 13.5).intersection(shape).difference(s.Polygon([at(*q) for q in ((10, 21), (14.9, 18.3), (18.8, 20.6), (22, 23), (17, 32), (9, 32))]))
    foyer = s.Polygon([at(*q) for q in ((10, 36.8), (13, 36.8), (21.5, 23), (18.8, 20), (13, 20), (9.7, 26))]).intersection(shape).difference(street)
    e0, e1 = at(25.24, 46.29), at(35.77, 30.28)         # the seats lie along this edge
    u = (e1-e0)/np.linalg.norm(e1-e0)
    v = np.array([u[1], -u[0]])
    done = s.union_all([face, street, foyer])
    for lo, hi, a, b in ((-2, 5, 11.1, 12.75), (5, 14.5, 12.75, 12.75), (14.5, 20, 12.75, 11.2)):
        strip = s.Polygon([e0+u*x+v*y for x, y in ((lo, -1), (hi, -1), (hi, 15), (lo, 15))]).intersection(shape).difference(done)
        lo = max(lo, 0)
        hi = min(hi, 19.16)
        done = done.union(strip)
        level = lambda q: float(np.interp((np.asarray(q)-e0)@u, (lo, hi), (a, b)))
        for part in s.get_parts(strip):
            if part.geom_type != "Polygon" or part.area < .05:
                continue
            ring = np.asarray(s.geometry.polygon.orient(part).exterior.coords)
            for p, q in zip(ring, ring[1:]):
                A, B, C, D = (p[0], FOOT, -p[1]), (q[0], FOOT, -q[1]), (q[0], level(q), -q[1]), (p[0], level(p), -p[1])
                m.add(BRICK, [[A, B, C], [A, C, D]])
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                m.add("lead", [[(q[0], level(q), -q[1]) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]])
    for name, part, h in ((BRICK, face, 11.1), (BRICK, street, 13), (BRICK, foyer, 14.25), (STUCCO, shape.difference(done), 10.5)):
        slab(m, name, part, FOOT, h, "lead", False)
    slab(m, BRICK, box(-6, 8.6, 2.8, 9.3).intersection(shape), 12.9, 17.1, "lead", False)
    slab(m, BRICK, box(2.5, 10, 9.3, 13.2).intersection(shape), 12.9, 15, "lead", False)
    # Flitcroft Street: a plain wall with a band, two doors and a few windows
    a, b = at(4.9, 33.55), at(13.94, 43)
    f = Front(m, a, b, at(12, 34))
    for c in (4.5, 10.5):
        f.relief("door", s.box(c-.8, 0, c+.8, 2.5), .03, .03, "none")
    for c in (2.2, 6.5, 8.6, 12):
        f.relief("glass", s.box(c-.45, 5.4, c+.45, 6.9), .03, .03, "none")
    f.box(STUCCO, 0, f.width, 10.1, 10.5, 0, .12, (4,))


def build(far=False):
    m = Model(MATERIALS)
    phoenix_street(m, far)
    body(m, far, charing_cross(m, far))
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "phoenix-theatre.glb")
    build(True).save(here / "phoenix-theatre-far.glb")
