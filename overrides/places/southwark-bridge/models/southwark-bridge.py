"""Southwark Bridge. Station t runs north from the first road section.
x runs across the road towards the east edge of the deck. Heights are OD."""

from pathlib import Path
import sys

import numpy as np
import shapely as s
from kit import Front, Model

sys.path.insert(0, str(Path(__file__).parents[2] / "tower-bridge/models"))
from bridge import SIDES, loft, solid, wall

MATERIALS = {"stone": (0xB7AEA1, 0, .87), "stone:light": (0xD2C6B4, 0, .83),
             "stone:tidal": (0x77705A, 0, .94), "green": (0x6EACA2, .13, .57),
             "shade": (0x305857, .15, .65), "cream": (0xE3C584, .15, .54),
             "ivory": (0xDCD3B8, .1, .62), "lamp": (0xB7DADB, .12, .35)}

# Reduced from the deck edges of way/378492763 v10, including the two
# curved bays at the south stairs. Distances are positive outwards.
WEST = [(2.58, 8.92), (3.56, 8.94), (4.51, 9.17), (5.28, 9.71), (6.14, 10.87), (6.76, 11.08), (7.18, 11), (7.59, 10.72),
        (7.75, 10.48), (8.54, 9.57), (9.04, 9.22), (10.12, 8.98), (236.41, 10.52),
        (242.06, 10.43), (243.02, 10.61), (244.04, 11.13)]
EAST = [(-.02, 9.12), (.15, 9.07), (.72, 8.73), (1.82, 8.47),
        (3.16, 8.48), (4.13, 8.71), (4.9, 9.25), (5.74, 10.43), (6.21, 10.64),
        (6.56, 10.65), (7.19, 10.34), (7.34, 10.12), (8.14, 9.12), (8.67, 8.72), (9.78, 8.47),
        (35.81, 8.46), (151.18, 8.84), (241.79, 8.45), (242.7, 8.61)]
# The parapet is open between these stations, where the south stairs arrive. Each opening is
# .2 m longer at both ends than the break in the deck edge, so that a person fits through.
STAIRS = {-1: (7.55, 8.74), 1: (7.14, 8.34)}
# Two corners turn out so sharply that they need walls of their own, as (across, station).
TURNS = [[(-8.92, 2.58), (-9.17, 1.49), (-9.74, .7), (-10.57, .19), (-11.38, .03), (-12.21, .02)],
         [(8.61, 242.7), (9.07, 243.47)]]
ROAD = [(-3, 10.276), (30, 11.025), (60, 11.675), (80, 12.08), (104, 12.61),
        (114, 12.8), (123, 12.91), (130, 12.925), (138, 12.87), (148, 12.72),
        (162, 12.43), (195, 11.73), (214, 11.29), (228, 10.94), (247.3, 10.37)]
# Along-river widths and stations from the four OSM bridge supports.
PIERS = (60.8, 105.6, 152.7, 197.5)
BANKS = (21, 234.1)


def road(t):
    return np.interp(t, *zip(*ROAD))


def edge(q, t):
    return np.interp(t, *zip(*(WEST if q < 0 else EAST)))


def side(m, q):
    return Front(m, (0, 0), (0, 1), (-q, 0))


def strip(f, name, ts, section):
    """Join rectangular sections (back, front, bottom, top), closing just the ends."""
    for i, (a, b) in enumerate(zip(ts, ts[1:])):
        left, right = section(a), section(b)
        skip = ([2] if i else []) + ([4] if i < len(ts)-2 else [])
        f.m.hexa(name, [f.at(t, row[j], row[k]) for j in (2, 3)
                        for t, row, k in ((a, left, 0), (a, left, 1), (b, right, 1), (b, right, 0))], skip)


def lanterns(f, q, t):
    d, h = edge(q, t)+.21, road(t)
    f.box("green", t-.62, t+.62, h-.14, h+1.55, d-.25, d+.28)
    f.box("green", t-.33, t+.33, h+1.54, h+1.75, d-.25, d+.28, (0,))
    f.box("shade", t-.42, t+.42, h+.31, h+1.31, d-.27, d+.3, (0, 1, 3, 5))
    f.box("green", t-.38, t+.38, h+.35, h+1.27, d-.28, d+.31, (0, 1, 3, 5))
    for i in SIDES:
        for y in (h+.38, h+1.25):
            x = t+i*.36
            f.box("cream", x-.072, x+.072, y-.07, y+.07, d-.3, d+.33, (0, 1, 3, 5))
    f.lathe("green", t, d, [(.22, h+1.68), (.14, h+2.04), (.102, h+3.72), (.24, h+3.86)], 6)
    f.box("green", t-1, t+1, h+3.8, h+3.96, d-.1, d+.1)
    for i in (-1, 0, 1):
        x, y = t+.93*i, h+(4.26 if i else 4.62)
        f.lathe("shade", x, d, [(.09, h+3.95), (.12, y)], 4)
        f.lathe("cream", x, d, [(.135, y-.115), (.146, y+.015)], 4)
        f.lathe("lamp", x, d, [(.115, y), (.216, y+.46)], 4)
        f.lathe("shade", x, d, [(.21, y+.45), (.286, y+.505), (.065, y+.646)], 4)


