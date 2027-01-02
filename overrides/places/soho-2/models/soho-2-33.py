from q_h2 import *
B, O, D = "brick", "stucco:orange", "brick:dark"
h = blk("33", [(55, 377, 760, 190)], {B: (0x94774f, 0, .9), D: (0x6e4b35, 0, .9), O: (0xd9890f, 0, .6), "wood:grey": (0x4a4d4c, 0, .6), "wood:dark": (0x3a2412, 0, .7), "sash:blue": (0x26344f, 0, .7)}, 12.1)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(556)
h.body(B, head, inner="stucco:in", floor="wood")
wins = [px(h, a, b, c, d) for c, d in ((290, 375), (448, 545)) for a, b in ((133, 181), (256, 309))]
h.face(B, head, H, wins)
for w in wins:
    h.win(w, B, 1, 2, -.14, "iron")
    h.lintel(D, w, .24, .025, .08)
h.parapet(B, H, "iron")
f.box("iron", X(344), X(350), Y(530), Y(215), .02, .11, (4,))
f.box("iron", X(335), X(359), Y(215), Y(197), 0, .14)
for y in (330, 450):
    f.box("iron", X(342), X(352), Y(y + 4), Y(y), 0, .13)
# shop
door, fan = door_box(h, 80, 124, 645), px(h, 80, 124, 627, 639)
win, d2 = px(h, 157, 272, 630, 740), px(h, 292, 347, 630, 745)
h.face(O, DEEP, head, [door, fan, win, d2])
h.door(door, O, "wood:grey", 0, -.15, False, "wood:grey")
h.win(fan, O, 1, 1, -.1, None, "iron")
h.shopwin(win, O, 1, "wood:dark")
h.shopwin(d2, O, 1, "wood:dark")
for a, b in ((157, 272), (295, 343)):
    f.relief("sash", px(h, a + 5, b - 5, 684, 736), -.13, -.13, "none")
    board(h, "wood:dark", a, b, 740, 765, .03)
for a, b in ((55, 78), (128, 153), (276, 290), (351, 376)):
    board(h, O, a, b, 627, 760, .07)
for a, b in ((55, 82), (349, 376)):
    board(h, O, a, b, 552, 625, .13)
board(h, "wood:dark", 82, 349, 622, 628, .09)
board(h, O, 84, 347, 578, 612, .06)
word(h, "THE BREAKFAST CLUB", 92, 320, 584, 607, .06, "wood:dark", .16)
h.awning("sash:blue", X(60), X(368), Y(557), Y(572), .45, .1)
interior(h, X(157), X(347), 2, ("sash", "wood", "iron"))
h.save()
