from rich_r2 import *

B, T, C, IN = "brick", "brick:dark", "stone", "stucco:in"
h = Rich("180", {B: (0x854b35, 0, .9), T: (0x6b3a2a, 0, .9), C: (0x807d66, 0, .85), IN: (0xe4d8c0, 0, .8), "sash": (0xe2dfd8, 0, .6), "teal": (0x44717c, 0, .6),
                 "stucco:board": (0x5a5d63, 0, .7), "gold": (0xd2b062, 0, .5), "wood": (0x7d5836, 0, .7), "dark": (0x22242a, 0, .5)},
         [(300, 1400, 1172, 345)], 18.5, alias={"iron": "dark", "stucco:in": "sash"})
h.slim = True
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
x = lambda *q: tuple(X(p) for p in q)
head = Y(978)
h.body(B, head, inner=IN, floor="wood", cap=0)
h.back(head, IN)
h.mansard(21.1, 1.2)
R1, R2, R3, R4 = ((Y(b), Y(a)) for a, b in ((872, 966), (718, 812), (560, 658), (405, 487)))
COLS = [(352, 392), (430, 469), (735, 776), (812, 853), (893, 934), (1215, 1257), (1298, 1340)]
BAYS = [(528, 678), (993, 1150)]
GAB = [588, 1085]
PIERS = [(301, 325), (482, 508), (680, 706), (965, 990), (1175, 1200), (1377, 1399)]
sq = [h.column(X(a), X(b), (R1, R2, R3), B, -.18, 1) for a, b in COLS]
ar = [seg(X(a), X(b), *R4, .25) for a, b in COLS]
tri = [(c + a, c + b) for c in GAB for a, b in ((-57, -32), (-16, 24), (40, 66))]
t4 = [s.box(X(a), *[R4[0]], X(b), R4[1]) for a, b in tri]
h.face(B, head, H, sq)
for q in ar + t4:
    x0, y0, x1, _ = q.bounds
    h.flat(f, q, 1, 2, .015)
    f.box(T, x0 - .08, x1 + .08, y0 - .12, y0, 0, .1, (1, 3, 4, 5))
for a, b in BAYS:
    h.bay(B, *x(a, b), .26, .75, head, Y(548), [R1, R2, R3], 1, m=.35)
    for y in (832, 677):
        h.ring(T, *x(a, b), .26, .75, Y(y) - .1, Y(y) + .1, .08, True)
for a, b in PIERS:
    a, b = x(a, b)
    h.post(B, a, b, head, Y(375), .16)
    f.box(T, a - .06, b + .06, Y(582), Y(552), .12, .27, (4,))
for (_, a), (b, _) in zip(PIERS, PIERS[1:]):
    a, b = x(a, b)
    for y in (850, 815, 690, 664):
        h.lip(T, a, b, Y(y) - .06, Y(y) + .06, .08)
for a, b in COLS:
    f.relief(T, s.box(X(a + 2), Y(842), X(b - 2), Y(826)), .02, .02, "none")
    f.relief(T, s.box(X((a + b) / 2) - .12, R4[1] - .03, X((a + b) / 2) + .12, R4[1] + .5), .07, .07, "none")
# The frieze of leaves, its cornice and the upper cornice.
h.bar(T, 0, W, Y(550), Y(540), .12)
for k in range(22):
    c = (k + .5) * W / 22
    f.relief(T, s.Polygon([(c - .26, Y(520)), (c, Y(520) - .26), (c + .26, Y(520)), (c, Y(520) + .26)]), .04, .04, "none")
f.cornice(T, 0, W, Y(503), Y(482), .34)
f.cornice(T, 0, W, Y(372), Y(345), .3)
# Two shaped gables.
side = [(128, 345), (128, 312), (110, 290), (110, 205), (90, 195), (88, 213), (62, 190), (42, 155), (34, 122), (43, 117), (40, 70), (24, 45), (0, 35)]
for c in GAB:
    c += 4
    shape = s.Polygon([(X(c - a), Y(b)) for a, b in side] + [(X(c + a), Y(b)) for a, b in side[-2::-1]])
    win = [s.box(X(c + a), Y(320), X(c + b), Y(q)) for a, b, q in ((-61, -36, 265), (-20, 20, 248), (37, 63, 265))]
    f.relief(B, shape, -.5, .02)
    g = Front(h.m, f.b - f.out * .5, f.a - f.out * .5, inside=f.a + f.out * 5)
    g.relief(B, s.affinity.scale(shape, -1, 1, origin=(W / 2, 0)), 0, 0, "none")
    for q in win:
        h.flat(f, q, 1, 2, .035)
    f.box(T, *x(c - 110, c + 110), Y(330), Y(322), 0, .12, (4,))
    f.box(T, *x(c - 110, c + 110), Y(245), Y(238), 0, .1, (4,))
    f.gable(T, *x(c - 32, c + 32), Y(190), Y(150) - Y(190), 0, .16)
    f.box(T, *x(c - 20, c + 20), Y(220), Y(192), 0, .1, (4,))
    f.gable(T, *x(c - 42, c + 42), Y(80), Y(45) - Y(80), 0, .14, True)
    f.box(T, *x(c - 38, c + 38), Y(122), Y(114), 0, .12, (4,))
    for q in (-100, 100):
        f.box(T, *x(c + q - 13, c + q + 13), Y(207), Y(195), -.5, .1)
    # The roof behind the gable.
    f.gable("slate", *x(c - 90, c + 90), H, Y(165) - H, -5, -.5)
