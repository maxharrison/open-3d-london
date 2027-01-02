from block import *

B, C, S, IN = "brick", "stucco", "stone", "stucco:in"
D = "sash:black"
h = Block("87", BASE | {B: (0x874836, 0, .9), C: (0xbcae98, 0, .85), "brick:dark": (0x5f3428, 0, .9), IN: (0xd8d0bc, 0, .8),
                        D: (0x151618, 0, .5), "gold": (0xd8b030, .3, .4), "wood": (0x6a4a30, 0, .7)}, [(455, 1068, 1100, 40)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(805)
h.body(B, head, inner=IN, floor="wood")
cols = [(592, 694), (795, 880), (966, 1036)]
ups = [h.rect(a, b, y0, y1) for y0, y1 in ((606, 771), (355, 508), (95, 250)) for a, b in cols]
h.face(B, head, H, ups)
for w in ups:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 3, 3, -.08, None)
    f.box("sash", x0, x1, (y0 + y1) / 2 - .04, (y0 + y1) / 2 + .04, -.08, -.04, (4,))
    f.relief("sash", w.buffer(.07, join_style="mitre").difference(w), 0, .03)
    f.box(C, x0 - .15, x1 + .15, y0 - .17, y0 - .07, 0, .09)
    f.relief("brick:dark", s.Polygon([(x0 - .1, y1 + .07), (x1 + .1, y1 + .07), (x1 + .2, y1 + .32), (x0 - .2, y1 + .32)]), .005, .015, "none")
h.band("brick:dark", 560, .18, .07)
h.parapet(B, H, S)
for a, b in (((498, 188), (522, 222)), ((498, 222), (522, 188))):
    line(f, "iron", (X(a[0]), Y(a[1])), (X(b[0]), Y(b[1])), .07, .02)
# Pale ground floor with the wide gallery window and the door.
gal = s.box(X(592), Y(1048), X(892), Y(878))
door = s.box(X(978), .1, X(1040), Y(915))
h.face(C, DEEP, head, [gal, door])
h.band(C, 800, .16, .08)
f.relief("sash", gal.buffer(.2, join_style="mitre").difference(gal), 0, .09)
h.shopwin(gal, C, 1, D)
f.box(D, X(592), X(892), Y(905), Y(898), -.16, -.11)
for c in (660, 740, 820):
    f.box(D, X(c), X(c) + .05, Y(898), Y(878), -.16, -.11)
f.box(D, X(750), X(890), Y(1038), Y(1004), -.16, -.145, (0, 1, 3, 4, 5))
h.sign("GPS GALLERY", X(762), X(880), Y(1028), Y(1012), -.14, "sash", .14)
f.cornice(C, X(545), X(910), Y(848), Y(825), .16)
h.door(door, C, D, .6, -.25, False, "sash", "gold")
h.sign("36", X(992), X(1028), Y(944), Y(920), -.21, "sash", .16)
f.relief("sash", door.buffer(.18, join_style="mitre").difference(door).intersection(s.box(0, .1, W, 99)), 0, .06)
f.cornice(C, X(942), W, Y(868), Y(843), .2)
for c in (960, 1058):
    f.box(C, X(c - 8), min(X(c + 8), W), Y(905), Y(868), 0, .12)
f.box("gold", X(936), X(958), Y(915), Y(898), 0, .09)
f.railing("iron", 0, X(968), .02, 1.15, .12, .22)
h.goods(X(600), X(880), (1.4,), ("gold", S, D), 1)
h.lights(X(600), X(880), head - .3, -1.0, 2, "sash")
h.chimneys(B, H)
h.save()
