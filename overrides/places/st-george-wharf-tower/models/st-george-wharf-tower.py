"""St George Wharf Tower at Vauxhall, a round tower with a plan like a Catherine wheel.

Five curved fronts start close to the middle and run outwards to a fin. Behind each fin lies a narrow slot with gardens,
and there the next front starts. The survey gives the angles of the fins, the shape of the fronts and the heights of the
three roofs. The middle comes from OSM. The survey has the tower about 1 m further south. The photos give the rest."""

from pathlib import Path

import numpy as np

from kit import Model

GLASS, DEEP, PALE, RAIL = "glass", "glass:deep", "glass:pale", "glass:rail"
PANEL, FRAME, DARK, PLANTS = "panel", "frame", "dark", "plants"
FAR = "glass:far"
MATERIALS = {GLASS: (0x82AFB4, .4, .1), DEEP: (0x5B8795, .4, .1), PALE: (0xABCDCC, .35, .12), RAIL: (0xBCD8D8, .1, .1),
             PANEL: (0xBFC5C5, .2, .5), FRAME: (0x8A9496, .3, .5), DARK: (0x25292C, .2, .5), PLANTS: (0x44563C, 0, 1)}

MIDDLE = np.array([-.33, 0, -.12])
FOOT = -3
FIRST = 9.4                                 # the top of the lobby
STEPS = [(146, 16), (158, 12.6), (165, 10.8)]   # height and radius of the three roofs. The first is not round.
FLOORS = np.linspace(FIRST, STEPS[0][0], 45)
FINS = [24 + 72 * k for k in range(5)]      # angles anticlockwise from the east
TIP = 17.7                                  # how far the fins reach out
# A front from its slot to its fin, in metres. Counted in photos 01, 05 and 10.
CELLS = [("slot", 1.15), ("panel", 1)] + [("pane", 1.2)] * 6 + [("panel", 1.15)] + [("pane", 1.2)] * 5 + [("small", 3.5)]
EDGES = np.cumsum([0] + [w for _, w in CELLS]) / sum(w for _, w in CELLS)


def at(t, r, h):
    t = np.radians(t)
    return MIDDLE + [r * np.cos(t), h, -r * np.sin(t)]


def front(k, f, h, out=0):
    """A point on front k, f of the way from its slot to its fin."""
    return at(FINS[k] + 72 * f, 14.9 + 3.6 * f - 1.5 * f * f + out, h)


def quad(m, name, a, b, c, d, both=False):
    m.add(name, [[a, b, c], [a, c, d]])
    if both:
        m.add(name, [[a, c, b], [a, d, c]])


def ring(m, name, low, high, n=40, both=False):
    """A band from one (radius, height) to the next. Upwards it faces out, inwards it faces up."""
    t = np.linspace(0, 360, n + 1)
    for a, b in zip(t, t[1:]):
        p, q, r, s = at(a, *low), at(b, *low), at(b, *high), at(a, *high)
        for f, radius in (([p, q, r], low[0]), ([p, r, s], high[0])):
            if radius > 0:
                m.add(name, [f, f[::-1]] if both else [f])


def block(m, name, t, r0, r1, wide, h0, h1, skip=()):
    """An upright box at an angle, from one radius to another."""
    t = np.radians(t)
    out, side = np.array([np.cos(t), 0, -np.sin(t)]), np.array([-np.sin(t), 0, -np.cos(t)]) * wide / 2
    c = [MIDDLE + r * out + q * side for r, q in ((r1, -1), (r1, 1), (r0, 1), (r0, -1))]
    m.hexa(name, [p + [0, h, 0] for h in (h0, h1) for p in c], skip)


def wall(m, name, k, f0, f1, h0, h1, out=0):
    quad(m, name, front(k, f0, h0, out), front(k, f1, h0, out), front(k, f1, h1, out), front(k, f0, h1, out))


