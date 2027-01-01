"""The western offices of Fitzroy Place on Mortimer Street: white ribbed panels between slim piers, and a top storey under a row of vaults.

OSM gives the plan and the survey the heights. A photo from Mortimer Street and one from the garden, both measured with the plan, give the
fronts to the south and to the north. The east side follows them and is guessed. block.py tells how u, v and z lie."""

from pathlib import Path

import numpy as np
import shapely as s

from block import BRICK, DARK, FOOT, GLASS, RIB, SLATE, WHITE, Block

A, B, SOUTH, NORTH = -47.1, -7.2, .4, 37.35
PITCH = (B - A) / 9
ROWS = (33.0, 35.0), (37.2, 38.9), (40.9, 42.5), (44.6, 46.2), (48.3, 49.9)
LEDGE, SPRING, ROOF = 51.9, 56.7, 58.2
STREET = 27.7


def bay(m, w, c, rows, open_=False):
    """One bay above the ground storey: windows, and ribbed panels that hang a little over their heads."""
    half = PITCH / 2 - .32
    if open_:                                # an open balcony in each storey
        for z0, z1 in rows[1:]:
            hole = s.box(c - half, z0 - .3, c + half, z1 + .55)
            w.relief(RIB, hole, .02, .02, "none")
            if m.near:
                w.relief(GLASS, s.box(c - half + .5, z0 - .2, c + half - .5, z1 + .2), .04, .04, "none")
                w.box(WHITE, c - half, c + half, z0 - .5, z0 + .5, 0, .14, (4,))
        rows = rows[:1]
    for z0, z1 in rows:
        m.pane(w, c - half, c + half, z0, z1, 3)
    if m.near and not open_:
        edges = [z for r in rows for z in r] + [LEDGE - .2]
        for z0, z1 in zip(edges[1::2], edges[2::2]):
            m.ribs(w, c - half, c + half, z0 - .45, z1, .05)


def vaults(m, w, bays, d):
    """The vaults of the top storey, seen from their ends. d is how far they stand back."""
    r = PITCH / 2 - .22
    for k in bays:
        c = (k + .5) * PITCH
        arch = w.opening(c, r, LEDGE, SPRING + r, True, 10 if m.near else 4)
        inner = w.opening(c, r - .28, LEDGE, SPRING + r - .28, True, 10 if m.near else 4)
        if not m.near:
            w.relief(WHITE, arch, d - 2.2, d)
            w.relief(GLASS, inner.intersection(s.box(-99, 0, 199, 54.8)), d + .04, d + .04, "none")
            continue
        w.relief(WHITE, arch.difference(inner), d - 2.4, d)
        w.relief(GLASS, inner, d - 1.1, d - 1.1, "none")
        for x in np.arange(c - r + .55, c + r - .4, .42):
            top = SPRING + ((r - .3) ** 2 - (x - c) ** 2) ** .5
            w.relief(WHITE, s.box(x - .08, 53.6, x + .08, top), d - .9, d - .9, "none")
        w.box(WHITE, c + r, c + r + .44, LEDGE, SPRING + .5, d - 2.4, d + .1, (0, 4))


def front(m, w, first, last, north=False):
    n = 9
    half = PITCH / 2 - .32
    for k in range(n + 1):                   # the piers
        x = min(max(k * PITCH, .22), w.length - .22)
        if m.near:
            w.box(WHITE, x - .22, x + .22, FOOT, LEDGE + .1, 0, .3, (0, 4))
            if north and 0 < k < n:
                w.relief(BRICK, s.box(x - .3, 33, x - .22, 51.2), .1, .1, "none")
                w.relief(BRICK, s.box(x + .12, 33, x + .2, 51.2), .31, .31, "none")
    for k in range(first, last):
        c = (k + .5) * PITCH
        bay(m, w, c, ROWS, not north and k in (6, 7))
    return half


HERE, POINT = Path(__file__).parent, (529284, 181622)
for near, end in ((True, ""), (False, "-far")):
    m = Block(near, 27.71)
    body, high = s.box(A, SOUTH, B, NORTH), s.box(A + 2.4, 4.2, B - 2.4, NORTH - 1.8)
    portal = s.box(8 * PITCH + .4, FOOT - 1, 9 * PITCH - .4, 35.0)
    w = m.front((A, SOUTH), (B, SOUTH), (-20, 9))
    w.relief(WHITE, s.box(0, FOOT, w.length, LEDGE).difference(portal), 0, 0, "none")
    w.reveal(WHITE, portal, -2.0)
    w.relief(DARK, portal, -2.0, -2.0, "none")
    m.flat(WHITE, s.box(A + portal.bounds[0], SOUTH, A + portal.bounds[2], SOUTH + 2), STREET + .12)
    m.sweep(WHITE, [(B, SOUTH), (B, NORTH), (A, NORTH), (A, SOUTH)], [(0, FOOT), (0, LEDGE)])
    m.flat(SLATE, body, LEDGE)
    m.block(WHITE, high, LEDGE - .05, ROOF, SLATE)
    m.block(SLATE, s.box(-41, 9, -14, 27), ROOF - .1, 59.6)
    half = front(m, w, 0, 9)
    for k in range(8):                       # shops under a dark canopy
        c = (k + .5) * PITCH
        m.pane(w, c - half, c + half, STREET + .1, 31.9, 2)
    if near:
        w.box(DARK, 0, 8 * PITCH, 32.15, 32.4, .3, 1.5)
        for x in (.9, 2.5):
            w.relief(GLASS, s.box(portal.bounds[0] + x - .6, STREET + .3, portal.bounds[0] + x + .6, 31.5), -1.97, -1.97, "none")
    vaults(m, w, range(7), -2.0)
    w = m.front((B, NORTH), (A, NORTH), (-20, 9))
    half = front(m, w, 0, 6, True)
    for k in range(6):
        c = (k + .5) * PITCH
        m.pane(w, c - half, c + half, STREET + .1, 31.8, 2)
    vaults(m, w, range(6), -.1)
    w = m.front((B, SOUTH), (B, NORTH), (-20, 9))
    n = 8
    for k in range(n):
        c = (k + .5) * w.length / n
        bay(m, w, c, ROWS)
        m.pane(w, c - half, c + half, STREET + .1, 31.8, 2)
        if near:
            w.box(WHITE, c + w.length / n / 2 - .2, c + w.length / n / 2 + .2, FOOT, LEDGE, 0, .3, (0, 4)) if k < n - 1 else None
    # Above the brick house next door the west side shows its two upper storeys.
    w = m.front((A, NORTH), (A, SOUTH), (-20, 9))
    for k in range(8):
        bay(m, w, (k + .5) * w.length / 8, ((47.8, 50.4),))
    vaults(m, w, range(7), -.3)
    m.finish(HERE / f"fitzroy-place-west-offices{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
