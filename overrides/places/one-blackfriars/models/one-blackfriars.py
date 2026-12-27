"""One Blackfriars, "the Vase": a glass tower that is narrow at the foot, widest at two thirds of its height and leans
back to a sloping crown above that.

OSM gives the plan at every second floor. This script draws a smooth surface through those plans. The survey gives the
shape of the roof and the canopy, the photos the bays, the floors, the louvres and the ground floor."""

from pathlib import Path

import numpy as np

from kit import Model

GLASS, DEEP, PALE, CROWN = "glass", "glass:deep", "glass:pale", "glass:crown"
DARK, FRAME, WHITE, STONE = "dark", "frame", "white", "stone"
MATERIALS = {GLASS: (0x8FB8DF, .4, .1), DEEP: (0x6E9BC6, .4, .1), PALE: (0xB4CDE4, .35, .12), CROWN: (0xD3E2EA, .2, .15),
             DARK: (0x1F262D, .2, .5), FRAME: (0x4F6070, .3, .5), WHITE: (0xD9E0E3, .1, .5), STONE: (0xB3ADA3, 0, .9)}

# Corners of the plan from OSM, anticlockwise from the west corner: at the ground, at the widest floor and higher up.
# Between these three heights every corner moves along a straight line. The last six run round the north end.
LOW = [(-13, 2.31), (-9.59, -8.77), (-2.96, -10.27), (3.43, -13.05), (12.75, -6.16), (14.99, 12.77), (14.48, 17.19),
       (12.09, 20.93), (8.3, 23.25), (3.87, 23.68), (-.3, 22.12), (-3.36, 18.91)]
WIDE = [(-19.17, -2.7), (-16.3, -19.83), (-7.03, -22), (2.09, -25.97), (14.3, -14.13), (16.32, 14.84), (15.78, 19.52),
        (13.24, 23.51), (9.21, 25.97), (4.5, 26.42), (.07, 24.77), (-3.19, 21.35)]
HIGH = [(-11.03, 2.41), (-9.33, -6.04), (-2.49, -8.59), (4.94, -10.81), (11.03, -5), (14.07, 14.96), (13.65, 18.67),
        (11.64, 21.8), (8.46, 23.74), (4.75, 24.1), (1.26, 22.8), (-1.31, 20.11)]
LOW, WIDE, HIGH = map(np.array, (LOW, WIDE, HIGH))
BELLY, UPPER = 102, 144.76              # the heights of the last two
SIDES = [(0, 1, 4), (1, 3, 5), (3, 4, 4), (4, 5, 8), (5, 11, 7), (11, 12, 8)]   # from corner to corner, and its bays
BAYS = 36
CORNERS = (0, 4, 9, 13)                 # the bays that turn a corner
FOOT, HEM, BAND, FIRST, LINE = -3, 6.3, 8.1, 11.4, 146      # the edges of the glass skin, up to the line under the crown
FLOORS = np.linspace(FIRST, LINE, 44)
CENTRE = np.array([3.6, 6.5])           # the middle of the roof
# Height of the middle of the roof from south to north, from the survey.
ROOF = [(-6, 163.4), (-2, 164), (3, 163.2), (7, 161.2), (11, 159), (15, 156.3), (20, 153.6)]


def corners(h):
    """The corners of the plan at a height. The bend at the widest floor is rounded over some floors."""
    def straight(h):
        if h < BELLY:
            return LOW + (WIDE - LOW) * h / BELLY
        return WIDE + (HIGH - WIDE) * (h - BELLY) / (UPPER - BELLY)
    return np.mean([straight(h + d) for d in np.linspace(-6, 6, 7)], axis=0) if abs(h - BELLY) < 6 else straight(h)


CURVES = {}


