from h9_h9 import *
B, K = "brick", "sash:black"
h, head = start("182", {B: (0x8a6e3c, 0, .9), K: (0x1b1c1e, 0, .5)}, (143, 373, 785, 198), B, 650)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
top = wins(h, [(191, 234), (281, 324)], 275, 333)
mid = wins(h, [(189, 231), (276, 321)], 385, 460)
low = wins(h, [(186, 228), (273, 317)], 513, 595)
h.face(B, Y(602), H, top + mid + low)
for w in top + mid + low:
    h.win(w, B, 3, 4, -.15, "stone:dark" if False else None, K)
    h.lintel(K, w, .06, .02, .02)
    x0, h0, x1, _ = w.bounds
    f.box(K, x0 - .06, x1 + .06, h0 - .08, h0, 0, .09, (4,))
    f.railing("iron", x0, x1, h0, h0 + .35, .1)
h.parapet(B, H)
shop = [R(h, 150, 180, 652, 785), R(h, 190, 248, 652, 785), R(h, 262, 335, 652, 750), R(h, 340, 355, 652, 785)]
h.face(K, DEEP, Y(602), shop)
h.door(shop[0], K, K, .35, frame=K)
h.door(shop[1], K, K, .4, -.25, True, K)
h.shopwin(shop[2], K, 1, K)
h.door(shop[3], K, K, frame=K)
f.box(K, 0, W, Y(648), Y(602), 0, .07)
f.box(K, 0, W, Y(602), Y(598), 0, .12)
House.sign(h, "STARSTRUCK", X(208), X(305), Y(639), Y(621), .075)
h.goods(X(255), X(345), (1.2, 1.8), ("wood", "stone", "sash"), 5)
h.counter(X(180), X(240))
h.lights(.3, W - .3, head - .2)
h.save()
