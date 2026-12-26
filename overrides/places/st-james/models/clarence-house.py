"""Clarence House. OSM way 54478457 turned 33.6 degrees to follow Stable Yard.
The 1 m DSM gives a 17 to 18 m roof. Proportions and the nine bays facing
the yard follow photos 41 to 44. The garden side repeats the visible details.
"""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"stucco": (0xeee8dc, 0, .84), "trim": (0xfffcf3, 0, .78), "shade": (0xb9ad9b, 0, .85),
           "sash": (0xf7f4ea, 0, .65), "glass": (0x4b5e68, .6, .12), "lead": (0x62696c, .16, .7),
           "clay": (0x864c3c, 0, .76), "iron": (0x383735, .3, .56)})
DEEP = -2
box = s.box
# The steps at the north and east are party walls with the palace.
foot = [(-14.64, -11.51), (15.515, -11.513), (15.471, 10.966), (8.133, 10.966),
        (8.145, 3.247), (-1.578, 3.247), (-1.589, 7.432), (4.954, 7.432),
        (4.933, 17.969), (-14.702, 17.97)]
outline = s.Polygon(foot)
core = outline.buffer(-.35, join_style="mitre")
m.prism("stucco", core.exterior.coords[:-1], DEEP, 16.61, "lead")


def panel(f, colour, shape, d):
    f.relief(colour, shape, d, d, "none")


def sash(f, x, r, b, t, arch=False, wide=False):
    p = f.opening(x, r, b, t, arch, 10)
    f.reveal("shade", p, -.235)
    panel(f, "sash", p, -.224)
    panel(f, "glass", p.buffer(-.066, join_style="mitre"), -.201)
    spring = t-r if arch else t
    panes = 6 if wide else 4 if f.width > 25 else 2
    for c in np.linspace(x-r, x+r, panes+1)[1:-1]:
        panel(f, "sash", box(c-.018, b, c+.018, spring), -.17)
    for y in np.linspace(b, spring, 5 if f.width > 25 else 3)[1:-1]:
        dh = .043 if abs(y-(b+spring)/2) < .01 else .018
        panel(f, "sash", box(x-r, y-dh, x+r, y+dh), -.157)
    if arch:
        panel(f, "sash", box(x-r, spring-.045, x+r, spring+.045), -.15)
        centre = s.Point(x, spring)
        fan = centre.buffer(.32, quad_segs=4).difference(centre.buffer(.276, quad_segs=4))
        panel(f, "sash", fan.intersection(box(x-r, spring, x+r, t)), -.155)
        for a in (np.pi/4, 3*np.pi/4):
            ends = [(x+q*np.cos(a), spring+q*np.sin(a)) for q in (.3, r-.03)]
            panel(f, "sash", s.LineString(ends).buffer(.025, cap_style="flat"), -.15)
        # Deep concentric archivolts with a projecting impost.
        for radius, width, depth in ((r, .22, .048), (r+.22, .105, .138)):
            outer = f.opening(x, radius+width, b, spring+radius+width, True, 10)
            inner = f.opening(x, radius, b-.2, spring+radius, True, 10)
            band = outer.difference(inner)
            if radius > r:
                band = band.intersection(box(x-2, spring, x+2, t+.5))
            if radius > r:
                f.relief("trim", band, 0, depth)
            else:
                panel(f, "trim", band, depth)
        for c in (x-r-.19, x+r+.19):
            f.box("trim", c-.19, c+.19, spring-.06, spring+.06, -.045, .144, (4,))
    elif f.width > 25:
        frame = p.buffer(.12, join_style="mitre").difference(p)
        f.relief("trim", frame, 0, .066, "holes")
        f.box("trim", x-r-.18, x+r+.18, b-.14, b-.03, -.03, .134, (4,))
    if wide:
        for c in (x-r*.55, x+r*.55):
            f.box("trim", c-.052, c+.052, b, t, -.215, .047, (0, 1, 4))
    return p


def balusters(f, a, b, h, d, height, pitch):
    f.box("trim", a, b, h, h+.105, d-.116, d+.116, (0,))
    f.box("trim", a, b, h+height-.107, h+height, d-.133, d+.133)
    n = round((b-a)/pitch)
    for x in np.linspace(a, b, 2*n+1)[1::2]:
        f.lathe("trim", x, d, [(.094, h+.105), (.047, h+height-.244), (.094, h+height-.104)], 3)


