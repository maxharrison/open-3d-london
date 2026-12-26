"""15 to 22 Cornhill, a Portland stone bank of 1930, with the narrower front of 13 to 14 at its west end.
Footprint from OSM way/159289637. Proportions measured on the 2022 photos by Doyle of London, the first one
straightened to the 44.3 m front. LiDAR gives 28 m at the main cornice, 32 to 36 m at the set-back floors
and 41 m behind."""

from pathlib import Path

import shapely as s
from kit import Front, Model, inset

DEEP = -2.2
m = Model({"stone": (0xddd8cc, 0, .8), "stone:granite": (0x94918b, 0, .7), "stone:shade": (0xc6c0b3, 0, .85), "bronze": (0x2d2b28, .5, .45),
           "sash": (0xe2dfd6, 0, .6), "glass": (0x667f88, .7, .08), "slate": (0x4c5056, .1, .7)})
foot = [(-26.19, 12.58), (26.24, 10.48), (26.53, 10.47), (26.18, .52), (25.68, .52), (25.21, .52), (24.96, -5.15), (24.67, -5.15),
        (22.64, -5.04), (19.49, -19), (18.26, -24.51), (19.86, -25.19), (18.97, -27.8), (19.93, -28.46), (20.88, -29.13),
        (25.88, -15.42), (33.19, -16.83), (23.89, -42.29), (16.3, -39.17), (-19.8, -24.33), (-25.51, -21.87), (-34.27, -17.83),
        (-29.73, -9.44), (-28.51, 0)]
f = Front(m, *inset(foot[1], foot[0], (0, 0), .45), inside=(0, 0))
END, W = 44.2, f.width  # 15 to 22 runs from 0 to END, and 13 to 14 from there to W.


def back(d, s0=-5, s1=60):
    """The footprint more than d behind the front, between s0 and s1."""
    e = lambda q, r: f.a + f.along * q - f.out * r
    shape = s.Polygon(foot).intersection(s.Polygon([e(s0, d), e(s1, d), e(s1, 90), e(s0, 90)]))
    return max(s.get_parts(shape), key=s.area).exterior.coords[:-1]


m.prism("stone:shade", back(1.35), DEEP, 28.4, "slate")
m.prism("stone:shade", back(2.6, -5, END), 28.4, 34.5, "slate")
m.prism("stone:shade", back(6, -5, END), 34.5, 41.3, "slate")


def windows(shapes, d, cols, rows, frame="sash", **k):
    for shape in shapes:
        f.reveal("stone", shape, d - .05)
        f.window(shape, d, cols, rows, frame=.07, wood=frame, **k)


def wall(h0, h1, holes, s0=0, s1=END):
    f.relief("stone", s.box(s0, h0, s1, h1).difference(s.union_all(holes)), 0, 0, "none")


# Ground floor: an arcade of six tall arches between two doorways.
arches = [9.2 + 5.85 * k for k in range(6)]
arcade = [f.opening(c, 1.75, .35, 8.4, True, 12) for c in arches]
doors = [f.opening(c, 1.15, .1, 5.1) for c in (3.9, 42.1)]
small = [f.opening(c + q, .34, 6.7, 8.4) for c in (3.9, 42.1) for q in (-.68, .68)]
wall(DEEP, 10, arcade + doors + small)
for c, shape in zip(arches, arcade):
    f.reveal("stone", shape, -.95)
    f.window(shape, -.8, 2, 5, .07, .16, wood="bronze")
    f.box("bronze", c - 1.75, c + 1.75, 5.7, 6.4, -.8, -.62)
    f.box("bronze", c - 1.75, c + 1.75, .35, 1.1, -.8, -.6)
    ring = f.opening(c, 2.05, 0, 8.7, True, 12).difference(f.opening(c, 1.75, 0, 8.4, True, 12))
    f.relief("stone", ring.intersection(s.box(0, 6.6, END, 9)), 0, .06)
    f.relief("stone:shade", s.Polygon([(c - .3, 8.35), (c + .3, 8.35), (c + .48, 9.95), (c - .48, 9.95)]), 0, .28)
edges = [5.6] + [c + q for c in arches for q in (-1.75, 1.75)][1:-1] + [40.4]
for a, b in zip([5.35, *[c + 1.75 for c in arches]], [*[c - 1.75 for c in arches], 40.5]):  # Stepped pier bases.
    if b - a < .5:
        continue
    f.box("stone:granite", a, b, DEEP, 1.25, 0, .3)
    f.box("stone", a + .12, b - .12, 1.25, 1.95, 0, .24)
    f.box("stone", a + .6, b - .6, 1.95, 2.75, 0, .15)
