from q_h2 import *

B, R, C = "brick", "brick:band", "stone"
h = Block("16", BASE | {"wood": (0x6a4428, 0, .7), B: (0xab9d72, 0, .9), R: (0x7e5844, 0, .9), C: (0xc2b89e, 0, .85), "sash:dark": (0x1d1f22, 0, .45),
                        "sash:pink": (0xd88a90, 0, .6), "sash:bronze": (0x6e5530, .2, .5), "sash:beige": (0xcfc3a8, 0, .7),
                        "stucco:in": (0xe4d8c0, 0, .9), "lamp": (0xffc868, 0, .4)},
          [(155, 1190, 1099, 150)])
D, P, Z, E, IN_ = "sash:dark", "sash:pink", "sash:bronze", "sash:beige", "stucco:in"
H = h.H
head_ = 4.6
h.body(B, head_, inner=IN_, floor="stone")
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = [(258, 345), (516, 586), (633, 706), (903, 1025)]
rows = [(255, 325), (400, 490), (578, 682), (752, 866)]
ws = [seg(h, a, b, y0, y1) for y0, y1 in rows for a, b in cols]
h.face(B, head_, H, ws)
for w in ws:
    win(h, w, B, 2, 2, sill=D)
    head(h, "brick:band", w, .28, .16)
for y0, y1 in rows:
    for y in (Y(y1) + .35, Y(y0) - .55):
        quad(f, R, 0, W, y, y + .12, .01)
f.box(C, 0, W, H - .95, H - .75, 0, .07, (4,))
for k in range(28):
    quad(f, C, (k + .35) * W / 28, (k + .65) * W / 28, H - .75, H - .3, .05)
f.cornice(C, 0, W, H - .3, H, .15, ends=False)
h.parapet(B, H)
for px in (437, 775, 1170):
    pipe(h, px, H - .9, head_)

# shops
g = lambda a, b, y0=.5, y1=3.0: s.box(X(a), y0, X(b), y1)
coco, cdoor = g(285, 432, .25), g(225, 270, .02)
flat1 = g(472, 512, .02)
aun = [g(532, 590, .55), g(598, 695, .02)]
aundoor = g(702, 762, .02)
flat2 = g(806, 862, .02)
snack = [g(882, 985, .02), g(995, 1170, .02)]
holes = [coco, cdoor, flat1, *aun, aundoor, flat2, *snack]
h.face(D, DEEP, head_, holes, .02)
f.box("sash", X(196), X(442), 0, .25, .02, .08, (0, 4))
for a, b in ((196, 222), (272, 284), (433, 445)):
    f.box("sash", X(a), X(b), 0, 3.1, .02, .08, (0, 4))
shop(h, coco, D, "sash", 4, True)
door(h, 225, 270, h.y0 - 3.0 / h.ky, "sash", "sash", glazed=True)
door(h, 472, 512, h.y0 - 3.0 / h.ky, D, D)
for w in aun:
    shop(h, w, D, Z, 2, True)
door(h, 702, 762, h.y0 - 3.0 / h.ky, Z, Z, glazed=True)
door(h, 806, 862, h.y0 - 3.0 / h.ky, D, D)
for w in snack:
    shop(h, w, D, D, 2, False)
for a, b in ((520, 532), (762, 772)):
    f.box(Z, X(a), X(b), 0, 3.1, .02, .1, (0, 4))
f.box(Z, X(520), X(598), 0, .55, .02, .08, (0, 4))
bx = board(h, P, 198, 428, 880, 935)
words(h, "COCO PLAYA", bx, D, .36)
bx = board(h, E, 515, 770, 873, 928)
words(h, "AUNTEA JENNY", bx, D, .34)
bx = board(h, D, 876, 1170, 868, 922)
words(h, "SNACKS & TOBACCO", bx, "sash", .3)
f.cornice(C, 0, W, head_ - .2, head_ + .05, .12, ends=False)
h.goods(X(290), X(428), (.8, 1.4, 2.0), ("sash:pink", "sash", "lamp"), 6)
h.counter(X(600), X(690), d=-1.9)
h.goods(X(890), X(1160), (.7, 1.3, 1.9), ("sash:pink", "sash", "sash:bronze"), 6)
h.lights(X(285), X(430), 2.8, -.9, 2)
h.lights(X(535), X(760), 2.8, -.9, 3)
h.lights(X(885), X(1165), 2.8, -.9, 3)
h.save()