def railing(f, q, a, b):
    # The tops and feet of the narrow openings flare into the adjoining
    # casting. Repeat the two pierced faces between the wider panel posts.
    n = round((b-a)/3.36)
    for i in range(n):
        l, r = a+(b-a)*i/n, a+(b-a)*(i+1)/n
        h, d = road(l), edge(q, l)
        f.box("green", l-.16, l+.16, h+.23, h+1.23, d+.02, d+.39, (0, 1))
        count = round((r-l-.32)/.35)
        pitch = (r-l-.32)/count
        x = l+.16+pitch*(np.arange(count)+.5)
        # Each pair of bars shares a pointed shoulder under the handrail.
        faces = np.array([[[-.053, .27], [.053, .27], [.053, 1.18]],
                          [[-.053, .27], [.053, 1.18], [-.053, 1.18]],
                          [[-.5*pitch, .26], [.5*pitch, .26], [0, .43]],
                          [[0, 1.02], [.5*pitch, 1.19], [-.5*pitch, 1.19]]])
        points = (faces[None]+np.stack([x, road(x)], 1)[:, None, None]).reshape(-1, 3, 2)
        for sign in SIDES:
            v = f.map(points, 0)
            v[..., 0] = q*(edge(q, points[..., 0])+.2+.058*sign)
            f.m.add("cream", v[:, ::-1] if f.flip == (sign > 0) else v)


def ironwork(m, q, ts):
    f = side(m, q)
    for name, back, front, lo, hi in (
            ("green", -.03, .46, -.4, .29), ("shade", -.32, .32, -.59, -.37),
            ("green", -.12, .42, -.65, -.53), ("green", -.08, .47, 1.16, 1.32),
            ("shade", -.03, .42, 1.31, 1.4)):
        strip(f, name, ts, lambda t: (edge(q, t)+back, edge(q, t)+front, road(t)+lo, road(t)+hi))
    for a, b in zip((BANKS[0], *PIERS), (*PIERS, BANKS[1])):
        lights = [a+(b-a)*k for k in (.157, .5, .843)]
        for t in lights:
            lanterns(f, q, t)
        if a in PIERS and b in PIERS:
            # Two navigation lights hang below the middle lamp standard
            # in a projecting cradle over each main channel (photos 12 and 25).
            t = lights[1]
            d, h = edge(q, t), road(t)
            for k in SIDES:
                x = t+k*.52
                f.box("green", x-.065, x+.065, h-1.22, h+1.26, d+.46, d+.61)
                f.box("shade", x-.17, x+.17, h-1.42, h-1.09, d+.32, d+.68)
                f.box("cream", x-.096, x+.096, h-1.35, h-1.16, d+.67, d+.71, (0, 1, 3, 4, 5))
            f.box("green", t-.63, t+.63, h-.93, h-.81, d+.42, d+.59)
        for l, r in zip([a+(1.55 if a in PIERS else 0), *lights], [*lights, b-(1.55 if b in PIERS else 0)]):
            railing(f, q, l, r)


def deck(m, far):
    # The solid slab carries the road and forms the ceiling of both bank passages.
    ts = [3.2, 4.7, 6.7, 8.5, 10, *[t for t, _ in ROAD[1:-1]], 236.4, 243]
    for a, b, name in ((.02, BANKS[0], "stone"), (*BANKS, "green"), (BANKS[1], 244.04, "stone")):
        stations = [a, *[t for t in ts if a < t < b], b]
        strip(side(m, 1), name, stations, lambda t: (-edge(-1, t)-.08, edge(1, t)+.08, road(t)-1.26, road(t)-.19))
    for q, points in zip(SIDES, (WEST, EAST)):
        f = side(m, q)
        for a, b, name in ((points[0][0], STAIRS[q][0], "stone"), (STAIRS[q][1], BANKS[0], "stone"),
                           (*BANKS, "green"), (BANKS[1], points[-1][0], "stone")):
            ts = [a, *sorted({t for t, _ in points + ROAD if a < t < b}), b]
            if not far and name == "green":
                ironwork(m, q, ts)
                continue
            if far and name == "green":
                # The same solid wall carries a raised band in the colour
                # of the pierced panels at the change of detail.
                ts = [a, 36, 80, 104, 119, 130, 142, 151, 195, 214, b]
                strip(f, "green", ts, lambda t: (edge(q, t)-.03, edge(q, t)+.49, road(t)-1.29, road(t)+1.39))
                strip(f, "panels", ts, lambda t: (edge(q, t)-.045, edge(q, t)+.505, road(t)+.38, road(t)+1.16))
                continue
            strip(f, name, ts, lambda t: (edge(q, t)-.03, edge(q, t)+.49, road(t)-1.29, road(t)+1.37))
    for a, b in ((.02, 2.1), (8.7, 20.5), (20.5, BANKS[0]), (BANKS[1], 234.6), (243.2, 244.04)):
        strip(side(m, 1), "stone", [a, b], lambda t: (-6.85 if a == 8.7 else -edge(-1, t), edge(1, t), -6.2, road(t)-.4))

    for line in TURNS:
        outer = s.LineString(line).offset_curve(-.23, join_style="mitre")
        h = road(line[-1][1])
        wall(m, "stone", list(outer.coords), .52, h-1.29, h+1.4)


