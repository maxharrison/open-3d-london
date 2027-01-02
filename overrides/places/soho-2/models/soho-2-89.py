from block import *

B, BY, BR, C, BL, IN = "brick", "brick:yellow", "brick:red", "stucco", "sash:blue", "stucco:in"
h = Block("89", BASE | {B: (0x5a4a3e, 0, .9), BY: (0x807052, 0, .9), BR: (0x76483a, 0, .9), C: (0xe2e1da, 0, .85),
                        BL: (0x233352, 0, .6), IN: (0x8c3c30, 0, .8), "wood": (0xc09a58, .3, .5)}, [(183, 690, 820, 118)])
f, X, Y, W = h.f, h.X, h.Y, h.W
H = Y(118)
head = Y(625)
h.shell(B, head, H, inner=IN, floor="wood")
top = [h.rect(a, b, 180, 245) for a, b in ((224, 268), (343, 391), (463, 513), (564, 613))]
mid = []
for a, b in ((224, 270), (343, 390), (460, 510), (560, 610)):
    x0, x1, lo, hi = X(a), X(b), Y(404), Y(318)
    mid.append(s.Polygon([(x0, lo), (x1, lo), (x1, hi - .14), (x1 - (x1 - x0) * .25, hi - .03), ((x0 + x1) / 2, hi),
                          (x0 + (x1 - x0) * .25, hi - .03), (x0, hi - .14)]))
first = [h.rect(a, b, 502, 603) for a, b in ((232, 272), (343, 388), (458, 503), (556, 600))]
h.face(BY, Y(262), H, top)
h.face(B, head, Y(262), mid + first)
for w in top:
    h.win(w, BY, 2, 2, -.12)
for w in mid:
    h.win(w, B, 2, 3, -.12)
    f.relief(BR, w.buffer(.2, join_style="mitre", mitre_limit=1.5).difference(w).intersection(s.box(0, w.bounds[1], W, 99)), .008, .008, "none")
for i, w in enumerate(first):
    x0, y0, x1, y1 = w.bounds
    h.win(w, C, 2, 3, -.12, None)
    f.relief(C, s.box(x0 - .24, y0, x1 + .24, y1 + .28).difference(w), .05, .05, "holes")
    f.box(C, x0 - .3, x1 + .3, y1 + .28, y1 + .4, 0, .12, (4,))
    f.gable(C, x0 - .3, x1 + .3, y1 + .4, .35, 0, .1, i in (0, 3))
f.cornice(C, 0, W, Y(282), Y(246), .15, ends=False)
f.box(C, 0, W, Y(285), Y(282), 0, .06)
f.box(C, 0, W, Y(420), Y(404), 0, .08)
f.box(C, 0, W, Y(614), Y(603), 0, .1)
h.parapet(B, H)
f.box(C, W - .4, W, Y(246), H + .5, 0, .08)
f.box(C, W - .48, W, H + .5, H + .68, -.4, .13)
door = s.box(X(195), .05, X(238), Y(705))
shop = s.box(X(248), .7, X(572), Y(730))
arch = s.box(X(578), .05, X(614), Y(700)).union(s.Point((X(578) + X(614)) / 2, Y(700)).buffer((X(614) - X(578)) / 2, quad_segs=3))
h.face(BL, DEEP, head, [door, shop, arch], .04)
f.reveal(BL, door, -.5, .04)
f.relief("iron", door, -.5, -.5, "none")
h.shopwin = None
h.win(shop, BL, 5, 1, -.14, None, BL, False, "clear")
h.door(arch.envelope, BL, BL, .5, -.2, True, BL)
f.box(BL, 0, W, head - .12, head, 0, .13)
for a in (183, 238, 575, 615, 666):
    f.box(BL, X(a), X(a + 12), 0, head - .12, .03, .1, (0, 4))
h.sign("THE SEAFOOD BAR", X(315), X(505), Y(668), Y(638), .045, "wood", .17)
h.awning(BL, X(240), X(575), Y(678), Y(723), .9, .22)
h.sign("THE SEAFOOD BAR", X(465), X(570), Y(737), Y(725), .905, "sash", .18) if False else None
for a in (248,):
    f.box("sash", X(a), X(a + 24), Y(762), Y(736), .04, .08)
for c in (4.4,):
    h.table(c, -.8)
h.goods(2.0, 8.5, (1.5, 2.0), ("sash", "wood", "clear"), 3)
h.chimneys(B, H)
h.save()
