"""Vauxhall Bridge. Station t runs from Millbank towards Vauxhall.
Positive offsets point downstream. Heights are metres above Ordnance Datum."""

from pathlib import Path
import sys

import numpy as np
from kit import Front, Model

sys.path.insert(0, str(Path(__file__).parents[2] / "tower-bridge/models"))
from bridge import SIDES, loft

MATERIALS = {"red": (0x96504A, .14, .59), "gold": (0xD2AE70, .13, .59),
             "white": (0xE4DFCD, .09, .62), "blue": (0x566470, .13, .6),
             "stone": (0xB9B0A1, 0, .89), "tidal": (0x756F59, 0, .94),
             "bronze": (0x60594D, .24, .47), "panels": (0xAE885F, .09, .67)}

# Reduced from the two deck edges of way/378283142 v14. Keep the returns
# at the stone abutments and the endpoints shared with the generated walls.
UP = [(-.74, 11.642), (3.51, 11.926), (4.65, 12.272), (5.32, 12.619),
      (5.97, 12.759), (9.56, 12.726), (11.48, 12.854), (11.88, 12.803),
      (12.22, 12.604), (12.795, 11.692), (13.48, 11.136), (14.705, 10.81),
      (59.82, 10.431), (242.48, 10.394), (243.62, 10.663), (244.42, 11.284),
      (244.91, 12.174), (245.07, 13.541), (245.26, 13.883), (245.58, 14.124),
      (245.96, 14.224), (256.819, 14.856)]
DOWN = [(-1.862, 11.719), (1.63, 11.663), (2.56, 11.824), (3.54, 12.469),
        (3.98, 13.126), (4.187, 13.989), (4.37, 14.398), (4.71, 14.687),
        (5.14, 14.798), (10.35, 14.93), (10.69, 14.877), (12.03, 14.043),
        (12.978, 13.858), (257.588, 13.853)]
ROAD = [(-2, 8.36), (5, 8.52), (45, 9.68), (60, 10.09), (80, 10.585),
        (94, 10.85), (105, 10.982), (117, 11.055), (130, 11.081),
        (143, 11.044), (155, 10.928), (169, 10.7), (185, 10.36),
        (205, 9.88), (240, 8.98), (258, 8.50)]
# OSM supports 168255966, 168255969, 168255971 and 168255974.
PIERS = (50.9, 99.5, 149.5, 198.7)
BANKS = (12, 243.5)


def road(t):
    return np.interp(t, *zip(*ROAD))


def edge(q, t):
    return np.interp(t, *zip(*(UP if q < 0 else DOWN)))


def side(m, q):
    return Front(m, (0, 0), (1, 0), (0, -q))


def strip(f, name, ts, section, hidden=()):
    """Join sections (back, front, bottom, top) and cap both ends."""
    for i, (a, b) in enumerate(zip(ts, ts[1:])):
        l, r = section(a), section(b)
        skip = [*hidden] + ([2] if i else []) + ([4] if i < len(ts)-2 else [])
        f.m.hexa(name, [f.at(t, row[j], row[k]) for j in (2, 3)
                        for t, row, k in ((a, l, 0), (a, l, 1), (b, r, 1), (b, r, 0))], skip)


def stone_edge(f, q, points, a, b):
    # Offset normal to each segment, including the near right angle at Vauxhall.
    ts = [a, *[t for t, _ in points if a < t < b], b]
    xy = np.column_stack((ts, edge(q, ts)))
    normals = np.diff(xy, axis=0)[:, ::-1] * [-1, 1]
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    v = np.vstack([normals[0], normals[:-1]+normals[1:], normals[-1]])
    v /= (v*np.vstack([normals, normals[-1]])).sum(1)[:, None]
    for i in range(len(ts)-1):
        skip = ([2] if i else []) + ([4] if i < len(ts)-2 else [])
        f.m.hexa("stone", [f.at(x, road(ts[k])+h, d) for h in (-.94, 1.44)
                            for k, w in ((i, -.04), (i, .51), (i+1, .51), (i+1, -.04))
                            for x, d in [xy[k]+w*v[k]]], skip)


