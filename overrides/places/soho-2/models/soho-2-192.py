from h9_h9 import *
B, T, P, K = "brick", "brick:red", "stucco", "sash:black"
h, head = start("192", {B: (0x7e5a3e, 0, .9), T: (0x8c412f, 0, .9), "brick:dark": (0x4a342c, 0, .9), P: (0xe6e4de, 0, .8),
                        K: (0x17181b, 0, .5), "red": (0xd983a8, 0, .6)}, (143, 543, 925, 270), B, 725)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
xs = [(182, 226), (260, 306), (339, 386), (421, 468)]
top = wins(h, xs, 364, 445)
mid = wins(h, [(183, 229), (261, 308), (341, 389), (424, 473)], 486, 578)
low = wins(h, [(186, 231), (265, 311), (345, 393), (429, 477)], 620, 714, .14)
h.face(B, Y(718), H, top + mid + low)
for w in top + mid + low:
    h.win(w, B, 2, 2, -.12, "stone", "sash")
arches(h, T, low, .2)
for w in top + mid:
    f.box(T, w.bounds[0] - .1, w.bounds[2] + .1, w.bounds[3], w.bounds[3] + .2, 0, .02, (0, 1, 3, 4, 5))
f.box("brick:dark", 0, W, Y(345), Y(318), 0, .04, (4,))
f.cornice("brick:dark", 0, W, Y(302), H, .2, ends=False)
h.parapet("brick:dark", H, "brick:dark")
f.box("iron", X(146), X(152), Y(718), Y(345), 0, .1)
flat = R(h, 152, 194, 782, 924)
w1, w2 = R(h, 220, 302, 786, 884), R(h, 322, 405, 786, 884)
door = R(h, 449, 507, 779, 920)
h.face(K, DEEP, Y(718), [flat], 0, 0, X(198))
h.face(P, DEEP, Y(718), [w1, w2, door], .02, X(198), W - .02)
h.door(flat, K, K, 0, -.2, frame=K)
h.shopwin(w1, P, 1, P)
h.shopwin(w2, P, 1, P)
h.door(door, P, "red", .7, -.18, True, "red")
f.box(P, X(200), X(537), Y(770), Y(730), .02, .1)
h.sign("THE HUMMINGBIRD BAKERY", X(232), X(508), Y(762), Y(740), .105, "iron", .13)
f.cornice(P, X(198), W, Y(728), Y(716), .14, ends=False)
for a in (200, 306, 420, 515):
    f.box(P, X(a), X(a + 12), 0, Y(770), .02, .09, (0, 4))
for a, b in ((218, 302), (322, 405)):
    f.box(P, X(a), X(b), Y(918), Y(892), .02, .05, (4,))
h.sign("118&120", X(152), X(194), Y(768), Y(752), .005, "sash", .14)
h.goods(X(220), X(420), (1.3, 1.8), ("red", "sash", "wood"), 3)
for a in (260, 365):
    f.box("sash", X(a - 25), X(a + 25), .04, .75, -.7, -.3, (0,))
    for k in (-.3, .1):
        f.box("red", X(a) + k, X(a) + k + .22, .75, 1.0, -.62, -.4, (0, 2, 3, 5))
h.keep = ("brick:dark",)
h.chimneys(B, H)
h.save()
