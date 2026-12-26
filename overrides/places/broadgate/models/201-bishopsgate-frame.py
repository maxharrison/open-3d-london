"""The steel frame on the north end of 201 Bishopsgate, with belts round its curved street front.
Plan from OSM way/32704607. The 2011 photo by David Samuel shows 5 tiers, 4 columns on the north end and
diagonals in its two outer bays."""

from pathlib import Path

from kit import Model, Wall

HEIGHT, TIERS, DEEP = 62.7, 5, -2
curve = [(88.97, 29.71), (83.29, 12.02), (78.1, -7.8), (73.86, -26.14), (71.34, -42.97), (70.23, -53.32)]

m = Model({"steel": (0xc3c8c9, .55, .38)})
north = Wall(m, (70.34, 34.68), (88.97, 29.71), inside=(60, 0))
W, tier = north.length, HEIGHT / TIERS
columns = [.2, .3 * W, .7 * W, W - .2]
for c in columns:
    for q in (-.3, .3):
        north.box("steel", c + q - .18, c + q + .18, DEEP, HEIGHT + .3, .25, .65, (0,))
for t in range(1, TIERS + 1):
    north.box("steel", 0, W, t * tier - .25, t * tier + .25, .25, .7)
for t in range(TIERS):
    low, high = t * tier, (t + 1) * tier
    for a, b in ((columns[0], columns[1]), (columns[3], columns[2])):
        p, q = ((a, high), (b, low)) if t % 2 == 0 else ((a, low), (b, high))
        north.beam("steel", p, q, .6, .4, .45)
for a, b in zip(curve, curve[1:]):
    w = Wall(m, a, b, inside=(60, 0))
    for t in range(1, TIERS + 1):
        w.box("steel", 0, w.length, t * tier - .18, t * tier + .18, 0, .4)
m.save(Path(__file__).with_suffix(".glb"))
