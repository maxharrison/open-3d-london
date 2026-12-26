"""The steel frame of Broadgate Tower, 20 Primrose Street, which sits on the generated tower.
Plan from OSM way/679581692 v1. The 2009, 2011, 2020 and 2025 photos show 6 tiers, with
3 diagonal modules on each long side and 1 on each end. The north shafts have flat panels one storey
high and a glazed slot up the middle of each."""

from pathlib import Path

import shapely as s
from kit import Front, Model, Wall

HEIGHT, TIERS, FLOORS = 153, 6, 36
DEEP = -2
corners = [(-13.32, -15.21), (9.36, -16.03), (54.53, 37.51), (35.41, 40.75)]

# Service shafts and the corner fin, as (corners, height, lowest panel, side with the glazed slot).
shafts = (([(5.7, 6.06), (2.26, 9.04), (9.18, 17.1), (12.46, 14.22)], 161, 0, 1), ([(9.18, 17.1), (15.78, 24.55), (19.04, 21.67)], 102, 0, 0),
          ([(27.07, 19.78), (24.37, 27.84), (21.15, 37.61), (24.59, 41.34), (43.12, 38.21)], 165, 9, None))

m = Model({"steel": (0xc3c8c9, .55, .38), "joint": (0x7d8487, .3, .5), "glass": (0x627f8b, .7, .08)})
tier = HEIGHT / TIERS
for a, b, modules in zip(corners, corners[1:] + corners[:1], (1, 3, 1, 3)):
    w = Wall(m, a, b, inside=(20, 12))
    for t in range(TIERS + 1):  # Belts between tiers.
        w.box("steel", 0, w.length, max(0, t * tier - .3), min(HEIGHT, t * tier) + .3, .3, .8)
    for t in range(TIERS):  # Diagonals meet at the top of the highest tier, then alternate.
        low, high = t * tier, (t + 1) * tier
        foot, tip = (low, high) if (TIERS - 1 - t) % 2 == 0 else (high, low)
        for k in range(modules):
            left, right = k * w.length / modules, (k + 1) * w.length / modules
            for side in (left, right):
                w.beam("steel", (side, foot), ((left + right) / 2, tip), .75, .5, .55)
    for c in (.15, .95, w.length - .95, w.length - .15):  # Paired columns at each corner.
        w.box("steel", c - .22, c + .22, DEEP, HEIGHT + .3, .3, .75, (0,))
    for floor in range(0, FLOORS, 2):  # Brackets between the pairs.
        h = floor * HEIGHT / FLOORS
        for c in (0, w.length - 1.1):
            w.box("steel", c, c + 1.1, h - .12, h + .12, .2, .95)
for ring, top, low, slot in shafts:
    middle = s.Polygon(ring).centroid.coords[0]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        f = Front(m, a, b, inside=middle)
        gap = s.box(f.width / 2 - 1.1, 0, f.width / 2 + 1.1, top) if i == slot else s.Polygon()
        for h in range(round(low / 4.25) + 1, round(top / 4.25)):
            f.relief("joint", s.box(0, h * 4.25 - .09, f.width, h * 4.25 + .09).difference(gap), .03, .03, "none")
        if i == slot:
            f.relief("glass", s.box(f.width / 2 - 1.1, 10, f.width / 2 + 1.1, top - 4), .05, .05, "none")
            for h in range(3, round(top / 4.25) - 1):
                f.relief("joint", s.box(f.width / 2 - 1.1, h * 4.25, f.width / 2 + 1.1, h * 4.25 + .8), .07, .07, "none")
m.save(Path(__file__).with_suffix(".glb"))