for c, shape in zip((3.9, 42.1), doors):
    f.reveal("stone:granite", shape, -.8)
    f.relief("bronze", shape, -.7, -.7, "none")
    f.window(s.box(c - 1.05, 3.1, c + 1.05, 5), -.66, 4, 2, .05, .08, wood="bronze")
    for q in (-1, 1):
        f.window(s.box(c + q * .55 - .42, .4, c + q * .55 + .42, 2.9), -.66, 1, 1, .05, .12, wood="bronze")
    f.surround("stone:granite", shape, .55, 0, .14, sill=False)
    f.box("stone:shade", c - 1.95, c + 1.95, 5.3, 6.3, 0, .3)
    f.row("stone:shade", c - 1.9, c + 1.9, .42, .26, 5.7, 6.55, 0, .36)
    f.box("stone:granite", c - 2.4, c + 2.4, DEEP, 1.2, 0, .26, (4,))
windows(small, -.35, 1, 1)
for c in (1.4, 6.35, 39.7, 43):
    f.garland("stone:shade", c - .55, c + .55, 9.65, .22, 0, .11, 7)
for c in (arches[3] + 2.9, arches[4] + 2.9):  # Lanterns.
    f.box("bronze", c - .2, c + .2, 5.4, 6.2, .05, .5)
    f.box("bronze", c - .28, c + .28, 6.2, 6.3, 0, .58)

# A plain band, a row of small windows and the ledge below the columns.
f.cornice("stone", 0, END, 10, 10.55, .4)
gaps = [7.1 + 2.72 * k for k in range(12)]
band = [f.opening(c, .5, 11.2, 13.15) for c in [2.7, *gaps, 41.6]]
wall(10, 14, band)
windows(band, -.4, 2, 3)
f.cornice("stone", 0, END, 13.9, 14.5, .5)

# Giant colonnade in a deep recess, with three rows of windows behind it.
columns = [5.75 + 2.72 * k for k in range(13)]
recess = s.box(4.95, 15.75, 39.2, 25.6)
side = [f.opening(c, .52, h0, h1) for c in (2.7, 41.6) for h0, h1 in ((15.75, 17.1), (18.2, 20.9))]
slots = [f.opening(c + q, .2, 23, 24.8) for c in (2.7, 41.6) for q in (-.62, 0, .62)]
wall(14, 25.8, [recess, *side, *slots])
f.reveal("stone:shade", recess, -1.15)
inner = [f.opening(c, .43, h0, h1) for c in gaps for h0, h1 in ((15.75, 17), (18, 20.6), (21.9, 24.2))]
f.relief("stone:shade", recess.difference(s.union_all(inner)), -1.15, -1.15, "none")
for shape in inner:
    f.window(shape, -1.3, 1, 1 if shape.bounds[1] < 16 else 3, .035, .06)
for c in gaps:
    f.box("stone:shade", c - .62, c + .62, 21, 21.7, -1.15, -1.08, (4,))
    f.bump("stone:shade", c, 21.35, .17, -1.08, .07, 8)
    f.balustrade("stone", c - .72, c + .72, 14.75, 15.75, -.2, .6, .13)
for c in columns:
    f.box("stone", c - .66, c + .66, 14.5, 15.75, -1.15, .02)
    f.column("stone", c, 15.75, 25.6, .52, -.58, "corinthian", True, 8)
windows(side, -.3, 2, 2)
windows(slots, -.3, 1, 1)
for c in (2.7, 41.6):
    f.balustrade("stone", c - .7, c + .7, 14.75, 15.7, .05, .5, .12)
    f.surround("stone", f.opening(c, .52, 18.2, 20.9), .2, 0, .06)

# Entablature, main cornice and the attic with its corner blocks.
f.box("stone", 0, END, 25.6, 26.1, -.6, .06)
f.box("stone", 0, END, 26.1, 27.2, -.6, .02)
f.row("stone", 0, END, .6, .34, 27.05, 27.25, 0, .2)
f.cornice("stone", -.1, END, 27.2, 28.4, 1.05)
for k in range(0, 13, 2):
    f.bump("stone:shade", 5.75 + 2.72 * k, 28.5, .16, .85, .1, 5)
f.box("stone", 4.4, 39.9, 28.4, 31.7, -2.7, -.75)
f.cornice("stone", 4.3, 40, 31.7, 32.35, .5, -.75)
f.box("stone", 4.9, 39.4, 32.35, 34.2, -2.7, -1.25)
f.cornice("stone", 4.8, 39.5, 34.1, 34.6, .3, -1.25)
f.box("bronze", 5.2, 39, 34.6, 35.4, -3, -1.6)
f.box("stone:shade", 14, 30, 29.9, 30.05, -.75, -.68)
for c in (13, 31):
    f.garland("stone:shade", c - .9, c + .9, 31.4, .35, -.75, .16, 9)
for s0, s1 in ((0, 4.6), (39.7, END)):
    c = (s0 + s1) / 2
    w = f.opening(c, .75, 28.9, 29.9)
    f.box("stone", s0, s1, 28.4, 30.7, -2.7, -.32)
    f.window(w, -.3, 3, 1, .04, .08)
    f.surround("stone", w, .2, -.3, -.2)
    f.cornice("stone", s0 - .05, s1 + .05, 30.6, 31.1, .4, -.32)