def turret(f, t, d, top):
    """The oculus goes all the way through the arched head (photos 20, 22 and 32)."""
    def head(w, h):
        a = np.linspace(0, np.pi, 11)
        return [(t+1.8*w, h-.66), *zip(t+1.22*w*np.cos(a), h-.66+.66*np.sin(a)),
                (t-1.8*w, h-.66)]

    base = top-3.55
    crown = s.Polygon([(t-1.8, base), (t+1.8, base), *head(1, top-.18)])
    eye = s.Point(t, top-1.69).buffer(.63, quad_segs=5)
    solid(f, "stone", crown.difference(eye), d+.015, d+1.82)
    ring = s.Point(t, top-1.69).buffer(.85, quad_segs=5).difference(eye)
    f.relief("stone:light", ring, d+1.82, d+1.89, "all")
    solid(f, "stone:light", s.Polygon(head(1.12, top)+head(1.12, top-.27)[::-1]), d-.05, d+2.02)
    # Course edges along the two cheeks stand proud of the panel.
    f.box("stone", t-1.76, t+1.76, 5.19, base+.01, d+.015, d+1.81, (0, 1))
    for h in np.arange(6.21, base-.28, 1.09):
        for k in SIDES:
            x = t+k*1.61
            back = d+.03 if h+.53 > road(t)-.22 else d-1.99
            f.box("stone", x-.25, x+.25, h, min(base, h+.53), back, d+1.89, (4,))
    # Carved brackets tucked under the projecting coping on the two returns.
    for k in SIDES:
        for offset in (.35, .75, 1.15, 1.55):
            f.box("stone:light", t+1.8*k-.13, t+1.8*k+.13, top-2.1, top-1.09,
                  d+offset-.13, d+offset+.13, (1,))
    # A projecting keystone, stepped tablet and flared plinth.
    h = top-2.88
    field = s.Polygon([(t-.94, h), (t-.94, 6.97), (t-.64, 6.97), (t-.64, 6.39),
                       (t+.64, 6.39), (t+.64, 6.97), (t+.94, 6.97), (t+.94, h)])
    f.relief("stone:light", field, d+1.79, d+2.05)
    f.relief("stone", s.Polygon([(t-1, h+.22), (t-1, h-.31), (t-.44, h-.49),
                                 (t, h-.6), (t+.44, h-.49), (t+1, h-.31), (t+1, h+.22)]), d+1.8, d+2.36)
    f.sweep("stone:light", [(d+1.61, 5.02), (d+2.15, 5.12), (d+2.21, 5.31),
                            (d+1.92, 5.67), (d+1.78, 6.18)], t-1.99, t+1.99)


def pier(m, t, far):
    def ring(r, length):
        return [(q*(edge(q, t)+.83+length*np.cos(a)), t+q*r*np.sin(a))
                for q in (1, -1) for a in np.linspace(-np.pi/2, np.pi/2, 4 if far else 11)]

    # A rounded cap on each cutwater slopes down towards the water.
    if far:
        loft(m, "stone:tidal", [(-6.2, ring(2.32, 2.95)), (4.15, ring(2.32, 2.95))])
    else:
        loft(m, "stone:tidal", [(-6.2, ring(2.55, 3.42)), (3.68, ring(2.31, 3.12)),
                                (4.05, ring(2.27, 3.04)), (4.37, ring(2.16, 2.24)), (4.56, ring(2.07, 1.23))])
        for h in (2.13, 2.88, 3.63):
            r = 2.34+(3.68-h)*.025
            loft(m, "stone:tidal", [(h, ring(r, r+.83)), (h+.085, ring(r, r+.83))])
    side(m, 1).box("stone", t-2.07, t+2.07, 3.9, 5.29, -edge(-1, t)-1.7, edge(1, t)+1.7)
    for q in SIDES:
        f = side(m, q)
        d, top = edge(q, t), road(t)+4.04
        f.box("stone", t-1.85, t+1.85, 5.22, road(t)-.45, d-2.3, d+1.7)
        if far:
            cap = s.Polygon([(t-1.76, road(t)-.5), (t+1.76, road(t)-.5), (t+1.76, top-.69),
                             (t+.55, top), (t-.55, top), (t-1.76, top-.69)])
            solid(f, "stone", cap, d+.02, d+1.88)
        else:
            turret(f, t, d, top)