def balcony(f):
    c = f.width/2
    f.box("trim", c-2.02, c+2.02, 4.44, 4.8, -.05, 1.36)
    for x in (c-1.64, c+1.64):
        f.box("trim", x-.205, x+.205, 4.8, 5.68, 1.01, 1.39, (0,))
        f.box("trim", x-.23, x+.23, 5.62, 5.75, .96, 1.43)
        a = f.a + f.along*x
        side = Front(m, a, a+f.out*1.21, f.a+f.along*c)
        bracket = s.Polygon([(0, 3.66), (.32, 3.71), (.9, 4.15), (1.26, 4.2), (1.26, 4.44), (0, 4.44)])
        side.relief("trim", bracket, -.19, .19)
        mirror = Front(m, side.a, side.b, side.a+side.out)
        panel(mirror, "trim", bracket, .19)
        side.medallion("shade", .28, 4.02, .194, .18, .059)
        balusters(side, 0, 1, 4.8, 0, .92, .245)
    balusters(f, c-1.45, c+1.45, 4.8, 1.21, .92, .27)


def bands(f, length, openings):
    f.box("trim", 0, length, DEEP, .61, -.08, .074, (0, 4))
    f.sweep("trim", [(0, 4.33), (.05, 4.33), (.074, 4.53), (.14, 4.61), (.14, 4.76), (0, 4.76)], 0, length)
    f.box("trim", 0, length, 5.32, 5.45, -.03, .14, (4,))
    for band in s.get_parts(box(0, 7.89, length, 7.98).difference(openings)):
        f.relief("trim", band, 0, .109)
    f.sweep("trim", [(0, 9.01), (.08, 9.01), (.12, 9.12), (.22, 9.17), (.22, 9.26), (0, 9.26)], 0, length)
    f.cornice("trim", -.44, length+.44, 12.32, 12.93, .46)
    f.sweep("trim", [(0, 15.86), (.12, 15.86), (.27, 16.07), (.36, 16.11),
                     (.36, 16.23), (0, 16.23)], -.35, length+.35)
    for x in np.arange(.16, length-.08, .285):
        panel(f, "shade", box(x-.037, 12.53, x+.037, 12.7), .225)


def roofline(f, marks, openwork):
    w = f.width
    f.box("stucco", 0, w, 16.22, 16.77 if openwork else 17.33, -.44, .026, (0,))
    if openwork:
        for a, b in zip(marks, marks[1:]):
            f.box("trim", a, a+.48, 16.74, 17.36, -.35, .022, (0, 1))
            f.box("trim", b-.48, b, 16.74, 17.36, -.35, .022, (0, 1))
            balusters(f, a+.48, b-.48, 16.76, -.12, .61, .34)
    f.box("trim", -.05, w+.05, 17.33, 17.47, -.47, .093, (0,))


def facade(f, garden):
    w = f.width
    openings = []
    if garden:
        centres = [3.27, 7.14, 10.28, 13.42, 16.56, 19.7, 22.84, 26.84]
        joints = [0, 5.56, 15, 24.43, w]
    else:
        centres = [2.44, 5.48, 8.52, 12, w/2, w-12, w-8.52, w-5.48, w-2.44]
        joints = [0, 10.21, w-10.21, w]
    for i, c in enumerate(centres):
        wide = garden and i in (0, len(centres)-1)
        side = not garden and i in (3, 5)
        r = 1.36 if wide else .48 if side else .705
        openings.append(sash(f, c, min(.71, r), 1.07, 3.69))
        openings.append(sash(f, c, r, 5.44, 8.49 if wide else 7.94+r, not wide, wide))
        if wide:
            f.pediment("trim", c-1.63, c+1.63, 8.55, .62, 0, .24, inner="stucco")
        for b, t in ((9.75, 11.97), (13.44, 15.45)):
            openings.append(sash(f, c, r, b, t, wide=wide))
        if garden or i not in (3, 4, 5):
            panel(f, "shade", box(c-r-.23, 4.79, c+r+.23, 5.33), .023)
            for x in np.arange(c-r-.12, c+r+.2, .229):
                panel(f, "trim", s.Polygon([(x-.06, 4.79), (x-.086, 4.96), (x-.042, 5.18), (x-.07, 5.33),
                                             (x+.07, 5.33), (x+.042, 5.18), (x+.086, 4.96), (x+.06, 4.79)]), .063)
    holes = s.union_all(openings)
    panel(f, "stucco", box(0, DEEP, w, 16.6).difference(holes), 0)
    for h in np.arange(.64, 4.28, .45):
        panel(f, "shade", box(0, h, w, h+.027).difference(holes), .014)
    for c in joints:
        a, b = max(0, c-.46), min(w, c+.46)
        if c == 0:
            b = .98
        elif c == w:
            a = w-.98
        f.box("trim", a, b, .56, 16.12, -.05, .082, (0, 1, 4))
        for h in np.arange(.64, 16.08, .45):
            panel(f, "shade", box(a, h, b, h+.024), .098)
    bands(f, w, holes)
    for x in np.arange(.22, w, .56):
        f.box("trim", x-.079, x+.079, 4.01, 4.39, 0, .136, (1, 4))
    roofline(f, np.linspace(0, w, 10), True)
    if not garden:
        balcony(f)
        # Stable Yard Road reaches the wall in the map, so keep the low
        # area rail against the plinth to keep the full road width clear.
        for c in centres:
            f.box("shade", c-1.1, c+1.1, .34, .88, 0, .088, (4,))
            for x in np.linspace(c-1, c+1, 11):
                panel(f, "trim", box(x-.054, .36, x+.054, .86), .122)
        f.box("trim", 0, w, .85, .99, -.04, .145)


