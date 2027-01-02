from h9_h9 import *
B, T, K = "brick", "brick:red", "sash:black"
h, head = start("188", {B: (0x8f7444, 0, .9), T: (0x87412f, 0, .9), K: (0x16171a, .1, .4), "blue": (0xa8c4c8, 0, .5), "red": (0xb02c28, 0, .5)},
                (170, 595, 870, 225), B, 735, 15.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
E = Y(340)
pairs = [(241, 281), (289, 328), (419, 457), (465, 503)]
ups = wins(h, pairs, 622, 694) + wins(h, pairs, 499, 565) + wins(h, pairs, 380, 440)
bays = [(213, 350), (395, 542)]
h.face(B, Y(697), E, ups + [h.rect(a, b, 360, 697) for a, b in bays])
for a, b in bays:
    h.face(T, Y(697), E, ups, .04, X(a), X(b))
for w in ups:
    h.win(w, T, 3, 2, -.14, None)
for a, b in bays:
    for py in (612, 489, 370):
        f.box("stone", X(a + 22), X(b - 14), Y(py + 8), Y(py), .04, .11, (4,))
    for py in (577, 453):
        f.box(T, X(a + 25), X(b - 22), Y(py + 20), Y(py), .04, .08, (4,))
        f.box(T, X(a), X(b), Y(py - 12), Y(py - 18), .04, .12, (4,))
f.cornice(T, 0, W, E, Y(318), .2, ends=False)
# The two gables.
h.face(B, E, Y(300), [])
for a, b in ((205, 345), (385, 535)):
    f.box(B, X(a), X(b), Y(300), H - .2, -.4, 0, (0,))
    f.box("stone", X(a) - .04, X(b) + .04, H - .2, H, -.45, .05)
    f.box(T, X(a), X(a + 22), Y(318), Y(262), 0, .08)
    f.box(T, X(b - 22), X(b), Y(318), Y(262), 0, .08)
    wa = h.rect(a + 40, b - 40, 265, 300)
    f.relief("glass", wa, .01, .01, "none")
    f.box("stone", wa.bounds[0] - .08, wa.bounds[2] + .08, wa.bounds[3], wa.bounds[3] + .12, 0, .07, (4,))
shop = [R(h, 198, 290, 752, 845), R(h, 342, 410, 752, 866), R(h, 470, 578, 750, 845)]
h.face(K, DEEP, Y(697), shop)
h.shopwin(shop[0], K, 1, K)
h.door(shop[1], K, K, 0, -.25, True, K)
f.box(K, X(374), X(378), 0, Y(752), -.25, -.17)
h.shopwin(shop[2], K, 1, K)
f.box("blue", X(210), X(278), Y(836), Y(785), -.13, -.11)
for a in (298, 438):
    f.box("sash", X(a), X(a + 22), Y(810), Y(784), 0, .03)
for a in (170, 292, 425, 578):
    f.box(K, X(a), X(a + 14), 0, Y(735), 0, .07, (0, 4))
f.box(K, 0, W, Y(732), Y(695), 0, .1)
h.sign("INAMO", X(465), X(550), Y(724), Y(702), .11, "sash", .19)
h.sign("RESTAURANT & BAR", X(205), X(315), Y(720), Y(710), .11, "sash", .14)
f.lathe("red", X(188), .13, [(.01, Y(724)), (.13, Y(713)), (.01, Y(702))], 8)
for a in (245, 375, 520):
    h.cafe(X(a), -1.2)
h.lights(.4, W - .4, head - .2, n=6)
h.chimneys(B, H)
h.save()