def railing(f, q, ts):
    # Rolled red fascia under the white lip, then a blue horizontal plate.
    # The foot and hand rail have a projecting edge on the pavement side (07).
    for name, start, end, lo, hi in (
            ("blue", -.06, .42, -.31, .24), ("white", -.1, .52, -.32, -.21),
            ("red", -.05, .47, .2, .42), ("red", -.09, .49, .35, .45),
            ("red", -.045, .44, .43, .505),
            ("red", .01, .38, 1.09, 1.36), ("red", -.035, .42, 1.32, 1.4)):
        strip(f, name, ts, lambda t: (edge(q, t)+start, edge(q, t)+end, road(t)+lo, road(t)+hi))
    profile = [(-.32, -1.12), (.08, -1.06), (.35, -.88), (.47, -.62), (.48, -.29)]
    for a, b in zip(ts, ts[1:]):
        l, r = (np.array([f.at(t, road(t)+h, edge(q, t)+x) for x, h in profile]) for t in (a, b))
        v = np.stack([l[:-1], r[:-1], r[1:], l[1:]], 1)[:, [[0, 1, 2], [0, 2, 3]]]
        f.m.add("red", v[:, :, ::-1] if f.flip else v)

    for a, b in zip((BANKS[0], *PIERS), (*PIERS, BANKS[1])):
        a += 1.7 if a in PIERS else 0
        b -= 1.7 if b in PIERS else 0
        # Nine rectangular yellow bars between each pair of heavy red posts.
        posts = np.linspace(a, b, round((b-a)/2.8)+1)
        for t in posts:
            d, h = edge(q, t), road(t)
            f.box("red", t-.115, t+.115, h+.43, h+1.17, d+.02, d+.37, (0, 1))
        for l, r in zip(posts, posts[1:]):
            for t in np.linspace(l+.115, r-.115, 11)[1:-1]:
                d, h = edge(q, t), road(t)
                f.box("gold", t-.055, t+.055, h+.44, h+1.14, d+.123, d+.25, (0, 1))


def arches(m, a, b, rib):
    f = side(m, 1)
    ts = np.linspace(a, b, 11)
    # The soffit in 16 and 23 shows a row of pale ribs and transverse ties.
    for k in range(1, 10):
        def web(t):
            x = -edge(-1, t)+.69+(edge(-1, t)+edge(1, t)-1.38)*k/10
            return x-.135, x+.135, rib(t), rib(t)+1.01
        strip(f, "white", ts, web)
    for t in ts[1:-1]:
        h = rib(t)
        f.box("white", t-.093, t+.093, h+.22, h+.41, -edge(-1, t)+.65, edge(1, t)-.65, (3, 5))
        if road(t)-h > 2.58:
            for k in (1, 3, 5, 7, 9):
                x = -edge(-1, t)+.69+(edge(-1, t)+edge(1, t)-1.38)*k/10
                f.box("white", t-.11, t+.11, h+.87, road(t)-1.16, x-.12, x+.12, (0, 1))
            for x in (-7.42, 10.88):
                u = t + (b-a)/10 * (1 if t < (a+b)/2 else -1)
                f.beam("white", (t, h+.19), (u, road(u)-1.28), .13, .15, x)

    for q in SIDES:
        face = side(m, q)
        ts = np.linspace(a, b, 23)
        for name, x, y, lo, hi in (("gold", -.84, -.57, .04, .99),
                                   ("white", -.99, -.42, 0, .106),
                                   ("gold", -.99, -.42, .94, 1.05)):
            strip(face, name, ts, lambda t: (edge(q, t)+x, edge(q, t)+y, rib(t)+lo, rib(t)+hi),
                  (0, 1) if lo == .04 else ())
        # Vertical stiffening plates divide the outer web. The taller white
        # stanchions end in a foot on its upper flange (15, 26).
        for t in ts[1:-1]:
            d, h = edge(q, t), rib(t)
            face.box("gold", t-.055, t+.055, h+.07, h+.98, d-.59, d-.43, (0, 1, 4))
            if road(t)-h > 2.48:
                face.box("white", t-.107, t+.107, h+.99, road(t)-1.25, d-.87, d-.55, (0, 1))
                face.box("white", t-.18, t+.18, h+1, h+1.16, d-.92, d-.51, (0,))
                if road(t)-h > 3.1:
                    face.box("white", t-.19, t+.19, road(t)-1.47, road(t)-1.26, d-.93, d-.5, (1,))
        if a > BANKS[0] and b < BANKS[1]:
            t = (a+b)/2
            d, h = edge(q, t), road(t)
            for k in SIDES:
                x = t+k*.39
                face.box("blue", x-.083, x+.083, h-1.66, h+1.07, d+.44, d+.65)
                face.box("blue", x-.21, x+.21, h-2.07, h-1.56, d-.54, d+.72)
                face.box("white", x-.12, x+.12, h-1.92, h-1.7, d+.71, d+.78, (0, 1, 3, 4, 5))


