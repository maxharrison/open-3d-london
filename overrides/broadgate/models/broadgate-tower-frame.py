"""The steel frame of Broadgate Tower, 20 Primrose Street, which sits on the generated tower.
Plan from OSM way/679581692 v1. The 2009, 2011, 2020 and 2025 photos show 6 tiers, with
3 diagonal modules on each long side and 1 on each end."""

from pathlib import Path

from kit import Model, Wall

HEIGHT, TIERS, FLOORS = 153, 6, 36
DEEP = -2
corners = [(-13.32, -15.21), (9.36, -16.03), (54.53, 37.51), (35.41, 40.75)]

m = Model({"steel": (0xc3c8c9, .55, .38)})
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
m.save(Path(__file__).with_suffix(".glb"))
