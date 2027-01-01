from block import *
W_, G, GR = "stucco", "brick:pebble", "sash:green"
h = Block("100", BASE | {W_: (0xe4e4e0, 0, .85), G: (0x777b72, 0, .95), GR: (0x1f7a3c, 0, .6), "red": (0xb42a2c, 0, .6),
                         "stone": (0xcac8c2, 0, .8), "wood": (0x8a5a38, 0, .7), "gold": (0xd0a040, .2, .5), "lamp": (0xffc060, 0, .4)},
          [(160, 462, 900, 55), (0, 771, 900, 55)])
H = h.H; head = h.Y(655)
h.body(W_, head, floor="wood")
h.use(1); h.face(W_, DEEP, H, [])
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
x4 = [(166, 212), (216, 250)]
rows = [(h.wins([(168, 211), (215, 250), (268, 408)], 580, 652)), h.wins([(170, 210), (214, 245), (263, 404)], 427, 500),
        h.wins([(170, 206), (212, 245), (260, 402)], 280, 347), h.wins([(258, 396)], 135, 187)]
rows[3] += h.wins([(180, 245)], 135, 190)
shop = [s.box(X(165), .25, X(250), Y(757)), s.box(X(277), .25, X(330), Y(755)), s.box(X(390), .25, X(440), Y(755))]
door = s.box(X(335), .05, X(385), Y(755))
ws = [w for r in rows for w in r]
h.face(W_, head, H, ws)
h.face(GR, DEEP, head, shop + [door])
for r in rows:
    for w in r:
        x0, y0, x1, y1 = w.bounds
        h.win(w, W_, 3 if x1 - x0 > 1.5 else 1, 1, -.12, None)
for a, b in ((590, 652),):
    for w in rows[0]:
        x0, y0, x1, y1 = w.bounds
        f.box("gold", x0 + .07, x1 - .07, y0 + .35, y1 - .07, -.13, -.11, (0, 1, 2, 3, 4))
# Pebble-dash pier and band.
h.face(G, Y(648), Y(182), [s.box(0, 0, X(410), Y(272))] , .02) if False else None
f.box(G, X(410), W, head + .5, Y(270), 0, .03, (4,))
f.box(G, X(190), W, Y(270), Y(195), 0, .04, (4,))
# The flat slab at the top.
f.box("stone", 0, W, Y(135), Y(122), 0, .1)
f.box("stone", 0, W, Y(100), H + .15, -.5, .15)
f.box("sash", X(285), X(360), Y(568), Y(545), 0, .03)
h.sign("OLD COMPTON ST", X(285), X(360), Y(563), Y(550), .04, "iron", .16) if False else None
f.box("stone", 0, W, Y(727), Y(655), 0, .11)
h.sign("ICCO", X(312), X(392), Y(708), Y(674), .112, GR, .2)
h.sign("ICCO", X(162), X(208), Y(712), Y(690), .112, GR, .2)
for a in (300, 360, 420):
    h.lamp(a, 652, "sash")
h.awning("red", 0, W - .02, Y(722), Y(738), .6, .34)
h.sign("THE PEOPLES PIZZERIA", X(228), X(420), Y(751) - .03, Y(751) + .17, .612, "sash", .16)
for w in shop:
    h.shopwin(w, GR, 2, GR)
    x0, y0, x1, y1 = w.bounds
    f.box(GR, x0, x1, 0, y0, -.12, .02)
h.door(door, GR, GR, .3, glazed=True, frame=GR, knob="stone")
f.box("stone", X(442), W, 0, Y(750), 0, .05, (4,))
h.counter(X(170), X(320), "stone", "red")
h.goods(X(170), X(430), (1.5, 1.9), ("sash", "gold", "red"), 8)
h.cafe(X(300), -.8); h.cafe(X(415), -1.0)
h.lights(X(170), X(430), 2.4, -.8, 4)
h.chimneys(G, H)
h.save()