def curve(h):
    """The plan at a height as a fine line, and how many bays lie before each of its points."""
    h = round(float(h), 3)
    if h in CURVES:
        return CURVES[h]
    p = corners(h)
    n = len(p)
    # Half of each rounded corner, from its middle to the start of the straight face.
    t = np.linspace(.5, 1, 7)[:, None]
    def bend(i, back):
        a, b, c = p[(i - 1) % n], p[i % n], p[(i + 1) % n]
        a, c = (b + (q - b) / np.linalg.norm(q - b) * 2.1 for q in ((c, a) if back else (a, c)))
        return a * (1 - t) ** 2 + 2 * b * t * (1 - t) + c * t ** 2
    lines, bays = [], []
    done = 0
    for a, b, count in SIDES:
        if a == 5:                      # the round north end
            q = p[5:12]
            slope = np.gradient(q, axis=0)
            slope[0] = (p[5] - p[4]) / np.linalg.norm(p[5] - p[4]) * np.linalg.norm(q[1] - q[0])
            slope[-1] = (p[0] - p[11]) / np.linalg.norm(p[0] - p[11]) * np.linalg.norm(q[-1] - q[-2])
            u = np.linspace(0, 1, 9)[:, None]
            line = np.concatenate([q[i] * (1 + 2 * u) * (1 - u) ** 2 + slope[i] * u * (1 - u) ** 2
                                   + q[i + 1] * u * u * (3 - 2 * u) - slope[i + 1] * u * u * (1 - u) for i in range(6)])
        else:
            start = bend(a, False) if a < 5 else p[[a]]
            end = bend(b, True)[::-1] if b != 5 else p[[5]]
            between = bend(2, True)[::-1].tolist() + bend(2, False).tolist() if a == 1 else []
            line = np.concatenate([start, np.reshape(between, (-1, 2)), end])
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        lines.append(line)
        bays.append(done + count * far / far[-1])
        done += count
    CURVES[h] = np.concatenate(bays), np.concatenate(lines)
    return CURVES[h]


def plan(s, h):
    """A point of the skin: s bays from the west corner, at a height."""
    bays, line = curve(h)
    s = s % BAYS
    return np.array([np.interp(s, bays, line[:, k]) for k in (0, 1)])


def outward(s, h):
    d = plan(s + .15, h) - plan(s - .15, h)
    return np.array([d[1], -d[0]]) / np.linalg.norm(d)


def skin(s, h, out=0):
    x, y = plan(s, h) + (outward(s, h) * out if out else 0)
    return np.array([x, h, -y])


def width(h):
    """How wide a louvre is, in bays."""
    line = curve(h)[1]
    return .55 / (np.linalg.norm(np.diff(line, axis=0), axis=1).sum() / BAYS)


def quad(m, name, a, b, c, d):
    m.add(name, [[a, b, c], [a, c, d]])


def strip(m, name, low, high):
    """Faces between two rows of points. Seen from their front, the rows run to the right."""
    for a, b, c, d in zip(low, low[1:], high[1:], high):
        quad(m, name, a, b, c, d)


def bay(k, h, glass=True):
    """The stations of a bay between two louvres. The bay in a corner has more of them."""
    half = width(h) / 2
    return np.linspace(k - .5 + half, k + .5 - half, 5 if k in CORNERS else 3)


def stations(h):
    """All stations round the tower."""
    return np.concatenate([*(bay(k, h) for k in range(BAYS)), [BAYS - .5 + width(h) / 2]])


def rim(s):
    """The height at which the wall turns into the roof."""
    drop = np.interp(s % BAYS, [0, 2, 4, 13, 15, 20, 23, 26, 29, 36], [5, 4, 3, 3, 4.5, 5, 3.6, 3.6, 5, 5])
    h = 155
    for _ in range(12):
        h = np.interp(plan(s, h)[1], *zip(*ROOF)) - drop
    return h, drop


def roof(s, q, up=0):
    """A point on the roof, from the middle at q = 0 to the edge at q = 1."""
    h, drop = rim(s)
    p = CENTRE + (plan(s, h) - CENTRE) * q
    z = np.interp(p[1], *zip(*ROOF)) - drop * (1 - np.sqrt(max(0, 1 - q ** 6)))
    return np.array([p[0], z + up, -p[1]])