def span(m, a, b, far):
    # Scale the spring and crown of the rib from the central arch in photo 12.
    def rib(t):
        u = (2*t-a-b)/(b-a)
        return road(t)-2.37-(road(t)-7.27)*u*u

    f = side(m, 1)
    if far:
        ts = np.linspace(a, b, 11)
        strip(f, "green", ts, lambda t: (-edge(-1, t)+.72, edge(1, t)-.72, rib(t), rib(t)+1.19))
        for t in ts[1:-1]:
            if road(t)-rib(t) > 3.75:
                f.box("cream", t-.255, t+.255, rib(t)+.85, road(t)-1.2, -edge(-1, t)+.8, edge(1, t)-.8)
        return

    # Seven parallel ribs. Floor beams cross the arch and tie the webs
    # together just above the bottom flanges (photos 13 and 19).
    ts = np.linspace(a, b, 15)
    for k in range(1, 6):
        def web(t):
            x = -edge(-1, t)+1.31+(edge(-1, t)+edge(1, t)-2.62)*k/6
            return x-.127, x+.127, rib(t), rib(t)+1.18
        strip(f, "ivory", ts, web)
    for t in ts[1:-1]:
        h = rib(t)
        f.box("ivory", t-.09, t+.09, h+.11, h+.33, -edge(-1, t)+1.25, edge(1, t)-1.25, (2, 4))
        f.box("shade", t-.082, t+.082, road(t)-1.47, road(t)-1.22, -edge(-1, t)+.13, edge(1, t)-.13, (1,))
        if road(t)-h > 2.67:
            for k in (1, 3, 5):
                x = -edge(-1, t)+1.31+(edge(-1, t)+edge(1, t)-2.62)*k/6
                f.box("ivory", t-.12, t+.12, h+1.06, road(t)-1.2, x-.13, x+.13, (0, 1))
            for q in SIDES:
                u = t + ((b-a)/14 if t < (a+b)/2 else -(b-a)/14)
                f.beam("ivory", (t, h+.25), (u, road(u)-1.22), .16, .2, q*5.1)
    for q in SIDES:
        face = side(m, q)
        ts = np.linspace(a, b, 21)
        for name, back, front, lo, hi in (("green", -1.51, -1.1, .06, 1.13),
                                           ("ivory", -1.63, -.98, 0, .105),
                                           ("green", -1.63, -.98, 1.09, 1.21)):
            strip(face, name, ts, lambda t: (edge(q, t)+back, edge(q, t)+front, rib(t)+lo, rib(t)+hi))
        # The outer stanchions have splayed heads and feet, leaving light
        # through the spandrels even beside the granite piers.
        for sign, start in ((1, a), (-1, b)):
            pitch = (b-a)/30
            for j in range(10):
                t = start+sign*(j+.35)*pitch
                d, low, high = edge(q, t)-1.13, rib(t)+1.14, road(t)-1.23
                if high-low < .12:
                    break
                w = min(.21, (high-low)*.28)
                face.box("cream", t-.086, t+.086, low-.07, high, d-.22, d, (0, 1))
                for y, v in ((low, 1), (high, -1)):
                    for k in SIDES:
                        shape = s.Polygon([(t, y), (t+k*(.08+w), y), (t, y+v*(w+.1))])
                        face.relief("cream", shape, d+.01, d+.01, "none")
                if j:
                    face.box("cream", min(t, t-sign*pitch), max(t, t-sign*pitch), high-.11, high+.04, d-.24, d-.015, (1, 3, 5))


def build(far):
    # At map scale the eye sees the cream bars mixed with the view through them.
    m = Model(MATERIALS | {"panels": (0xA6AF94, .12, .62)})
    deck(m, far)
    for t in PIERS:
        pier(m, t, far)
    for a, b in zip((BANKS[0]-1.88, *PIERS), (*PIERS, BANKS[1]+1.88)):
        span(m, a+1.85, b-1.85, far)

    # Rotate the local deck frame to British National Grid about E532363 N180603.
    c, n = .94830261, .31736754
    for name, parts in m.tris.items():
        if parts:
            xyz = np.concatenate(parts)
            m.tris[name] = [xyz @ [[c, 0, n], [0, 1, 0], [-n, 0, c]] + [-39.237, 0, 117.573]]
    path = Path(__file__)
    m.save(path.with_name(path.stem + ("-far" if far else "") + ".glb"))


for far in (False, True):
    build(far)