def fronts(m):
    rng = np.random.default_rng(2)
    slot = EDGES[1]
    top = FLOORS[-1]
    for k in range(5):
        for (kind, _), f0, f1 in zip(CELLS, EDGES, EDGES[1:]):
            if kind == "panel":
                wall(m, PANEL, k, f0, f1, FIRST, top)
            for low, high in zip(FLOORS, FLOORS[1:]):
                if kind == "pane":
                    wall(m, rng.choice([GLASS, DEEP, PALE], p=[.5, .33, .17]), k, f0, f1, low, high)
                elif kind == "small":       # small windows over dark glass
                    middle = (f0 + f1) / 2
                    for a, b in ((f0, middle), (middle, f1)):
                        wall(m, DEEP, k, a, b, low, low + 1.35)
                        wall(m, rng.choice([GLASS, PALE]), k, a, b, low + 1.35, high)
                        wall(m, PANEL, k, a, b, low + 1.3, low + 1.46, .06)
        # Upright bars between the panes, and shorter ones between the small windows.
        for f in EDGES[2:-1]:
            half = .06 / 20
            wall(m, PANEL, k, f - half, f + half, FIRST - .9, top, .12)
            quad(m, FRAME, front(k, f - half, FIRST - .9), front(k, f - half, FIRST - .9, .12), front(k, f - half, top, .12), front(k, f - half, top))
            quad(m, FRAME, front(k, f + half, FIRST - .9, .12), front(k, f + half, FIRST - .9), front(k, f + half, top), front(k, f + half, top, .12))
        for low, high in zip(FLOORS, FLOORS[1:]):
            for share in (.25, .5, .75):
                f = EDGES[-2] + share * (EDGES[-1] - EDGES[-2])
                wall(m, PANEL, k, f - .05 / 20, f + .05 / 20, low + 1.4, high, .05)
        # The pale band at every floor.
        band = np.sort([*EDGES[[1, 3, 5, 7, 9, 11, 13, 14, 15]], EDGES[-2:].mean()])
        for h in FLOORS:
            for a, b in zip(band, band[1:]):
                wall(m, FRAME, k, a, b, h - .2, h + .2, .09)
        garden(m, k, slot)
        fin(m, k)


def garden(m, k, slot):
    """The slot behind a fin: a floor with plants in each storey, dark glass behind them and a side wall."""
    a, b = FINS[k] + .6, FINS[k] + 72 * slot
    back, face = 12.9, front(k, slot, 0)
    edge = 14.9 + 3.6 * slot
    top = FLOORS[-1]
    quad(m, DEEP, at(a, back, FIRST), at(b, back, FIRST), at(b, back, top), at(a, back, top))
    quad(m, FRAME, at(b, back, FIRST), face * [1, 0, 1] + [0, FIRST, 0], face * [1, 0, 1] + [0, top, 0], at(b, back, top))
    for h in FLOORS[:-1]:
        quad(m, FRAME, at(a, edge - .1, h - .2), at(b, edge - .1, h - .2), at(b, edge - .1, h + .2), at(a, edge - .1, h + .2))
        quad(m, FRAME, at(a, edge - .1, h + .2), at(b, edge - .1, h + .2), at(b, back, h + .2), at(a, back, h + .2))
        quad(m, DARK, at(a, back, h - .2), at(b, back, h - .2), at(b, edge - .1, h - .2), at(a, edge - .1, h - .2))
        tall = h + .7 + .5 * ((h * 7) % 1)
        quad(m, PLANTS, at(a, edge - .5, h + .2), at(b, edge - .5, h + .2), at(b, edge - .8, tall), at(a, edge - .8, tall))
        quad(m, PLANTS, at(a, edge - .8, tall), at(b, edge - .8, tall), at(b, back, tall - .2), at(a, back, tall - .2))


def fin(m, k):
    """A blade of glass in a white edge, from the ground to above the terrace. Its top slopes down to the outside."""
    t, half = np.radians(FINS[k]), .16
    out, side = np.array([np.cos(t), 0, -np.sin(t)]), np.array([-np.sin(t), 0, -np.cos(t)])
    p = lambda r, q, h: MIDDLE + r * out + q * side + [0, h, 0]
    high = lambda r: 149.4 - .75 * (r - 14.5)
    for a, b, name in ((12.9, TIP - .35, None), (TIP - .35, TIP, PANEL)):
        for q in (-half, half):
            low = [p(a, q, FOOT), p(b, q, FOOT)]
            rise = [p(a, q, high(a)), p(b, q, high(b))]
            face = [*low, *rise[::-1]]
            if name or q < 0:
                quad(m, name or FRAME, *(face if q < 0 else [face[i] for i in (1, 0, 3, 2)]))
        quad(m, PANEL, p(a, -half, high(a)), p(b, -half, high(b)), p(b, half, high(b)), p(a, half, high(a)))
    quad(m, PANEL, p(TIP, -half, FOOT), p(TIP, half, FOOT), p(TIP, half, high(TIP)), p(TIP, -half, high(TIP)))
    # The side that looks into the slot is glass, one sheet to a floor.
    a, b = 12.9, TIP - .35
    levels = [FOOT, .4, *FLOORS]
    for j, (low, up) in enumerate(zip(levels, levels[1:])):
        quad(m, DARK if j == 0 else DEEP if j % 3 else GLASS, p(b, half, low), p(a, half, low), p(a, half, up), p(b, half, up))
        quad(m, FRAME, p(b, half + .05, up - .2), p(14.8, half + .05, up - .2), p(14.8, half + .05, up + .2), p(b, half + .05, up + .2))
    quad(m, RAIL, p(b, half, levels[-1]), p(a, half, levels[-1]), p(a, half, high(a)), p(b, half, high(b)))