def body(m):
    rng = np.random.default_rng(1)
    for j, (low, high) in enumerate(zip(FLOORS, FLOORS[1:])):
        for k in range(BAYS):
            a, b = [skin(s, low) for s in bay(k, low)], [skin(s, high) for s in bay(k, high)]
            half = len(a) // 2
            for cut in (slice(0, half + 1), slice(half, None)):
                strip(m, rng.choice([GLASS, DEEP, PALE], p=[.66, .17, .17]), a[cut], b[cut])
        # The line of the floor.
        round_ = stations(low)
        strip(m, FRAME, [skin(s, low - .09, .05) for s in round_], [skin(s, low + .09, .05) for s in round_])
    for low, high in zip(FLOORS[::2], [*FLOORS[2::2], LINE]):       # the line between the two panes of a bay
        for k in range(BAYS):
            a, b = .05 * width(low) / .55, .05 * width(high) / .55
            quad(m, FRAME, skin(k - a, low, .04), skin(k + a, low, .04), skin(k + b, high, .04), skin(k - b, high, .04))
    louvres(m, rng)


def louvres(m, rng):
    """The upright strips between the bays. Most of them stand open below 122 m and are closed above that."""
    for k in range(BAYS):
        s = k + .5
        edge = lambda q, h, out: skin(s + q * width(h) / 2, h, out)
        for low, high in zip(FLOORS, FLOORS[1:]):
            closed = rng.random() < (.88 if low > 122 else .12 if low > 34 else 0)
            quad(m, PALE if closed else DARK, edge(-1, low, -.22), edge(1, low, -.22), edge(1, high, -.22), edge(-1, high, -.22))
        for low, high in zip(FLOORS[::2], [*FLOORS[2::2], LINE]):
            quad(m, FRAME, edge(-1, low, 0), edge(-1, low, -.22), edge(-1, high, -.22), edge(-1, high, 0))
            quad(m, FRAME, edge(1, low, -.22), edge(1, low, 0), edge(1, high, 0), edge(1, high, -.22))
        for low, high in zip(FLOORS[:8], FLOORS[1:]):       # blades, only where people see them from the street
            for h in np.linspace(low, high, 7)[1:-1]:
                quad(m, PALE, edge(-1, h - .06, -.12), edge(1, h - .06, -.12), edge(1, h + .06, -.12), edge(-1, h + .06, -.12))


def plant(k):
    """The louvres of the plant floors go on above the line, higher where the crown is higher. This is their top."""
    top = rim(k + .5)[0]
    return LINE + (6.2 if top > 158.5 else 3 if top > 154.5 else 0)


def crown(m):
    """Clear glass on white ribs, above a dark line. The wall bends over into the sloping roof."""
    line = stations(LINE)
    strip(m, DARK, [skin(s, LINE - .2, .08) for s in line], [skin(s, LINE + .2, .08) for s in line])
    line = np.unique(np.concatenate([np.arange(BAYS + 1) - .5, *(np.linspace(k - .5, k + .5, 5) if k in CORNERS else [k] for k in range(BAYS))]))
    band = LINE + 3.1
    strip(m, GLASS, [skin(s, LINE) for s in line], [skin(s, band) for s in line])
    tops = [rim(s)[0] for s in line]
    for f, g in ((0, .5), (.5, 1)):
        strip(m, CROWN, [skin(s, band + f * (t - band)) for s, t in zip(line, tops)], [skin(s, band + g * (t - band)) for s, t in zip(line, tops)])
    rings = 1, .985, .94, .86, .7, .4, 0
    for q, r in zip(rings, rings[1:]):
        rows = [roof(s, q) for s in line], [roof(s, r) for s in line]
        if r:
            strip(m, CROWN, *rows)
        else:
            m.add(CROWN, [[a, b, rows[1][0]] for a, b in zip(rows[0], rows[0][1:])])
    strip(m, FRAME, [skin(s, band - .06, .05) for s in line], [skin(s, band + .06, .05) for s in line])
    strip(m, WHITE, [roof(s, .955, .1) for s in line], [roof(s, .935, .1) for s in line])
    for k in range(BAYS):
        s, top = k + .5, rim(k + .5)[0]
        half = .16 / 3
        rows = [[skin(s + q * half, h, .06) for q in (-1, 1)] for h in (band, (band + top) / 2, top)]
        rows += [[roof(s + q * half, r, .08) for q in (-1, 1)] for r in (.985, .94, .86, .74)]
        for a, b in zip(rows, rows[1:]):
            quad(m, WHITE, *a, *b[::-1])
        high = plant(k)
        if high > LINE:
            half = width(LINE) / 2
            rows = [[skin(s + q * half, h, .08) for q in (-1, 1)] for h in (LINE, high)]
            quad(m, DARK, *rows[0], *rows[1][::-1])
    # The dark hatch in the middle of the roof, on a pale frame.
    for name, grow, up in ((WHITE, .4, .3), (DARK, 0, .4)):
        ring = np.array([(1.6 - grow, 3.4 - grow), (7.5 + grow, 3.2 - grow), (8.4 + grow, 11 + grow), (3.8 - grow, 11.6 + grow)])
        z = lambda p, up: np.array([p[0], np.interp(p[1], *zip(*ROOF)) + up, -p[1]])
        a, b = np.linspace(ring[0], ring[3], 5), np.linspace(ring[1], ring[2], 5)
        for i in range(4):
            quad(m, name, z(a[i], up), z(b[i], up), z(b[i + 1], up), z(a[i + 1], up))
        if name == WHITE:
            for p, q in zip(ring, np.roll(ring, -1, axis=0)):
                quad(m, name, z(p, -.6), z(q, -.6), z(q, up), z(p, up))


