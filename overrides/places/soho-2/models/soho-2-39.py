from q_h2 import *
B, P, K, G = "brick:red", "stucco", "iron:black", "sash:green"
h = blk("39", [(213, 955, 950, 340)], {B: (0x86452f, 0, .9), P: (0xe2e1dc, 0, .8), K: (0x222426, .2, .6), G: (0x1f4a38, 0, .7)}, (950 - 340) * 16.2 / 760)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(682)
h.body(B, head, inner="stucco:in", floor="wood")
bays = ((268, 456), (506, 692), (749, 936))
wins = [px(h, a, b, c, d) for c, d in ((408, 508), (570, 680)) for a, b in bays]
h.face(B, head, H, wins)
for w in wins:
    h.win(w, B, 4, 2, -.18, None)
for a, b in bays:
    board(h, P, a - 4, b + 4, 538, 564, .05)
    board(h, P, a - 4, b + 4, 396, 408, .03)
board(h, P, 213, 955, 365, 396, .06)
board(h, P, 213, 955, 340, 365, .15)
for a, b in ((213, 268), (456, 506), (692, 749), (936, 955)):
    board(h, B, a, b, 396, 682, .05)
    board(h, P, a, b, 368, 396, .11)
# attic: a raised middle between brick piers
for (a, b), top in zip(bays, (270, 250, 270)):
    h.prism(P, h.slab(.5, 2.5).intersection(s.box(-99, -99, 99, 99)) if False else h.slab(.45, .5), H - .3, H - .25)
    o = px(h, a, b, top, 338)
    f.box(P, X(a), X(b), H, Y(top - 8), -.9, -.4)
    f.relief("glass", o, -.38, -.38, "none")
    for k in range(5):
        c = a + k * (b - a - 3) / 4
        board(h, "sash", c, c + 3, top, 338, -.35, -.39)
    board(h, P, a - 4, b + 4, top - 16, top - 6, -.28, -.9)
for a, b, top in ((213, 268, 265), (458, 502, 195), (694, 745, 195), (930, 955, 265)):
    board(h, B, a, b, top, 340, -.1, -.9)
board(h, "iron", 506, 690, 205, 209, -.35, -.38) if False else None
# ground floor
holes = [door_box(h, 238, 288, 752), door_box(h, 300, 348, 756), px(h, 358, 466, 756, 900), px(h, 500, 718, 756, 905),
         door_box(h, 754, 792, 775), door_box(h, 848, 930, 790)]
h.face(K, DEEP, head, holes)
f.reveal(K, holes[0], -.6, 0)
f.relief(K, holes[0], -.6, -.6, "none")
h.door(holes[1], K, K, .3, -.25, True, K)
h.shopwin(holes[2], K, 2, K)
h.shopwin(holes[3], K, 4, K)
h.door(holes[4], K, K, 0, -.2, True, K)
h.door(holes[5], K, "wood", .35, -.5, False, K)
for a, b in ((358, 466), (500, 718)):
    board(h, K, a, b, 878, 912, .04)
board(h, K, 213, 955, 680, 694, .13)
word(h, "8-12 MIZNON", 258, 372, 701, 724, .01)
for a, b in ((213, 486), (532, 766)):
    h.awning(G, X(a), X(b), Y(728), Y(738), .6, .28)
    word(h, "MIZNON", (a + b) / 2 - 45, (a + b) / 2 + 45, 739, 750, .61) if False else None
    h.sign("MIZNON", X((a + b) / 2 - 45), X((a + b) / 2 + 45), Y(738) - .25, Y(738) - .04, .6)
interior(h, X(360), X(715), 0, ("sash", "wood", "iron"))
h.save()