def deck(m, far):
    f = side(m, 1)
    # Leave open space under the landward ends. The shared path (8118813)
    # crosses at t=256.6 to 257.5, just under the end of the road deck.
    for a, b, name in ((-1.86, BANKS[0], "stone"), (*BANKS, "blue"), (BANKS[1], 259.6, "stone")):
        ts = [a, *[t for t in (2, 3.54, 4.6, 10.6, 13, 14.705, 60, 80, 100, 130,
                               160, 185, 242.48, 245.1, 246) if a < t < b], b]
        strip(f, name, ts, lambda t: (-edge(-1, t)-.05, edge(1, t)+.05,
                                      road(t)-(1.32 if name == "blue" else .87), road(t)-.2))
    # The ground mesh breaks at the approaches. Return the masonry under
    # the street and give each passage a floor below the riverside paving.
    f.box("stone", 5.2, BANKS[0], -6.3, 8.02, -13.12, 14.98)
    f.box("stone", -2.47, -1.77, -6.3, 8.02, -11.45, 11.52)
    f.box("stone", -2.32, 5.26, -6.24, 3.57, -12.83, 14.73)
    f.box("stone", BANKS[1], 250, -6.3, 8.02, -14.53, 14.02)
    f.box("stone", 259.46, 260.16, -6.3, 8.02, -14.34, 13.67)
    f.box("stone", 249.92, 259.53, -6.24, 4.47, -14.92, 13.98)
    for q, points in zip(SIDES, (UP, DOWN)):
        face = side(m, q)
        stone_edge(face, q, points, points[0][0], BANKS[0])
        stone_edge(face, q, points, BANKS[1], points[-1][0])
        for a, b, d in ((5.65, 10.55, 12.96 if q < 0 else 14.95),
                        (245.7, 249.87, 14.49 if q < 0 else 13.91)):
            face.box("stone", a, b, -6.3, 12.29, d, d+1.06)
            if not far:
                face.box("stone", a-.135, b+.135, 11.88, 12.32, d-.06, d+1.22)
                face.box("stone", a-.05, b+.05, 5.26, 5.49, d-1.7, d+1.18)
        # Follow the short return at Millbank with the bars and both rails.
        ts = [BANKS[0], *[t for t, _ in points if BANKS[0] < t < BANKS[1]],
              80, 100, 130, 160, 185, 205, BANKS[1]]
        ts.sort()
        if not far:
            railing(face, q, sorted([*ts, 115, 145]))
            continue
        strip(face, "red", ts, lambda t: (edge(q, t)-.04, edge(q, t)+.49, road(t)-1.15, road(t)+1.37))
        for a, b in zip(ts, ts[1:]):
            if b-a < 2:
                continue
            for name, offset, lo, hi in (("panels", -.05, .46, 1.12), ("panels", .5, .46, 1.12),
                                         ("blue", .5, -.32, .22)):
                panel = np.array([face.at(t, road(t)+h, edge(q, t)+offset)
                                  for h in (lo, hi) for t in (a, b)])
                v = panel[[[0, 1, 3], [0, 3, 2]]]
                m.add(name, v[:, ::-1] if face.flip == (offset > 0) else v)