def foot(m, columns=14, sides=12, full=True):
    """The outer skin ends 6.3 m above the pavement. Below it, stone columns stand in front of the glass of the lobby."""
    line = np.arange(BAYS * 2 + 1) / 2 if full else np.arange(0, BAYS + 1, 1.5)
    row = lambda h, out=0, at=None: [np.array([*skin(s, HEM if at is None else at, out)[[0]], h, skin(s, HEM if at is None else at, out)[2]]) for s in line]
    # The pavement rises by about 6.5 cm in each metre to the east, up to the road.
    step = [p * [1, 0, 1] + [0, .35 + .065 * p[0], 0] for p in row(0, -2.6)]
    if full:
        for low, high in ((HEM, BAND), (BAND, FIRST)):
            strip(m, GLASS, [skin(s, low) for s in line], [skin(s, high) for s in line])
        strip(m, FRAME, [skin(s, BAND - .07, .05) for s in line], [skin(s, BAND + .07, .05) for s in line])
        for k in range(BAYS):
            for q in (0, .5 - width(HEM) / 2, .5 + width(HEM) / 2):
                w = .055 / 2.8
                quad(m, FRAME, skin(k + q - w, HEM, .05), skin(k + q + w, HEM, .05), skin(k + q + w, FIRST, .05), skin(k + q - w, FIRST, .05))
        # The back of the skin that hangs in front of the soffit.
        strip(m, DARK, row(HEM + .5, -.3), row(HEM, -.02))
    strip(m, DARK, row(HEM + (.5 if full else 0), -2.9), row(HEM + (.5 if full else 0), -.3 if full else 0))
    back = [p * [1, 0, 1] + [0, q[1], 0] for p, q in zip(row(0, -2.8), step)]
    strip(m, DEEP, back, row(HEM + .5, -2.8))
    strip(m, STONE, row(FOOT, -2.6), step)
    strip(m, STONE, step, back)
    if full:
        strip(m, FRAME, row(3.8, -2.74), row(3.95, -2.74))
        for s in np.arange(BAYS) + .25:
            w = .05 / 2.8
            a, b = skin(s - w, HEM, -2.74), skin(s + w, HEM, -2.74)
            quad(m, FRAME, a * [1, 0, 1] + [0, .35, 0], b * [1, 0, 1] + [0, .35, 0], b + [0, .5, 0], a + [0, .5, 0])
    for k in range(columns):
        s = 21.6 + k * BAYS / columns
        p, n = plan(s, HEM), outward(s, HEM)
        p, along = p - 1.15 * n, np.array([-n[1], n[0]])
        turn = np.linspace(0, 2 * np.pi, sides + 1)
        ring = lambda h, grow=0: [np.array([x, h, -y]) for x, y in (p + n * (1 + grow) * np.cos(t) + along * (.78 + grow) * np.sin(t) for t in turn)]
        strip(m, STONE, ring(FOOT), ring(HEM + .5))
        if full:
            shoe = .35 + .065 * p[0]
            strip(m, DARK, ring(FOOT, .04), ring(shoe, .04))
            strip(m, DARK, ring(shoe, .04), ring(shoe))


