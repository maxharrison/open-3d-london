from u_h9 import *
h = make("191", {"stone:dark": (0x33353a, 0, .7), "stone:grey": (0x8a8c90, .2, .6), "iron:frame": (0x66696e, .4, .4), "stone:pale": (0xaea89a, 0, .85),
                 "gold": (0xe0b820, 0, .6), "sash:blue": (0x1c2c50, 0, .6), "green": (0x60a080, 0, .6)}, (280, 985, 895, 55), 18.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
D, G, F, P = "stone:dark", "stone:grey", "iron:frame", "stone:pale"
head = 5.4
h.body(D, head, inner=IN, floor="slate")
at = lambda y: (895 - y) / 46.7
# The narrow stone end on the left.
slits = [px(h, 296, 328, z, z + .45) for z in (6.4, 11.0)]
h.face(P, 5.6, 16.0, slits + [s.box(X(332), 5.6, W, 16.0)] if False else slits, 0, 0, X(332))
for w in slits:
    h.win(w, P, 1, 1, -.12, None, F, False)
f.box(D, X(332), W, head, H, -.4, 0)
# Three glazed bays that stand out above the street.
for a, b in ((332, 486), (502, 708), (728, 985)):
    x0, x1 = max(X(a), 0), min(X(b), W - .02)
    f.box(G, x0, x1, 5.9, 7.4, 0, .55)
    z = 7.4
    for hi, n in ((10.1, "glass"), (11.6, G), (14.0, "glass"), (15.6, G), (17.8, "glass")):
        f.box(n, x0 + .06, x1 - .06, z, hi, 0, .45, (0, 1, 4))
        strip(h, F, x0, x1, hi - .04, hi + .04, .47)
        z = hi
    for c in (x0, x1 - .07):
        f.box(F, c, c + .07, 7.4, 17.8, .45, .52)
for a in (494, 718):
    f.box(G, X(a) - .12, X(a) + .12, 6.4, H, 0, .15)
f.box(F, 0, W, H - .15, H, -.4, .1)
small = px(h, 315, 355, .15, 2.5)
dbl = px(h, 385, 465, .15, 2.5)
art = px(h, 467, 495, .15, 2.5)
m = px(h, 526, 662, .15, 2.3)
bm = px(h, 702, 868, .15, 2.3)
up = [px(h, a, b, 3.4, 4.9) for a, b in ((390, 495), (526, 662), (702, 868))]
h.face(D, DEEP, head, [small, dbl, art, m, bm] + up, .02)
h.door(small, D, "iron", 0, -.25, False, F)
h.door(dbl, D, "iron", 0, -.3, True, F)
h.door(art, D, "iron", 0, -.2, False, F)
for k, (a, b) in enumerate(((470, 482), (478, 492), (472, 488), (482, 490), (390, 405), (395, 412))):
    f.box("green", X(a), X(b), .5 + (k % 3) * .55, .56 + (k % 3) * .55, -.19 if k < 4 else .03, -.17 if k < 4 else .04, (4,))
for w in (m, bm):
    h.shopwin(w, D, 3, "iron")
for w in up:
    h.shopwin(w, D, 2, F)
for a in (300, 360, 505, 675, 880):
    f.box("stone", X(a), X(a) + .4, 0, .55, .02, .07, (4,))
f.box("gold", X(522), X(670), at(785), at(730), .02, .12)
h.sign("MOBILE ACCESSORIES", X(526), X(666), at(749), at(735), .125, "sash:blue", .15)
h.sign("& VAPE", X(565), X(630), at(767), at(753), .125, "sash:blue", .15)
f.box("sash", X(705), X(896), at(768), at(719), .02, .12)
f.box("gold", X(705), X(896), at(784), at(768), .02, .12)
h.sign("BASICMART", X(735), X(890), at(751), at(733), .125, "sash:blue", .16)
h.goods(5.4, 8.6, (1.2, 1.8), ("sash", "gold", "green", "sash:blue"), 3)
h.goods(9.4, 13.4, (1.2, 1.8), ("gold", "sash", "sash:blue", "green"), 4)
h.lights(1, 14, 2.5, -.9, 3)
h.lights(1, 14, 5.0, -.9, 2)
h.save()
