from pink_h5 import *
P, N = "stucco:cream", "sash:navy"
h = Block("93", BASE | MATS | {P: (0xd9d5c8, 0, .7), N: (0x1e2450, 0, .5), "wood": (0x8a6a48, 0, .7)}, [(137, 395, 733, 150)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
h.body("brick", Y(590) + .05, inner="in")
house(h, ((201, 275), (337, 411), (466, 546)), ((166, 212), (240, 294), (322, 369)), 267, 1.1, (265, 441), 566, None)
sh = Y(566)
g = lambda a, b: (R(h, a, b, 598, 715), 1)
door = s.box(X(226), .05, X(299), Y(625))
shopfront(h, P, sh, [g(170, 220), g(306, 356), (R(h, 228, 298, 598, 620), 1), (door, 1)], [], P, (Y(590), sh), "iron")
# White double doors with glazed upper panels.
f.relief(P, door, -.12, -.12, "none")
for a, b in ((231, 258), (267, 294)):
    f.relief("glass", s.box(X(a), .95, X(b), Y(633)), -.11, -.11, "none")
    f.box(P, X(a), X(b), 1.55, 1.6, -.11, -.095, (0, 1, 3, 4, 5))
f.box("iron", (door.bounds[0] + door.bounds[2]) / 2 - .012, (door.bounds[0] + door.bounds[2]) / 2 + .012, .05, Y(625), -.12, -.105, (0, 1, 4))
capitals(h, ((136, 156), (376, 395)), Y(593))
h.sign("BIRKENSTOCK", X(160), X(372), Y(589), Y(568), .1, N, .22)
h.goods(.4, 4.9, (.9, 1.6), ("wood", "stone", "wood:black"), 5)
h.table(1.2, -1.2)
h.lights(.4, 4.9, 2.5, -.8, 3, "sash")
h.save()