h.dorm(*x(803, 878), H - .1, Y(238), B, 1, d1=-.02, head="gable", rise=1.1, over=.1, low=.3)
for a, b in ((745, 792), (890, 935), (362, 410), (1290, 1343)):
    h.dorm(*x(a, b), H - .1, Y(302), "sash", 1, d1=-.35, head="none", rows=1, m=.12)
# Ground floor.
h.ends("stucco:board", head)
G = "stucco:board"
BD = (Y(1044), Y(990))
h.zone(0, X(505), "teal", head, [x(342, 397), x(441, 492)], [(*x(401, 437), "teal", True, .4)], wt=Y(1048), stall=.75, board=(*BD, "teal"), word="GUANGHWA", ink="gold", lh=.46, frame="teal", cols=1)
h.zone(X(505), X(703), "sash", head, [x(520, 578), x(626, 684)], [(*x(582, 621), "dark", True, .4)], wt=Y(1058), stall=.8, board=(*BD, "sash"), word="SHIBUYA SOHO", ink="dark", lh=.42, frame="sash", cols=1)
h.zone(X(703), X(757), G, head, doors=[(*x(712, 750), "teal", True, .4)], wt=Y(1062), board=(Y(1058), Y(993), "sash"), word="HEFAURE", ink="dark", lh=.2)
arch = f.opening(X(826), X(862) - X(826), .04, Y(1027), True, 6)
f.relief(C, s.box(X(757), DEEP, X(898), head).difference(arch), 0, 0, "none")
f.reveal(C, arch, -.25, 0)
f.relief("dark", arch, -.25, -.25, "none")
for a, b in ((797, 822), (830, 855)):
    for lo, hi in ((.25, 1.0), (1.15, 2.1)):
        f.box("dark", *x(a, b), lo, hi, -.25, -.2, (4, 0))
f.relief(C, arch.buffer(.2, join_style="mitre").difference(arch).intersection(s.box(0, 2, W, 9)), 0, .1, "all")
for a, b in ((762, 782), (870, 890)):
    h.post(C, *x(a, b), 0, Y(1002), .12, C)
h.bar(C, *x(757, 898), Y(1002), Y(985), .2)
f.gable(C, *x(760, 895), Y(985), .75, 0, .26)
h.zone(X(898), X(958), "sash", head, [x(902, 954)], wt=Y(1070), stall=.9, board=(Y(1066), Y(995), "sash"), word="YI|FANG", ink="dark", lh=.4, cols=1)
h.zone(X(958), X(1172), G, head, [x(983, 1100)], [(*x(1106, 1150), G, True, .4)], wt=Y(1065), stall=.8, board=(Y(1032), Y(992), G), word="MEET FRESH", lh=.5, frame=G, riser=G)
h.zone(X(1172), W, G, head, [x(1184, 1342)], [(*x(1346, 1378), "dark", True, .4)], wt=Y(1065), stall=.8, board=(Y(1032), Y(992), G), frame=G, riser=G, cols=3)
for a, b, m in ((301, 322, "teal"), (487, 504, "teal"), (507, 517, "sash"), (688, 702, "sash"), (960, 980, G), (1155, 1178, G), (1378, 1398, G)):
    h.post(m, *x(a, b), 0, head, .1)
for a, b, m in ((0, 505, "teal"), (505, 703, "sash"), (703, 757, G), (898, 958, "sash"), (958, 1400, G)):
    h.bar(m, X(a) if a else 0, X(b), head - .12, head + .1, .15)
h.goods(.8, 4.5, (1.1, 1.8), ("gold", "teal", "sash", "wood"), 7)
h.counter(5.5, 8.8, "sash", "wood")
for c in (17.6,):
    h.cafe(c, -.9)
h.stacks(21.1)
h.save()
