"""Arena Tower, first called Baltimore Tower: a round glass tower inside 45 oval rings of balconies. Each ring is turned
a little further than the one below it, so that waves run up the whole height.

OSM draws only the round wall. The survey sees the edges of the balconies that stick out under the roof. An oval of
44.6 by 34 m that turns by 55 degrees from the foot to the roof fits them best."""

from pathlib import Path

import numpy as np

from kit import Model

GLASS, PALE, DEEP = "glass", "glass:pale", "glass:deep"
EDGE, SOFFIT, STONE, ROOF, WHITE = "edge", "soffit", "stone", "roof", "white"
MATERIALS = {GLASS: (0x9FB4BF, .4, .1), PALE: (0xB6C6CE, .35, .12), DEEP: (0x35454F, .4, .1), EDGE: (0x66717B, .4, .4),
             SOFFIT: (0x35302D, .1, .7), STONE: (0x86817B, 0, .8), ROOF: (0xA9A9A6, 0, .9), WHITE: (0xD8D8D3, 0, .6)}

CENTRE = np.array([-.4, .1])            # of the round wall in OSM
WALL = 15.9                             # its radius
LONG, SHORT = 22.3, 17.                 # half the length and the width of the oval
TURN = np.radians(-8), np.radians(47)   # the long side from due east at the first ring and at the roof
FIRST, TOP, RINGS = 7.2, 147.3, 45      # the floor of the first ring, the roof, and the number of rings
FLOORS = np.linspace(FIRST, TOP, RINGS)
SLAB, RAIL = .45, 1.15                  # what hangs under a floor and the glass above it
FOOT = -3.2


def oval(h, angles, out=0):
    """How far the edge of a ring is from the middle, in each direction."""
    t = angles - np.interp(h, (FIRST, TOP), TURN)
    return LONG * SHORT / np.hypot(SHORT * np.cos(t), LONG * np.sin(t)) + out


def ring(radius, h, angles):
    r = np.broadcast_to(radius, angles.shape)
    return np.stack([CENTRE[0] + r * np.cos(angles), np.full(len(angles), h, float), -CENTRE[1] - r * np.sin(angles)], 1)


def strip(m, name, low, high, keep=None):
    """Faces between two rows of points, anticlockwise from above. They look out, or up if high lies further in."""
    t = np.stack([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)], 1)
    t = t if keep is None else t[keep]
    if len(t):
        m.add(name, t)


def cap(m, name, points):
    c = points[:-1].mean(0)
    m.add(name, [[a, b, c] for a, b in zip(points, points[1:])])


def block(m, name, angle, half, r0, r1, h0, h1, skip=()):
    """A box that points away from the middle."""
    out, side = np.array([np.cos(angle), np.sin(angle)]), np.array([-np.sin(angle), np.cos(angle)])
    ends = [CENTRE + out * r + side * w for r, w in ((r1, -half), (r1, half), (r0, half), (r0, -half))]
    m.hexa(name, [(x, h, -y) for h in (h0, h1) for x, y in ends], skip)


