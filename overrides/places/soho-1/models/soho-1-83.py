from mine_h4 import *

B, IN, K = "brick", "stucco:in", "sash:black"
h = Block("83", BASE | {B: (0x87493a, 0, .9), "brick:red": (0x93503c, 0, .9), IN: (0xe8e0cc, 0, .8), K: (0x17191a, 0, .5), "green": (0x38c440, 0, .5),
                        "wood": (0x7a5434, 0, .7), "red": (0xb8302a, 0, .6), "gold": (0xd8b040, .2, .5), "lamp": (0xffe0a0, 0, .4)},
          [(160, 462, 792, 172)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(600)
h.body(B, head, inner=IN, floor="stone")
xs = [(190, 245), (281, 339), (376, 436)]
top = rects(h, xs, 218, 289)
mid = [seg(h, a, b, 330, 425) for a, b in xs]
low = [seg(h, a, b, 472, 584) for a, b in xs]
h.face(B, head, H, top + mid + low)
for w in top + mid + low:
    h.win(w, B, 3, 2, -.1, "sash")
    trim(f, "sash", w, .08)
    x0, _, x1, y1 = w.bounds
    f.box("brick:red", x0 - .1, x1 + .1, y1 + .09, y1 + .27, 0, .02, (4,))
f.cornice(K, 0, W, Y(188), H, .16, ends=False)
h.parapet(B, H, "slate")
opening = s.box(X(170), .05, X(394), Y(660))
door = s.box(X(406), .05, X(452), Y(660))
h.face(K, DEEP, head, [opening, door])
x0, y0, x1, y1 = opening.bounds
f.reveal(K, opening, -.35, 0)
h.door(door, K, K, 0, -.18, False, K, "sash")
f.box(K, 0, W, Y(636), head, 0, .09, (4,))
h.sign("GRABO", X(232), X(315), Y(630), Y(608), .098, "green", .18)
f.box(K, 0, W, Y(658), Y(639), 0, .05, (4,))
h.sign("56", X(415), X(443), Y(674), Y(660), .012) if False else h.sign("56", X(415), X(443), Y(672), Y(656), .06)
for px in (215, 300, 385):
    h.lamp(px, 600, "sash")
shop(h, (.35, 4.6), ("red", "gold", "green", "sash", "wood"), (.7, 1.4, 2.1))
for c in (2.2,):
    f.box("wood", c - .25, c + .25, .04, 1.2, -1.7, -1.3, (0,))
    for i, n in enumerate(("red", "gold", "green")):
        f.box(n, c - .22 + i * .15, c - .1 + i * .15, 1.2, 1.45, -1.55, -1.45, (0,))
for c, n in ((X(352), "iron"), (X(176), "sash")):
    f.box(n, c - .18, c + .18, .05, 1.35, -.02, .12)
    for k in range(2):
        f.box("red" if k % 2 else "gold", c - .15, c + .15, .45 + k * .3, .65 + k * .3, .12, .14, (0, 1, 3, 4, 5))
h.save()
