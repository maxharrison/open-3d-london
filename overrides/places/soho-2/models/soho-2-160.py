from mine_h8 import *

G, D = "stucco:green", "stucco:dark"
h = Block("160", BASE | WARM | {G: (0x5f7a66, 0, .7), D: (0x26292b, 0, .7), "sash:g": (0x4f6455, 0, .6), "wood": (0x7a5434, 0, .7), "stone:pale": (0xaeb4ae, 0, .8)},
          [(35, 258, 628, 305)], 5.8)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = Y(420)
h.body(D, head)
door = R(h, 45, 106, 445, 628)
win = R(h, 114, 248, 435, 598)
h.face("sash:g", DEEP, head, [door, win])
h.door(door, "sash:g", "iron", .5, -.18, True, "sash:g")
h.shopwin(win, "sash:g", 2, "sash:g")
f.box("stone:pale", X(154), X(245), Y(590), Y(442), -.13, -.1)
h.face(G, head, H, [], .04)
f.box("sash:g", 0, W, Y(420), Y(400), .04, .12)
h.sign("WALK-IN", X(60), X(130), Y(370), Y(353), .06, "sash", .16)
h.sign("BACKRUB", X(57), X(225), Y(396), Y(372), .06, "iron", .18)
f.box("iron", X(232), X(246), Y(390), Y(368), .04, .15)
f.beam("iron", (X(228), H), (X(220), H + 1.6), .04, .04, -.2)
h.counter(.5, 2.2, "stone", "wood")
h.goods(.4, 3.4, (1.6,), ("sash", "wood"), 5)
h.lights(.4, 3.4, 2.5, -.8, 2)
roof_edge(h, G, H, D)
h.chimneys(D, H)
h.keep = ("stucco:green",)
h.save()
