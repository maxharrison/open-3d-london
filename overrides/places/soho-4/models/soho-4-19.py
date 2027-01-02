from mine_h1 import *

B, Pk = "brick", "stucco:pink"
h = Block("19", BASE | {B: (0x7c6448, 0, .9), Pk: (0xd49a86, 0, .8), "stucco:in": (0x6a4030, 0, .8), "green": (0x2f5230, 0, .8),
                        "wood": (0x6a3c26, 0, .7), "lamp": (0xffb848, 0, .4)}, [(118, 466, 825, 195)], 14.5)
h.keep = (Pk,)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
head = Y(698)
h.body(B, head, inner="stucco:in", floor="wood", cap=0)
xs = ((163, 210), (251, 300), (343, 395))
ups = [w for a, b in ((258, 355), (392, 495), (535, 630)) for w in h.wins(xs, a, b)]
h.face(B, Y(660), H, ups)
for w in ups:
    h.win(w, B, 2, 2, -.12, "stone")
    f.surround("sash", w, .07, -.02, .02, False)
dots(h, [(146, 392), (229, 385), (321, 380), (417, 372), (146, 522), (229, 518), (321, 520), (417, 520)], r=5)
f.cornice("stone", 0, W, Y(218), Y(196), .14, ends=False)
h.prism("slate", h.slab(1.2, 6), H - .1, H + .85)
f.box("sash", 1.4, W - 1.0, H + .2, H + .65, -1.2, -1.17, (4,))
f.box("iron", X(438), X(444), 2.6, H - .4, 0, .07)
plaque = s.Point(X(320), Y(594)).buffer(.23, quad_segs=3)
f.relief("stone", plaque, 0, .04)
door = h.rect(149, 186, 702, 820)
win = [h.rect(a, b, 702, y1) for a, b, y1 in ((214, 252, 815), (257, 341, 785), (346, 385, 815))]
door2 = h.rect(412, 458, 700, 825)
h.face(Pk, 0, Y(660), win + [door, door2], .03)
h.door(door, Pk, "wood", 0, -.25, False, "wood")
h.door(door2, Pk, "wood", .45, -.5, True, "wood")
for w in win:
    h.shopwin(w, Pk, 1, "sash")
f.cornice(Pk, 0, W, Y(668), Y(655), .14, ends=False)
box(h, "sash", 218, 270, 673, 694, .03, .07)
h.sign("POLPO", X(220), X(268), Y(689), Y(678), .075, "iron", .18)
box(h, "lamp", 188, 201, 731, 765, .03, .07)
for a, b in ((155, 212), (248, 298), (340, 395)):
    green(h, a, b, Y(662), .06, .35)
box(h, "sash", 392, 432, 612, 634, 0, .04)
h.lamp(122, 570)
h.counter(1.8, 4.2, "wood", "wood", -1.9)
h.goods(1.7, 4.4, (1.6, 2.1), ("lamp", "sash", "green"), 6)
h.cafe(X(285), -.9)
h.lights(1.8, 4.6, 2.5, -1.0, 2)
h.chimneys(B, H)
h.save()
