from mine_h8 import *

St, F, K, Rd, Yl = "stone:tan", "sash:frame", "stucco:black", "sash:red", "sash:yellow"
h = Block("180", BASE | WARM | {St: (0xb3a891, 0, .8), F: (0x33373b, .2, .5), K: (0x17181a, 0, .5), Rd: (0x9c2c24, 0, .6), Yl: (0xe0b820, 0, .6), "wood": (0x6e4428, 0, .7), "in": (0xd8c090, 0, .9)},
          [(198, 1640, 1030, 110)], 18.1)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = Y(842)
h.body(St, head, floor="wood")
a, b, top, bot = X(250), X(1628), Y(190), Y(795)
grid = s.box(a, bot, b, top)
h.face(St, head, H, [grid])
f.reveal(St, grid, -.14, 0)
rows = ((200, 310), (372, 465), (530, 615), (685, 785))
edges = [190] + [p for r in rows for p in r] + [795]
for k in range(0, len(edges), 2):
    f.relief(F, s.box(a, Y(edges[k + 1]), b, Y(edges[k])), -.14, -.1, "none")
    f.box(F, a, b, Y(edges[k + 1]) - .05, Y(edges[k + 1]) + .02, -.12, -.06, (0, 2, 4))
for y0, y1 in rows:
    f.relief("glass", s.box(a, Y(y1), b, Y(y0)), -.14, -.14, "none")
    t = Y(y0) - (Y(y0) - Y(y1)) * .25
    f.box(F, a, b, t - .025, t + .025, -.14, -.1, (0, 2, 4))
for k in range(24):
    c = a + k * (b - a) / 23
    f.box(F, c - .045, c + .045, bot, top, -.14, .02, (0, 1, 4))
for k in range(1, 28):
    c = k * W / 28
    f.box("stone", c - .01, c + .01, top + .05, H - .05, 0, .01, (0, 1, 2, 3, 4) if False else (0, 1, 4))
# Ground floor.
bar = [R(h, 225, 470, 895, 1000), R(h, 490, 612, 880, 1030), R(h, 625, 745, 895, 1000)]
ent = R(h, 775, 940, 885, 1030)
leto = R(h, 980, 1275, 870, 962)
ld = R(h, 1292, 1352, 915, 1030)
leto2 = R(h, 1378, 1625, 870, 975)
h.face(K, DEEP, head, bar + [ent] + [leto, ld, leto2], .02)
h.shopwin(bar[0], K, 3, "iron")
h.door(bar[1], K, "iron", .4, -.25, True, "iron")
h.shopwin(bar[2], K, 2, "iron")
h.door(ent, K, "iron", 0, -.4, True, "iron")
h.shopwin(leto, K, 3, "sash")
h.door(ld, K, "sash", .4, -.2, True)
h.shopwin(leto2, K, 3, "iron")
f.box("stone", X(958), X(1290), 0, head, .02, .03) if False else None
for x0, x1 in ((958, 980), (1275, 1292), (1352, 1378)):
    f.box("sash", X(x0), X(x1), 0, Y(868), .02, .07, (0, 4))
f.box(Rd, X(958), X(1290), 0, Y(962), .02, .09, (0, 4))
for x0, x1 in ((958, 1288), (1302, 1640)):
    h.awning(Yl, X(x0), min(W - .02, X(x1)), Y(846), Y(866), .5, .14)
f.box(K, X(1285), X(1360), Y(912), Y(889), .02, .08)
h.sign("L'ETO", X(1295), X(1352), Y(908), Y(893), .1, "sash", .17)
h.sign("KANPAI CLASSIC", X(520), X(615), Y(868), Y(854), .06, "lamp", .15)
h.sign("151", X(818), X(848), Y(875), Y(856), .06, "sash", .15)
h.sign("WARDOUR STREET", X(854), X(935), Y(870), Y(859), .06, "sash", .15)
f.box("stone", 0, W, head, head + .15, 0, .12)
for x in (X(1050), X(1180), X(1450), X(1560)):
    h.cafe(x, -1.0)
h.counter(X(990), X(1140), "stone", "wood")
h.lights(X(1000), X(1600), 2.7, -1.2, 6)
h.lights(X(260), X(720), 2.7, -1.2, 3)
roof_edge(h, St, H)
h.keep = ("sash:red",)
h.save()