# 13 to 14 Cornhill: three windows wide, with a balcony, a deep cornice and an ornate top.
bays = [END + 8.3 * q for q in (.2, .495, .79)]
mid = bays[1]
rows = ((7, 9.5), (11, 13.4), (15.1, 17.4), (18.9, 21.1))
holes = [f.opening(c, .62 if c == mid else .5, h0, h1, c == mid and h0 == 15.1) for h0, h1 in rows for c in bays]
wall(6.3, 22.4, holes, END, W)
wall(DEEP, 6.3, [s.box(END + .9, .1, W - .9, 4.5)], END, W)
f.reveal("stone:shade", s.box(END + .9, .1, W - .9, 4.5), -.6)
f.shopfront(mid, 3.25, .1, 4.5, -.45, "bronze", stall=.5, sign=.7, lights=4)
windows(holes, -.28, 2, 3)
for a in (END + .06, W - .84):
    f.pilaster("stone:shade", a, a + .78, 0, 4.6, .14)
    f.medallion("stone:shade", a + .39, 5.3, .42, .02, .16)
f.medallion("stone:shade", mid + .9, 5.3, .48, .02, .16)
f.cornice("stone", END, W, 5.85, 6.35, .5)
for k in range(6):  # Banded first floor.
    f.relief("stone", s.box(END + .05, 6.6 + k * .58, W - .05, 7.1 + k * .58).difference(s.union_all([h.buffer(.12, join_style="mitre") for h in holes])), 0, .07)
f.cornice("stone", END, W, 10.1, 10.6, .28)
f.box("stone", mid - 1.35, mid + 1.35, 10.35, 10.6, 0, .85)
f.railing("bronze", mid - 1.3, mid + 1.3, 10.6, 11.6, .8, .2)
for q in (-1, 1):
    f.box("bronze", mid + q * 1.3 - .02, mid + q * 1.3 + .02, 11.5, 11.56, 0, .8)
    f.box("stone:shade", mid + q * 1 - .17, mid + q * 1 + .17, 9.7, 10.35, 0, .6)
    f.garland("stone:shade", mid + q * .85 - .04, mid + q * .85 + .04, 9.5, -.9, 0, .11, 5)
    for h0, h1 in rows[1:3]:
        shape = f.opening(mid + q * (bays[2] - mid), .5, h0, h1)
        f.surround("stone", shape, .22, 0, .08)
        f.box("stone", shape.bounds[0] - .32, shape.bounds[2] + .32, h1 + .3, h1 + .45, 0, .2)
    f.medallion("stone:shade", mid + q * 1.18, 20.1, .48, 0, .13)
    f.box("stone:shade", mid + q * .95 - .15, mid + q * .95 + .15, 16.4, 17.9, 0, .2)
    f.bump("stone:shade", mid + q * 1, 14.3, .32, 0, .3, 7)
    f.bump("stone:shade", mid + q * .95, 14.72, .16, .05, .22, 7)
f.pediment("stone", mid - 1.3, mid + 1.3, 17.95, .5, 0, .36, arc=True)
f.medallion("stone:shade", mid, 14.35, .4, 0, .14)
f.box("stone", END, W, 21.4, 22.4, 0, .1)
f.row("stone:shade", END + .2, W - .2, 2.6, .5, 21.6, 22.6, .1, .65)
f.cornice("stone", END, W, 22.4, 23, .95)
f.railing("bronze", END + .1, W - .1, 23, 24.1, .85, .24)
f.box("slate", END, W, 23, 27.6, -2.6, -1.3)
for c in (bays[0], bays[2]):
    f.dormer("stone", c, .5, 23, 25.2, -1.6, -.6, "slate", "flat", cols=2, rows=3)
f.box("stone", mid - 1.5, mid + 1.5, 23, 26.6, -2.2, -.55)
w = f.opening(mid, .72, 23.2, 25.9, True)
f.window(w, -.5, 2, 4)
f.surround("stone", w, .22, -.55, -.35, sill=False)
for q in (-1, 1):
    f.box("stone:shade", mid + q * 1.15 - .17, mid + q * 1.15 + .17, 24.8, 26.3, -.55, -.25)
f.pediment("stone", mid - 1.55, mid + 1.55, 26.7, .8, -.9, -.2, arc=True)
f.medallion("stone:shade", mid, 26.95, .38, -.2, .2)
for w2, h0, h1 in ((1.15, 27.2, 28.3), (.8, 28.3, 29.1), (.45, 29.1, 29.8)):
    f.box("stone", mid - w2, mid + w2, h0, h1, -1.8, -.8)
f.box("stone:shade", W - .9, W - .15, 22.4, 30.6, -2.4, -1.1)
f.box("stone:shade", W - 1, W - .05, 30.2, 30.5, -2.5, -1)
m.save(Path(__file__).with_suffix(".glb"))