def slab(m, name, ring, low, high):
    """A flat plate with an underside."""
    m.prism(name, ring, low, high)
    c = [np.array([x, low, -y]) for x, y in ring]
    m.add(name, [[c[0], b, a] for a, b in zip(c[1:], c[2:])])


def canopy(m, posts=True):
    """The dark canopy over the entrance, on the side of Blackfriars Road. The survey has its top 4.9 m up."""
    slab(m, DARK, [(11.2, -12), (17.2, -12), (18.2, -9), (18.8, 11), (17.8, 14.2), (12.6, 14.2)], 4.55, 4.9)
    for y in (-8, 1.5, 11) if posts else ():
        x = 17 + y * .03
        m.prism(DARK, [(x - .2, y - .2), (x + .2, y - .2), (x + .2, y + .2), (x - .2, y + .2)], FOOT, 4.6)


def entrance(m):
    """The doors under the canopy, in a dark porch between two columns. Their size is a guess."""
    p, n = plan(17.75, HEM), outward(17.75, HEM)
    along = np.array([-n[1], n[0]])
    at = lambda a, d, h: np.array([*(p + a * along - d * n), h])[[0, 2, 1]] * [1, 1, -1]
    box = lambda name, a, b, d0, d1, h0, h1: m.hexa(name, [at(x, y, h) for h in (h0, h1) for x, y in ((a, d0), (b, d0), (b, d1), (a, d1))])
    box(DARK, -1.9, 1.9, 1.7, 3, 3.65, 4)
    for a in (-1.9, 1.7):
        box(DARK, a, a + .2, 1.7, 3, FOOT, 3.65)
    for a in (-1.7, .03):
        quad(m, PALE, at(a, 1.9, .9), at(a + 1.67, 1.9, .9), at(a + 1.67, 1.9, 3.65), at(a, 1.9, 3.65))
        box(DARK, a + (1.3 if a < 0 else .29), a + (1.38 if a < 0 else .37), 1.8, 1.9, 1.6, 2.6)
    box(DARK, -.05, .05, 1.85, 2, .9, 3.65)


def full():
    m = Model(MATERIALS)
    body(m)
    crown(m)
    foot(m)
    canopy(m)
    entrance(m)
    return m


def simple():
    """The same shape for afar and for cars and people, with the louvres as dark lines."""
    m = Model(MATERIALS)
    levels = [HEM, 50, 94, 99, 102, 105, 110, 122, LINE]
    line = np.unique(np.concatenate([np.arange(0, BAYS + 1, 1.5), [21, *CORNERS], *([c - .5, c + .5] for c in CORNERS)]) % BAYS)
    line = np.append(line, BAYS)
    for low, high in zip(levels, levels[1:]):
        strip(m, DEEP, [skin(s, low) for s in line], [skin(s, high) for s in line])
    for k in range(BAYS):
        high = plant(k)
        for low, high in [*zip(levels[:-2], levels[1:-1])] + ([(LINE, high)] if high > LINE else []):
            a, b = .4 * width(low), .4 * width(high)
            quad(m, DARK, skin(k + .5 - a, low, .15), skin(k + .5 + a, low, .15), skin(k + .5 + b, high, .15), skin(k + .5 - b, high, .15))
    tops = [rim(s)[0] for s in line]
    strip(m, CROWN, [skin(s, LINE) for s in line], [skin(s, t) for s, t in zip(line, tops)])
    rings = 1, .93, .7, 0
    for q, r in zip(rings, rings[1:]):
        rows = [roof(s, q) for s in line], [roof(s, r) for s in line]
        if r:
            strip(m, CROWN, *rows)
        else:
            m.add(CROWN, [[a, b, rows[1][0]] for a, b in zip(rows[0], rows[0][1:])])
    m.add(DARK, [[(x, np.interp(y, *zip(*ROOF)) + .5, -y) for x, y in ring] for ring in
                 (((1.6, 3.4), (7.5, 3.2), (8.4, 11)), ((1.6, 3.4), (8.4, 11), (3.8, 11.6)))])
    foot(m, sides=4, full=False)
    canopy(m, False)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