def statue(m, q, i, t, d, h):
    """Work left to right as seen from the river. The plinth level follows
    the springing, so the figures in the two middle frames stand higher."""
    base = h-3.89
    face = side(m, q)
    face.box("blue", t-.87, t+.87, base-.87, base+.03, d+1.46, d+2.4)
    face.box("bronze", t-.93, t+.93, base-.09, base+.11, d+1.45, d+2.53)
    face.box("blue", t-1.24, t+1.24, 4.54, 5.18, d+1.59, d+1.68, (4,))
    face.box("gold", t-1.04, t+1.04, base+.1, h+1.26, d+1.64, d+1.68, (4,))
    for k in SIDES:
        x = t+k*1.48
        face.box("red", x-.19, x+.19, 5.19, h+1.85, d+1.57, d+1.94, (4,))
        face.box("red", x-.222, x+.222, 5.14, 5.42, d+1.53, d+2, (4,))
        face.box("red", x-.066, x+.066, 5.4, h+1.74, d+1.92, d+1.99, (0, 1, 4))
        face.box("blue", x-.06, x+.06, h+1.65, h+1.76, d+1.78, d+2.73, (4,))
        face.box("blue", x-.116, x+.116, h+1.68, h+1.89, d+2.61, d+2.84, (0,))
    face.box("red", t-1.84, t+1.84, h+1.76, h+2.04, d+.08, d+1.98)

    def cast(rows, sides=7, pleat=0):
        # Rings are (level, horizontal centre, projection, half width, half depth).
        a = np.arange(sides)*2*np.pi/sides
        r = 1 + pleat*(-1)**np.arange(sides)
        loft(m, "bronze", [(base+y, zip(t-q*(x+w*r*np.cos(a)), q*(d+2+z-depth*r*np.sin(a))))
                           for y, x, z, w, depth in rows])

    def bar(a, b, w):
        def point(x, y, z):
            return face.at(t-q*x, base+y, d+2+z)
        m.beam("bronze", point(*a), point(*b), w, w, face.normal)

    # Upstream, a long tool, the cathedral, a tablet and an urn (30, 12,
    # 26 and 37). Downstream, the extended hand, a standing figure in the
    # distance, the raised hand and palette, and the long mantle (20, 15, 23).
    pose = i if q < 0 else i+4
    lean, turn, left, right = (
        (.11, 1, (-.38, 2.8, .56), (.94, 3.17, .64)),
        (.14, 1, (-.58, 2.25, .34), (.86, 3.24, .63)),
        (-.09, -1, (-.68, 2.1, .33), (.77, 3.37, .55)),
        (-.14, -1, (-.32, 3.04, .68), (.29, 3.01, .72)),
        (-.12, -1, (-1.12, 2.88, .88), (.17, 3.14, .6)),
        (.03, -1, (-.49, 2.18, .32), (.22, 2.93, .57)),
        (-.09, -1, (-.99, 3.63, .75), (.3, 3.15, .64)),
        (.08, 1, (.09, 3.32, .75), (.58, 3.3, .64)))[pose]
    cast([(.08, 0, .04, .75, .49), (.35, -.04, .02, .66, .45),
          (1.74, -lean, .09, .55, .42), (2.55, 0, 0, .59, .42),
          (2.94, lean*.6, .02, .46, .34), (3.53, lean, .08, .64, .44),
          (3.79, lean, 0, .56, .32), (3.98, lean, .05, .24, .21)], 12, .14)
    # Folded cloak behind the shoulders and a raised diagonal fold on the robe.
    width = .85 if pose in (6, 7) else .72
    cast([(.12, .03, -.19, width, .31), (1.7, -.06, -.14, width*.91, .29),
          (3.61, lean, -.1, width, .35), (3.92, lean, -.07, .34, .23)], 8, .1)
    for k in (-1, 0, 1):
        cast([(.12, k*.43, .37, .16, .13), (.39, k*.4+.1, .4, .13, .12),
              (1.65, k*.32-lean, .48-.065*k*k, .083, .11),
              (2.58, k*.29, .32, .06, .078)], 5)
    bar((-.48, 2.49, .31), (.06, 2.8, .45), .163)
    bar((.04, 2.8, .45), (.5, 3.44, .31), .167)
    # Neck, jaw, brow and swept-back hair.
    x = lean+turn*.06
    cast([(3.88, lean, .05, .2, .19), (4.14, x, .17, .18, .2),
          (4.36, x, .14, .29, .3), (4.6, x, .09, .26, .26),
          (4.71, x, .05, .11, .13)])
    cast([(4.19, x-turn*.09, -.1, .22, .22), (4.55, x, .03, .34, .34),
          (4.75, x-turn*.08, .01, .235, .21), (4.79, x, .02, .105, .11)], 6)
    cast([(4.27, x+.13*turn, .42, .09, .092), (4.45, x+.12*turn, .36, .054, .06)], 4)
    for k, hand in zip(SIDES, (left, right)):
        elbow = (lean+k*.68, 3.01 if hand[1] > 2.7 else 2.87, .28)
        cast([(elbow[1]-.09, elbow[0], .28, .155, .16),
              (3.5, lean+k*.61, .13, .21, .225),
              (3.76, lean+k*.46, .045, .177, .17)], 6)
        bar(elbow, hand, .222)
        u, y, z = hand
        cast([(y-.16, u, z, .109, .115), (y+.03, u, z, .155, .165),
              (y+.148, u, z, .089, .104)], 5)
        if pose == 7:
            cast([(.19, k*.59, .04, .22, .32), (2.8, k*.6, .26, .23, .41),
                  (3.41, k*.42+.17, .39, .315, .39), (3.73, k*.43, .04, .21, .24)], 6)
    if pose == 0:
        bar((-.82, 2.64, .53), (1.21, 3.37, .71), .126)
        bar((1.05, 3.05, .7), (1.21, 3.59, .7), .18)
    elif pose == 1:
        bar((.4, 3.35, .66), (1.27, 3.35, .66), .24)
        cast([(3.45, .89, .66, .19, .2), (3.63, .89, .66, .19, .2),
              (3.68, .89, .66, .238, .23), (3.8, .89, .66, .205, .2),
              (3.91, .89, .66, .11, .11), (3.93, .89, .66, .058, .058),
              (4.08, .89, .66, .053, .053)], 8)
        for u in (.47, 1.19):
            bar((u, 3.39, .65), (u, 3.72, .65), .112)
    elif pose == 2:
        bar((.39, 3.42, .53), (1.1, 3.42, .53), .21)
        bar((-.69, 2.27, .32), (-.71, 1.52, .36), .157)
    elif pose == 3:
        cast([(2.86, 0, .65, .2, .17), (3.29, 0, .63, .41, .36),
              (3.6, 0, .63, .24, .2), (3.74, 0, .63, .31, .26)])
    elif pose == 4:
        bar((-1.03, 2.93, .85), (-1.26, 2.79, .94), .16)
    elif pose == 6:
        cast([(3.13, .39, .63, .29, .21), (3.27, .39, .63, .53, .35),
              (3.35, .39, .63, .32, .26)])
        bar((-.99, 3.51, .77), (-.91, 4.14, .8), .105)
    elif pose == 7:
        cast([(4.46, x, .11, .32, .33), (4.65, x, .08, .39, .36),
              (4.86, x-.09, .05, .23, .21)])
        bar((-.26, 4.58, .3), (.29, 4.74, .25), .15)


