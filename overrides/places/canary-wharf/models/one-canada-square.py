"""One Canada Square. The plan is a square core with a slab of offices on each side, so every corner steps back.
OSM way/5986754 and its parts, from E537550 N180304, give the axes, the slab width, the podium outline and the
tip at 235 m. The 1 m survey gives the roofs of the slabs and the core and the foot of the pyramid. Photo 49 gives
the floor height between them and the street. Photos 33 and 51 give the slab projection."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"glass": (0x8FA9A4, 0, .08), "glass:blind": (0xDDE4DC, 0, .08), "glass:dark": (0x4F6567, 0, .08),
             "dark": (0x343B3F, .2, .5), "steel": (0x9AA0A7, .28, .4), "rib": (0x7D838A, .4, .38),
             "roof": (0x656B74, .4, .4), "chrome": (0xB9BCC0, .75, .28)}
BAY, FLOOR = 2.96, 4.04
SLAB, CORE, FACE = 21.7, 24.8, 27.9            # Half widths of a slab and the core, and the slab front from the centre
ROWS = [(14.46 + FLOOR*k, 17.26 + FLOOR*k) for k in range(43)]
UPPER = [(188, 191.2), (192.3, 195.5), (196.6, 199.8), (200.9, 204.1)]
SHOULDER, CROWN, EAVES, TIP = 188, 206, 209.9, 235
PODIUM, FEET, KNEE = 18.3, 9.1, 13.2           # Podium roof, and the bottom and top of the steel triangles
END = SLAB - 7*BAY                             # Plain steel at each end of a slab
TURNS = [np.array(v) for v in ((1, 0), (0, 1), (-1, 0), (0, -1))]     # East, north, west, south along the tower's axes


def wall(m, side, r, a, b):
    """A wall on one side, r out from the centre. s runs anticlockwise from a to b."""
    n = TURNS[side]
    t = np.array([-n[1], n[0]])
    return Front(m, n*r + t*a, n*r + t*b, n*(r-1) + t*(a+b)/2)


def flat(f, name, a, b, lo, hi, d):
    f.relief(name, s.box(a, lo, b, hi), d, d, "none")


def curtain(f, cells, rows, lo, hi, rng, ribs=(), steel="steel"):
    """Windows behind a grid of steel. Bands and piers run the whole way, so each costs a few triangles."""
    w, deep = f.length, -.24
    flat(f, "glass", 0, w, lo, hi, deep)
    for a, b in cells:
        for z0, z1 in rows:
            r = rng.random()
            if r < .34:
                flat(f, "glass:blind" if r < .14 else "glass:dark", a, b, z0, z1, deep+.02)
            elif r < .5:                       # A blind half down
                flat(f, "glass:blind", a, b, z1 - (z1-z0)*rng.uniform(.25, .6), z1, deep+.02)
        for x in (a, (a+b)/2, b) if b-a > 1.2 else (a, b):
            flat(f, "dark", x-.045, x+.045, lo, hi, deep+.06)
    for z0, z1 in rows:
        for z in (z0 + .04, z0 + .27*(z1-z0), z1 - .04):
            flat(f, "dark", 0, w, z-.045, z+.045, deep+.05)
    edges = [lo, *[z for row in rows for z in row], hi]
    for a, b in zip(edges[::2], edges[1::2]):
        if b-a > .02:
            f.box(steel, 0, w, a, b, deep, 0, (3, 4, 5))
    edges = [0, *[x for cell in cells for x in cell], w]
    for a, b in zip(edges[::2], edges[1::2]):
        if b-a > .02:
            f.box(steel, a, b, lo, hi, deep, .02, (0, 1, 4))
    for (_, a), (b, _) in zip(rows, rows[1:]):
        flat(f, "dark", 0, w, (a+b)/2 - .035, (a+b)/2 + .035, .035)
    for x in ribs:
        flat(f, "rib", x-.17, x+.17, lo, hi, .045)
        for c in (x-.09, x+.09):
            f.box(steel, c-.05, c+.05, lo, hi, .04, .15, (0, 1, 4))


def bays(n, half, start):
    return [(start + BAY*(k+.5) - half, start + BAY*(k+.5) + half) for k in range(n)]


SLAB_CELLS = bays(14, .95, END)
SLAB_RIBS = [END + BAY*k for k in range(15)]
HALF = CORE - 8*BAY                            # The narrow window at each corner of the core
CORE_CELLS = [(.1, HALF-.3), *bays(16, 1.2, HALF), (2*CORE-HALF+.3, 2*CORE-.1)]
CORE_RIBS = [HALF + BAY*k for k in range(17)]


def square(r):
    return [(-r, -r), (r, -r), (r, r), (-r, r)]


def railing(f, a, b, z, step=2.2):
    f.box("rib", a, b, z+.95, z+1.05, -.2, -.1, (4,))
    f.box("rib", a, b, z+.5, z+.6, -.2, -.1, (4,))
    for x in np.linspace(a, b, max(2, round((b-a)/step)+1)):
        f.box("rib", x-.05, x+.05, z, z+1.05, -.2, -.1, (0, 4))


def shaft(m, side, rng):
    f = wall(m, side, FACE, -SLAB, SLAB)
    curtain(f, SLAB_CELLS, ROWS, KNEE, SHOULDER, rng, SLAB_RIBS)
    f.box("steel", 0, f.length, SHOULDER-.9, SHOULDER, -.4, 0, (0, 2, 3, 5))
    f.box("rib", 0, f.length, SHOULDER+.35, SHOULDER+.45, -.25, -.15, (4,))
    for x in SLAB_RIBS:
        f.box("rib", x-.05, x+.05, SHOULDER, SHOULDER+.45, -.25, -.15, (0, 4))
    # The returns of the slab, and the strips of the core beside it.
    exposed = CORE - SLAB
    n, t = TURNS[side], np.array([-TURNS[side][1], TURNS[side][0]])
    for sign in (-1, 1):
        a, b = n*FACE + t*sign*SLAB, n*CORE + t*sign*SLAB
        g = Front(m, a, b, a - t*sign)
        curtain(g, [(.8, 2.7)], ROWS[1:], PODIUM-.4, SHOULDER, rng, (.42,))
        a, b = (-CORE, -SLAB) if sign < 0 else (SLAB, CORE)
        c = wall(m, side, CORE, a, b)
        cells = [(.1, HALF-.3), (HALF+.3, exposed)]
        if sign > 0:
            cells = [(exposed-y, exposed-x) for x, y in reversed(cells)]
        curtain(c, cells, ROWS[1:], PODIUM-.4, SHOULDER-1, rng, (HALF if sign < 0 else exposed-HALF,))
    u = wall(m, side, CORE, -CORE, CORE)
    # The four rows at the top are darker than the shaft in every photo.
    curtain(u, CORE_CELLS, UPPER, SHOULDER-1, CROWN, rng, CORE_RIBS, "roof")
    u.box("roof", 0, u.length, CROWN-.5, CROWN, -.4, 0, (0, 2, 3, 5))


def triangles(m, side, far=False):
    """Louvres behind a row of steel triangles, two bays wide, that stand on the columns."""
    f = wall(m, side, FACE, -SLAB, SLAB)
    w = f.length
    if far:
        flat(f, "rib", 0, w, FEET, KNEE, -.3)
    else:
        flat(f, "dark", 0, w, FEET, KNEE+1, -.45)
    if not far:
        for k in range(7):
            z = FEET + .3 + .55*k
            f.box("steel", 0, w, z, z+.29, -.42, -.12, (3, 4, 5))
    for a, b in ((0, END-.05), (w-END+.05, w)):
        f.box("steel", a, b, FEET, KNEE, -.45, .02, (0, 1, 4))
    for k in range(1, 14, 2):
        for sign in (-1, 1):
            a, b = END + BAY*k, END + BAY*(k+sign)
            leg = s.Polygon([(a, KNEE), (a - sign*.45, KNEE), (b - sign*.9, FEET), (b, FEET), (b, FEET+.6), (a + sign*.45, KNEE)])
            leg = leg.intersection(s.box(0, FEET, w, KNEE))
            f.relief("steel", leg, -.42, .0, "none" if far else "all")
    if not far:
        for k in range(2, 14, 2):
            x = END + BAY*k
            f.box("steel", x-.3, x+.3, FEET, KNEE, -.42, .03, (0, 1, 4))
            f.box("rib", x-.09, x+.09, FEET, KNEE, 0, .15, (0, 1, 4))


def columns(f, d, top, far, sides=14):
    for k in range(2, 14, 2):
        x = END + BAY*k
        if far:
            f.box("chrome", x-.45, x+.45, -3, top, d-.45, d+.45, (0,))
        else:
            f.lathe("chrome", x, d, [(.5, -3), (.5, top), (.36, top+.12), (.01, top+.13)], sides)
            f.lathe("rib", x, d, [(.56, -.2), (.56, .28), (.5, .3)], sides)


def grid(f, a, b, lo, hi, cols, rows, d, name="glass"):
    """A window set back in the wall, with steel bars. The hole itself is cut by the caller."""
    flat(f, name, a, b, lo, hi, d)
    for x in np.linspace(a, b, cols+1):
        f.box("steel", max(a, x-.06), min(b, x+.06), lo, hi, d, d+.09, (0, 1, 4))
    for z in np.linspace(lo, hi, rows+1)[(0 if lo > .5 else 1):]:
        flat(f, "steel", a, b, max(lo, z-.06), min(hi, z+.06), d+.085)


def lobby(m, side):
    """Tall glazing behind the columns, 2.6 m in from the slab front."""
    back = wall(m, side, FACE-2.6, -SLAB, SLAB)
    w, holes = back.length, []
    for k in range(7):
        c = END + BAY*(2*k+1)
        holes += [s.box(c-2.3, 3.8, c+2.3, 7.2), s.box(c-2.3, -.1, c+2.3, 2.75)]
    back.relief("steel", s.box(0, -3, w, FEET).difference(s.union_all(holes)), -.3, 0, "holes")
    for k in range(7):
        c = END + BAY*(2*k+1)
        grid(back, c-2.3, c+2.3, 3.8, 7.2, 4, 3, -.28)
        grid(back, c-2.3, c+2.3, -.1, 2.75, 5, 1, -.28, "glass:dark")
        flat(back, "dark", c-2.3, c+2.3, 7.7, 7.78, .02)
        if k in (2, 4):
            # Doors in a steel portal, with a plain plate over them.
            for x in (-1.75, 1.55):
                back.box("steel", c+x, c+x+.2, -.2, 3.1, -.2, .8)
            back.box("steel", c-1.75, c+1.75, 2.45, 3.5, -.2, .9)
            for x in (-1.5, -.75, .05, .8):
                flat(back, "glass", c+x, c+x+.68, .1, 2.35, .3)
            for x in (-1.55, -.8, -.03, .73, 1.48):
                back.box("dark", c+x, c+x+.06, 0, 2.45, .25, .36, (0, 1, 4))
            back.box("dark", c-1.55, c+1.55, 2.35, 2.45, .25, .36, (1, 4))
    f = wall(m, side, FACE, -SLAB, SLAB)
    f.box("steel", 0, w, FEET-.28, FEET, -2.6, .42)
    f.box("rib", 0, w, FEET-.12, FEET-.04, .42, .5, (4,))
    for k in range(29):                        # Small lamps under the ledge
        x = (k+.5)*w/29
        f.box("dark", x-.07, x+.07, FEET-.36, FEET-.28, .1, .24, (1,))
    columns(f, 0, FEET+.75, False)


def wing(m):
    """The low link to the pavilion on the square, on the part of the outline that stands out to the east.
    The pavilion of way/195382150 touches its front, so only the two ends and the roof show."""
    out, half = 34.3, 21.2
    m.prism("steel", [(FACE-.3, -half), (out, -half), (out, half), (FACE-.3, half)], -3, FEET)
    for side, a, b in ((1, -out, -FACE), (3, FACE, out)):
        f = wall(m, side, half, a, b)
        flat(f, "glass", 1.3, f.length-.5, .3, 3.6, .03)
        flat(f, "glass", 1.3, f.length-.5, 4.6, 7.9, .03)
        for x in (1.3, 2.8, 4.3, f.length-.5):
            f.box("steel", x-.05, x+.05, .3, 7.9, 0, .1, (0, 1, 4))


def podium(m, rng, far):
    """Four blocks fill the corners up to the first office floor, as in 26 and 49."""
    x1, y1 = 29.1, 27.6
    for sx in (-1, 1):
        for sy in (-1, 1):
            ring = [(sx*(SLAB-.3), sy*(SLAB-.3)), (sx*x1, sy*(SLAB-.3)), (sx*x1, sy*y1), (sx*(SLAB-.3), sy*y1)]
            if far:
                m.prism("steel", ring, -3, PODIUM)
                for side, r, a, b in ((0 if sx > 0 else 2, x1, SLAB, y1), (1 if sy > 0 else 3, y1, SLAB, x1)):
                    n = TURNS[side]
                    t = np.array([-n[1], n[0]])
                    sign = np.sign(t @ [sx, sy])
                    f = wall(m, side, r, *sorted((sign*a, sign*b)))
                    for lo, hi in (ROWS[0], (9.9, 12.7), (.4, 3.8)):
                        flat(f, "glass", .5, f.length-.5, lo, hi, .3)
                continue
            m.prism("steel", [(p[0]*.985, p[1]*.985) for p in ring], -3, PODIUM-.6)
            for side, r, a, b in ((0 if sx > 0 else 2, x1, SLAB, y1), (1 if sy > 0 else 3, y1, SLAB, x1)):
                n = TURNS[side]
                t = np.array([-n[1], n[0]])
                sign = np.sign(t @ [sx, sy])
                f = wall(m, side, r, *sorted((sign*a, sign*b)))
                w = f.length
                cells = [(w*k/2 + w/4 - .95, w*k/2 + w/4 + .95) for k in range(2)]
                curtain(f, cells, [(.4, 3.8), (5.4, 8.2), (9.9, 12.7), ROWS[0]], -3, PODIUM, rng, (w/2,))
                f.box("steel", 0, w, PODIUM-.7, PODIUM, -.4, 0, (0, 2, 3, 5))
                railing(f, .1, w-.1, PODIUM)


def pyramid(m, far):
    r = SLAB - .1
    m.prism("mid" if far else "rib", square(r - (0 if far else .5)), CROWN-.6, EAVES, "roof")
    apex = np.array([0, TIP-.6 if not far else TIP, 0])
    base = [np.array([x, EAVES, -y]) for x, y in square(r+.1)]
    for a, b in zip(base, base[1:] + base[:1]):
        m.add("roof", [[a, b, apex]])
    if far:
        return
    for side in range(4):
        f = wall(m, side, r, -r, r)
        w = f.length
        for k in range(6):                     # The gallery behind its rails
            z = CROWN + .1 + .58*k
            f.box("steel", 0, w, z, z+.2, -.25, 0, (3, 5))
        for x in np.linspace(.15, w-.15, 21):
            f.box("rib", x-.09, x+.09, CROWN-.4, EAVES, -.2, .06, (0, 1, 4))
        f.box("steel", 0, w, EAVES-.35, EAVES+.05, -.5, .12, (4,))
        rise = np.array([0, TIP-.6-EAVES, 0]) - f.normal*(r+.1)
        lean = np.cross(np.array([f.along[0], 0, -f.along[1]]), rise)
        lean *= np.sign(lean[1]) / np.linalg.norm(lean)
        n = 30                                 # Standing seams from the eaves up to the hips
        for k in range(1, n):
            x = -1 + 2*k/n
            foot = f.at((x+1)*w/2, EAVES, .1)
            m.beam("roof", foot, foot + rise*(1-abs(x))*.995, .13, .26, lean)
    for p in base:
        m.beam("rib", p, p + (apex-p)*.99, .4, .3, np.array([p[0], 40, p[2]])/50)
    for z, half in ((TIP-1.5, .75), (TIP-.7, .3)):
        m.prism("rib", square(half), z, z+.7)


def roofs(m, far):
    """The flat tops of the slabs, the core and the podium, and the walls between them for the simple file."""
    top = SHOULDER - (.5 if not far else .02)
    for side in range(4):
        n, t = TURNS[side], np.array([-TURNS[side][1], TURNS[side][0]])
        ring = [n*(CORE-.5) - t*SLAB, n*(FACE-.3) - t*SLAB, n*(FACE-.3) + t*SLAB, n*(CORE-.5) + t*SLAB]
        m.prism("steel", ring, top-.05, top)
    m.prism("steel", square(CORE-.3), CROWN-.5, CROWN-.4 if not far else CROWN)


def merged(cells, n):
    """Join every n windows into one with the same area, so that the grid does not shimmer from far away."""
    groups = [cells[k:k+n] for k in range(0, len(cells), n)]
    bars = [sum(b[0]-a[1] for a, b in zip(g, g[1:]))/2 for g in groups]
    return [(g[0][0] + bar, g[-1][1] - bar) for g, bar in zip(groups, bars)]


def simple(m):
    """A calmer grid, as flat bands and piers 0.5 m in front of dark walls: one bar for three floors and two bays."""
    deep, rows, cells = -.5, merged(ROWS, 3), merged(SLAB_CELLS, 2)
    for side in range(4):
        n, t = TURNS[side], np.array([-TURNS[side][1], TURNS[side][0]])
        f = wall(m, side, FACE, -SLAB, SLAB)
        w = f.length
        flat(f, "glass", 0, w, KNEE if side != 2 else -3, SHOULDER, deep)
        edges = [KNEE if side != 2 else -3, *[z for row in rows for z in row], SHOULDER]
        for a, b in zip(edges[::2], edges[1::2]):
            flat(f, "steel", 0, w, a, b, 0)
        edges = [0, *[x for cell in cells for x in cell], w]
        for a, b in zip(edges[::2], edges[1::2]):
            flat(f, "steel", a, b, KNEE, SHOULDER, 0)
        for sign in (-1, 1):
            a, b = n*FACE + t*sign*SLAB, n*CORE + t*sign*SLAB
            g = Front(m, a, b, a - t*sign)
            flat(g, "glass", 0, g.length, PODIUM-.1, SHOULDER, deep)
            flat(g, "steel", 0, .8, PODIUM-.1, SHOULDER, 0)
            flat(g, "steel", 2.7, g.length, PODIUM-.1, SHOULDER, 0)
            edges = [z for row in rows[1:] for z in row]
            for lo, hi in zip(edges[1::2], [*edges[2::2], SHOULDER]):
                flat(g, "steel", .8, 2.7, lo, hi, 0)
            c = wall(m, side, CORE, *((-CORE, -SLAB) if sign < 0 else (SLAB, CORE)))
            flat(c, "mid", 0, c.length, PODIUM-.1, SHOULDER, 0)
        u = wall(m, side, CORE, -CORE, CORE)
        flat(u, "glass", 0, u.length, SHOULDER-.1, CROWN, deep)
        edges = [SHOULDER-.1, *[z for row in merged(UPPER, 2) for z in row], CROWN]
        for a, b in zip(edges[::2], edges[1::2]):
            flat(u, "roof", 0, u.length, a, b, 0)
        for x in CORE_RIBS[::2]:
            flat(u, "roof", x-.6, x+.6, SHOULDER, CROWN, 0)


def tower(far):
    m = Model({**MATERIALS, "mid": (0x80878D, .15, .45)} if far else MATERIALS)
    rng = np.random.default_rng(1)
    if far:
        simple(m)
    else:
        for side in range(4):
            shaft(m, side, rng)
        # No photo shows the west foot, where the shopping centre joins. The grid goes on down.
        curtain(wall(m, 2, FACE, -SLAB, SLAB), SLAB_CELLS, [(.4, 3.8), (5.4, 8.2), (9.9, 12.7)], -3, KNEE, rng, SLAB_RIBS)
    for side in (0, 1, 3):
        triangles(m, side, far)
        if side == 0:
            continue
        if far:
            f = wall(m, side, FACE, -SLAB, SLAB)
            back = wall(m, side, FACE-2.6, -SLAB, SLAB)
            flat(back, "mid", 0, back.length, -3, FEET, 0)
            f.box("steel", 0, f.length, FEET-.5, FEET, -2.6, .4)
            columns(f, 0, FEET, True)
        else:
            lobby(m, side)
    wing(m)
    podium(m, rng, far)
    roofs(m, far)
    pyramid(m, far)
    # Turn from the tower's axes to the grid. Its centre is 1.95 m west and 0.25 m south of the point, along them.
    turn = np.radians(-8.05)
    c, z = np.cos(turn), np.sin(turn)
    for parts in m.tris.values():
        for k, part in enumerate(parts):
            x, y = part[..., 0] - 1.95, -part[..., 2] - .25
            parts[k] = np.stack([c*x - z*y, part[..., 1], -(z*x + c*y)], -1)
    m.save(Path(__file__).with_name("one-canada-square-far.glb" if far else "one-canada-square.glb"))


tower(False)
tower(True)