def terraces(m):
    """The three roofs, each with a glass rail between white posts, and the two drums."""
    top = STEPS[0][0]
    line = np.linspace(0, 1, 9)
    for k in range(5):
        for a, b in zip(line, line[1:]):
            quad(m, FRAME, front(k, a, top + .1), front(k, b, top + .1), at(FINS[k] + 72 * b, 12, top + .1), at(FINS[k] + 72 * a, 12, top + .1))
            quad(m, RAIL, front(k, a, top), front(k, b, top), front(k, b, top + 1.9), front(k, a, top + 1.9), True)
        for f in np.linspace(.04, .96, 15):
            r = 14.9 + 3.6 * f - 1.5 * f * f
            block(m, PANEL, FINS[k] + 72 * f, r - .1, r + .25, .14, top - .1, top + 3, (0,))
    rng = np.random.default_rng(4)
    for (low, _), (high, r), rows, n in ((STEPS[0], STEPS[1], 4, 48), (STEPS[1], STEPS[2], 2, 42)):
        levels = np.linspace(low, high, rows + 1)
        t = np.linspace(0, 360, n + 1)
        for h0, h1 in zip(levels, levels[1:]):
            for a, b in zip(t, t[1:]):
                quad(m, rng.choice([GLASS, DEEP, PALE], p=[.5, .33, .17]), at(a, r, h0), at(b, r, h0), at(b, r, h1), at(a, r, h1))
            ring(m, FRAME, (r + .08, h1 - .3), (r + .08, h1 + .2))
        for a in t[:-1]:
            block(m, PANEL, a, r, r + .12, .12, low, high, (0, 1, 3))
            block(m, PANEL, a, r - .1, r + .2, .13, high - .1, high + (2.8 if rows == 4 else 2), (0,))
        ring(m, RAIL, (r - .02, high), (r - .02, high + 1.6), n, True)
        ring(m, FRAME, (r, high + .1), (STEPS[2][1] - .1 if rows == 4 else 0, high + .1))


def crown(m):
    """The wind turbine in its cage of rings, on a round grey base."""
    base, top = 170, 180.4
    ring(m, FRAME, (5.3, 165), (5, base), 30)
    ring(m, FRAME, (5, base), (0, base), 30)
    for t in FINS:
        block(m, PANEL, t + 4, 5.5, 6.1, .45, 165, 181.2, (0,))
    for h in np.linspace(base + 1.4, top, 6):
        w = .2 if h == top else .11
        ring(m, FRAME, (5.9, h - w), (5.9, h + w), 30)
        ring(m, FRAME, (5.9, h + w), (5.6, h + w), 30)
        ring(m, FRAME, (5.6, h + w), (5.6, h - w), 30)
        ring(m, FRAME, (5.6, h - w), (5.9, h - w), 30)
    for low, high in ((base, base + .9), (176.7, 177.6)):
        ring(m, DARK, (2.6, low), (2.6, high), 14)
        ring(m, DARK, (2.6, high), (0, high), 14)
        ring(m, DARK, (0, low), (2.6, low), 14)
    for t in range(45, 405, 90):
        block(m, DARK, t, 2, 2.6, .9, base + .8, 176.8, (0, 1))
    ring(m, FRAME, (.2, base), (.2, 176.8), 6)
    for t in range(0, 360, 72):
        block(m, PANEL, t, 1.3, 1.5, .5, base + 1.3, 176.3)
        for h in (base + 2.4, 175.4):
            block(m, PANEL, t, .1, 1.35, .15, h, h + .15)