def pier(m, i, t, far):
    # Lengths to the tips of the two cutwaters, from the OSM plan.
    up, down = [(18.2, 19.2), (17.3, 20.2), (17.4, 20.1), (16.2, 21.2)][i]

    def ring(w, inset):
        return [(t+q*w*np.cos(a), q*(end-inset-4.8+4.8*np.sin(a)))
                for q, end in ((1, down), (-1, up)) for a in np.linspace(0, np.pi, 5 if far else 9)]

    if far:
        loft(m, "tidal", [(-6.3, ring(2.2, 0)), (3.97, ring(2.2, 0))])
    else:
        loft(m, "tidal", [(-6.3, ring(2.53, -.24)), (3.53, ring(2.22, 0)),
                          (3.8, ring(2.09, .47)), (4.04, ring(1.91, 1.4)),
                          (4.14, ring(1.79, 2.97))])
    f = side(m, 1)
    f.box("stone", t-2.06, t+2.06, 3.56, 4.18, -edge(-1, t)-1.8, edge(1, t)+1.8)
    f.box("blue", t-1.42, t+1.42, 4.15, road(t)-.46, -edge(-1, t), edge(1, t))
    for q in SIDES:
        face = side(m, q)
        d, h = edge(q, t), road(t)
        face.box("red", t-1.79, t+1.79, 4.15, h+2.01, d, d+1.62)
        face.box("white", t-1.27, t+1.27, 5.5, h+1.54, d+1.11, d+1.65)
        if far:
            face.box("bronze", t-.71, t+.71, h-4.32, h+.96, d+1.63, d+2.28)
            face.box("blue", t-.25, t+.25, h+1.99, h+10, d, d+.5)
        else:
            statue(m, q, i, t, d, h)
            # Short arms turn the deck lights over the roadway.
            face.lathe("blue", t, d+.23, [(.14, h+1.98), (.08, h+9.97)], 6)
            face.box("blue", t-.074, t+.074, h+9.88, h+10.02, d-1.35, d+.25)
            face.lathe("blue", t, d+.23, [(.22, h+1.98), (.22, h+2.25), (.13, h+2.39)], 6)
            face.box("blue", t-.18, t+.18, h+9.78, h+10.04, d-2.02, d-1.22)
            face.box("white", t-.156, t+.156, h+9.73, h+9.8, d-1.96, d-1.29, (1,))
            tip = (down if q > 0 else up)-1.87
            face.box("blue", t-.08, t+.08, 3.85, 4.74, tip-.08, tip+.08)
            face.box("blue", t-.53, t+.53, 4.68, 5.07, tip-.32, tip+.32)
            for k in SIDES:
                x = t+k*.24
                face.box("white", x-.119, x+.119, 4.76, 4.97, tip+.31, tip+.36, (4,))
            face.box("blue", t-.13, t+.13, 4.16, 4.28, d+1.56, tip+.11)
            face.box("stone", t-1.94, t+1.94, 4.14, 4.31, d-.63, d+1.79)