for i, (a, b) in enumerate(zip(foot, foot[1:]+foot[:1])):
    f = Front(m, a, b, np.array(a)+[a[1]-b[1], b[0]-a[0]])
    if i in (0, 9):
        facade(f, i == 0)
        continue
    w = f.width
    # The palace ranges hide the lower storeys. Keep the upper returns
    # aligned with their neighbours and leave the light well clear.
    openings = []
    for x in np.linspace(0, w, 2*max(1, round(w/3.3))+1)[1::2]:
        openings.append(sash(f, x, .67, 13.44, 15.45))
        if i in (2, 3, 4, 5, 6, 7):
            openings.append(sash(f, x, .67, 9.75, 11.97))
    panel(f, "stucco", box(0, DEEP, w, 16.62).difference(s.union_all(openings)), 0)
    f.box("trim", 0, w, 12.52, 12.9, -.04, .21)
    f.box("trim", 0, w, 16, 16.24, -.04, .19)
    roofline(f, [], False)

# Low lead slopes inside the parapet, with rows of pots on broad rendered stacks.
def hip(x, y, rx, ry, h):
    corners = [[x-rx, 16.57, -y+ry], [x+rx, 16.57, -y+ry], [x+rx, 16.57, -y-ry], [x-rx, 16.57, -y-ry]]
    a, b, c, d = corners
    l, r = [x-rx+2.65, h, -y], [x+rx-2.65, h, -y]
    m.add("lead", [[a, b, r], [a, r, l], [b, c, r], [c, d, l], [c, l, r], [d, a, l]])


hip(.45, -5.55, 14.49, 5.45, 18.37)
hip(-4.78, 12.49, 9.31, 4.86, 17.79)
hip(-8.1, 4.24, 5.65, 5.64, 17.89)
hip(11.8, 3.51, 3.2, 6.89, 17.72)
for x, y, top, pots in [(-11, 14.2, 18.44, 4), (-4.1, 16.6, 18.59, 5), (2.5, 12, 18.36, 3),
                        (-10.7, .35, 18.79, 4), (-4, -7.9, 18.84, 5), (5.2, -6.6, 18.97, 4), (12, -.33, 18.49, 4)]:
    f = Front(m, (x, y), (x+1, y), (x, y-1))
    r = .206*pots+.13
    f.box("stucco", -r, r, 16.6, top, -.43, .43, (0, 1))
    f.box("trim", -r-.08, r+.08, top-.17, top, -.51, .51)
    for c in np.linspace(-r+.27, r-.27, pots):
        f.lathe("clay", c, 0, [(.145, top), (.112, top+.43), (.147, top+.52)], 4)
        rim = [f.at(c+.147*np.cos(a), top+.52, .147*np.sin(a)) for a in 2*np.pi*np.arange(4)/4]
        m.add("iron", [[rim[0], rim[k], rim[k+1]] for k in (1, 2)])

a = np.deg2rad(33.6)
for parts in m.tris.values():
    for v in parts:
        v[..., [0, 2]] = v[..., [0, 2]] @ [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
m.save(Path(__file__).with_suffix(".glb"))