def lobby(m):
    """Two storeys of clear glass, set back under the fronts, with a dark band between them."""
    line = np.linspace(EDGES[1], 1, 9)
    for k in range(5):
        for a, b in zip(line, line[1:]):
            for low, high, name, out in ((FOOT, .4, DARK, -.95), (.4, 3.6, GLASS, -1.05), (3.6, 4.2, DARK, -.95), (4.2, 8.2, PALE, -1.05), (8.2, FIRST, RAIL, -1.05)):
                wall(m, name, k, a, b, low, high, out)
            wall(m, DARK, k, a, b, FIRST - .9, FIRST - .1, -.01)
            quad(m, FRAME, front(k, a, FIRST - .9, -1.05), front(k, b, FIRST - .9, -1.05), front(k, b, FIRST - .9), front(k, a, FIRST - .9))
        for f in line:
            block(m, PANEL, FINS[k] + 72 * f, *(14.9 + 3.6 * f - 1.5 * f * f + d for d in (-1.05, -.8)), .14, .3, FIRST - .9, (0, 1))
        # The slot is closed with glass here.
        a, b, r = FINS[k] + .6, FINS[k] + 72 * EDGES[1], 13.95
        quad(m, DARK, at(a, r, FOOT), at(b, r, FOOT), at(b, r, .4), at(a, r, .4))
        quad(m, GLASS, at(a, r, .4), at(b, r, .4), at(b, r, FIRST), at(a, r, FIRST))
    # The dark porch that photo 10 shows beside the river path.
    t = 154
    for q in (-6, 6):
        block(m, DARK, t + q, 14.2, 17.6, .3, FOOT, 3.3)
    block(m, DARK, t, 14.2, 17.7, 3.75, 3.2, 3.6)
    for q in (-2.9, 2.9):
        block(m, PALE, t + q, 15, 15.7, 1.4, FOOT, 3.2, (0, 1))
        block(m, DARK, t + q * .3, 15.7, 15.8, .08, 1, 2)


def full():
    m = Model(MATERIALS)
    fronts(m)
    terraces(m)
    crown(m)
    lobby(m)
    return m


def simple():
    """The same shape for afar and for cars and people, with the pale strips. The colour of its glass is the
    mean of the panes, the bars and the floor bands."""
    m = Model({**MATERIALS, FAR: (0x8AABB0, .35, .2)})
    del m.materials[PLANTS], m.tris[PLANTS]
    top = STEPS[0][0]
    marks = np.array([0, .055, .1, .24, .385, .44, .62, .81, 1])
    names = [DEEP, PANEL, FAR, FAR, PANEL, FAR, FAR, GLASS]
    for k in range(5):
        for a, b, name in zip(marks, marks[1:], names):
            out = -1.6 if a == 0 else 0
            wall(m, name, k, a, b, FIRST, top, out)
            wall(m, GLASS, k, a, b, FOOT, FIRST, -1)
            wall(m, RAIL, k, a, b, top, top + 2.2)
            quad(m, DARK, front(k, a, FIRST, -1), front(k, b, FIRST, -1), front(k, b, FIRST), front(k, a, FIRST))
            quad(m, FRAME, front(k, a, top + 2.2), front(k, b, top + 2.2), at(FINS[k] + 72 * b, 12, top + .1), at(FINS[k] + 72 * a, 12, top + .1))
        t = np.radians(FINS[k])
        out, side = np.array([np.cos(t), 0, -np.sin(t)]), np.array([-np.sin(t), 0, -np.cos(t)]) * .25
        for name, a, b, h0, h1, skip in ((DEEP, TIP - .5, 13, 147.3, 149.4, (2,)), (PANEL, TIP, TIP - .5, 147, 147.3, (4,))):
            c = [MIDDLE + r * out + q * side for r, q in ((a, -1), (a, 1), (b, 1), (b, -1))]
            m.hexa(name, [*(p + [0, FOOT, 0] for p in c), *(p + [0, h, 0] for p, h in zip(c, (h0, h0, h1, h1)))], skip)
    for (low, _), (high, r) in zip(STEPS, STEPS[1:]):
        for h0, h1, name in ((low, low + 5.2 if r > 11 else high - .5, FAR), (low + 5.2, low + 6, FRAME), (low + 6, high - .5, FAR), (high - .5, high, FRAME), (high, high + 1.8, RAIL)):
            if h1 > h0 and (r > 11 or name != FRAME or h1 == high):
                ring(m, name, (r, h0), (r, h1), 20)
        ring(m, FRAME, (r, high + 1.8), (10.7 if r > 11 else 0, high + .1), 20)
    ring(m, FRAME, (5.3, 165), (5, 170), 12)
    ring(m, FRAME, (5, 170), (0, 170), 12)
    for t in FINS:
        block(m, PANEL, t + 4, 5.4, 6.1, .6, 165, 181.2, (0,))
    for h in (173, 176.7, 180.2):
        ring(m, FRAME, (5.9, h - .2), (5.9, h + .2), 12, True)
    ring(m, DARK, (2.6, 170), (2.6, 177.6), 8)
    ring(m, DARK, (2.6, 177.6), (0, 177.6), 8)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