def span(m, a, b, far):
    # Scale the parabola and depth of the gold web from the centre span in 26.
    def rib(t):
        u = (2*t-a-b)/(b-a)
        return road(t)-2.29-(road(t)-6.57)*u*u

    if not far:
        arches(m, a, b, rib)
        return
    f = side(m, 1)
    ts = np.linspace(a, b, 9)
    strip(f, "gold", ts, lambda t: (-edge(-1, t)+.45, edge(1, t)-.45, rib(t), rib(t)+1.01))
    for t in ts[1:-1]:
        if road(t)-rib(t) > 2.92:
            f.box("white", t-.26, t+.26, rib(t)+.88, road(t)-1.26, -edge(-1, t)+.6, edge(1, t)-.6)


def build(far):
    # The sky shows through the fine lamp columns and railings from 780 m.
    m = Model(MATERIALS | {"blue": (0x70818E, .1, .7)} if far else MATERIALS)
    deck(m, far)
    for i, t in enumerate(PIERS):
        pier(m, i, t, far)
    for a, b in zip((BANKS[0], *PIERS), (*PIERS, BANKS[1])):
        span(m, a+(1.38 if a in PIERS else 0), b-(1.38 if b in PIERS else 0), far)

    # Rotate the first section at E530032.260 N178250.511 about E530139 N178179.
    c, n = .8233346, .56755628
    for name, parts in m.tris.items():
        if parts:
            xyz = np.concatenate(parts)
            m.tris[name] = [xyz @ [[c, 0, n], [0, 1, 0], [-n, 0, c]] + [-106.74, 0, -71.511]]
    path = Path(__file__)
    m.save(path.with_name(path.stem + ("-far" if far else "") + ".glb"))


for far in (False, True):
    build(far)