def balconies(m, angles, rng):
    n = len(angles) - 1
    for k, h in enumerate(FLOORS):
        r = oval(h, angles)
        rail = 1.5 if k == RINGS - 1 else RAIL
        tone = np.repeat(rng.random(n // 2 + 1), 2)[:n] * .6 + rng.random(n) * .4
        low, high = ring(r, h + .05, angles), ring(r, h + rail, angles)
        strip(m, EDGE, ring(r, h - SLAB, angles), low)
        for name, keep in ((GLASS, tone < .62), (PALE, tone >= .62)):
            strip(m, name, low, high, keep)
        inner = ring(r - .1, h + rail, angles)
        strip(m, EDGE, high, inner)
        strip(m, GLASS, inner, ring(r - .1, h, angles))          # the back of the rail
        strip(m, SOFFIT, ring(WALL - .1, h - SLAB, angles), ring(r, h - SLAB, angles))
        if k < RINGS - 1:
            strip(m, EDGE, ring(r - .1, h, angles), ring(WALL - .1, h, angles))
        for a in angles[:-1:3] if k < 12 else ():                # beams, where the balcony is deep
            reach = oval(h, np.array([a]))[0]
            if reach > WALL + 2:
                block(m, STONE, a, .14, WALL - .1, reach - .15, h - SLAB - .4, h - SLAB, (1, 4))


def wall(m, angles, rng):
    """Behind the balconies: windows, some pale curtains, and pale panels at every second dividing wall."""
    n = len(angles) - 1
    for low, high in zip(FLOORS, FLOORS[1:]):
        a, b = ring(WALL, low, angles), ring(WALL, high - SLAB, angles)
        tone = rng.random(n)
        solid = np.arange(n) % 6 == 0
        strip(m, STONE, a, b, solid)
        for name, keep in ((DEEP, tone < .68), (GLASS, (tone >= .68) & (tone < .92)), (PALE, tone >= .92)):
            strip(m, name, a, b, keep & ~solid)


def roof(m, angles):
    """A deck with a low round plant room. The survey has it 2 m above the deck. The top floor has white slats."""
    r = oval(TOP, angles)
    strip(m, ROOF, ring(r - .1, TOP, angles), ring(10, TOP, angles))
    strip(m, EDGE, ring(10, TOP, angles), ring(10, TOP + 1.9, angles))
    cap(m, ROOF, ring(10, TOP + 1.9, angles))
    if len(angles) > 40:
        fine = np.linspace(0, 2 * np.pi, 2 * len(angles) - 1)
        strip(m, WHITE, ring(WALL + .4, TOP - SLAB - .06, fine), ring(oval(TOP, fine, -.35), TOP - SLAB - .06, fine), np.arange(len(fine) - 1) % 2 == 0)
        for a, r0, half, up in ((.5, 3, 1.6, 1.1), (2.6, 4, 1.2, .8), (4.4, 2.5, 2, .9)):     # plant, a guess
            block(m, EDGE, a, half, r0, r0 + 2.6, TOP + 1.8, TOP + 1.9 + up, (0,))


def foot(m, angles):
    """Two storeys of dark glass between broad columns. The photos show about 16 of them and doors in the south."""
    under = FIRST - SLAB
    strip(m, DEEP, ring(15, FOOT, angles), ring(15, under, angles))
    fine = np.linspace(0, 2 * np.pi, 81)
    for h in (.25, 3.3):
        strip(m, SOFFIT, ring(15.05, h - .15, angles), ring(15.05, h + .15, angles))
    for k, a in enumerate(fine[:-1]):
        if k % 5 == 0:
            block(m, STONE, a, .6, 14.6, 15.75, FOOT, under, (0, 1, 4))
        else:
            block(m, SOFFIT, a, .05, 14.9, 15.12, FOOT, under, (0, 1, 4))
    for k in (57, 58, 62, 63, 17, 18, 27, 28, 37, 38):           # doors with white frames
        a = (fine[k] + fine[k + 1]) / 2
        for d in (-.034, .034):
            block(m, WHITE, a + d, .06, 14.9, 15.2, FOOT, 2.6, (0, 1, 4))
        block(m, WHITE, a, .57, 14.9, 15.2, 2.5, 2.64, (4,))


def full():
    m = Model(MATERIALS)
    angles = np.linspace(0, 2 * np.pi, 49)
    rng = np.random.default_rng(3)
    balconies(m, angles, rng)
    wall(m, angles, rng)
    roof(m, angles)
    foot(m, angles)
    return m


def simple():
    """Every ring as one pale band on a dark, twisted body."""
    # The body is lighter than the soffits, because it stands for floors, windows and soffits together.
    m = Model(MATERIALS | {SOFFIT: (0x4C555D, .1, .7)})
    angles = np.linspace(0, 2 * np.pi, 19)
    low = FIRST - SLAB
    for h in FLOORS:
        r = oval(h, angles)
        strip(m, PALE if h == TOP else GLASS, ring(r, h - .3, angles), ring(r, h + RAIL, angles))
    levels = np.linspace(low, TOP + .2, 7)
    for a, b in zip(levels, levels[1:]):
        strip(m, SOFFIT, ring(oval(a, angles, -.4), a, angles), ring(oval(b, angles, -.4), b, angles))
    cap(m, ROOF, ring(oval(TOP, angles, -.4), TOP + .2, angles))
    few = np.linspace(0, 2 * np.pi, 11)
    strip(m, EDGE, ring(10, TOP, few), ring(10, TOP + 1.9, few))
    cap(m, ROOF, ring(10, TOP + 1.9, few))
    strip(m, SOFFIT, ring(15, low, angles), ring(oval(low, angles), low, angles))
    strip(m, DEEP, ring(15.2, FOOT, angles), ring(15.2, low, angles))
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
