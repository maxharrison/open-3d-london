from mine_h4 import *

B, IN, R, P, ST = "brick", "stucco:in", "sash:red", "stucco:pink", "stucco"
h = Block("78", BASE | {B: (0x8a6d47, 0, .9), "brick:red": (0x80503e, 0, .9), IN: (0xe8dcc2, 0, .8), R: (0xc32b22, 0, .5), P: (0xdbb0b4, 0, .8),
                        ST: (0xdedfdc, 0, .8), "sash:dark": (0x33383c, 0, .5), "wood": (0x7a5434, 0, .7)},
          [(135, 1030, 980, 192)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(752)
h.body(B, head, inner=IN, floor="wood")
xs = (210, 297, 383, 490, 580, 672, 771, 861, 953)
top = [h.rect(c - 21, c + 21, 297, 370) for c in xs]
mid = [h.rect(c - 21, c + 21, 434, 529) for c in xs]
low = [seg(h, c - 24, c + 24, 606, 732, .18) for c in xs]
h.face(B, head, H, low)
for w in top + mid:
    x0, y0, x1, y1 = w.bounds
    flat(h, "sash", x0, x1, y0, y1, .01)
    flat(h, "glass", x0 + .06, x1 - .06, y0 + .06, y1 - .06, .018)
    flat(h, "sash", x0, x1, (y0 + y1) / 2 - .025, (y0 + y1) / 2 + .025, .026)
for w in top:
    x0, y0, x1, _ = w.bounds
    flat(h, "sash", x0 - .07, x1 + .07, y0 - .11, y0, .02)
for w in mid:
    x0, y0, x1, y1 = w.bounds
    if 280 < (h.left + (x0 + x1) / 2 / h.kx) < 900:
        flat(h, "sash", (x0 + x1) / 2 - .09, (x0 + x1) / 2 + .09, y1, y1 + .4)
for w in low:
    lite(h, w, B, -.16, "sash:dark", up=True)
    x0, _, x1, y1 = w.bounds
    flat(h, "brick:red", x0 - .08, x1 + .08, y1 + .01, y1 + .2, .01)
for py, t, d in ((405, .12, .1), (522, .12, .1), (738, .14, .12)):
    h.band("sash" if py < 700 else "sash:dark", py, t, d)
for a, b in ((180, 703), (750, 806), (842, 898), (935, 993)):
    flat(h, "sash", X(a), X(b), Y(580), Y(537))
f.box(ST, 0, W, Y(235), Y(222), 0, .07, (4,))
f.cornice("sash", 0, W, Y(218), H, .3, ends=False)
h.parapet(B, H)
red = [s.box(X(233), .55, X(357), Y(813)), s.box(X(375), .05, X(448), Y(813)), s.box(X(485), .05, X(555), Y(813)), s.box(X(572), .55, X(716), Y(813))]
side = s.box(X(170), .05, X(217), Y(826))
dark = s.box(X(752), .05, X(801), Y(818))
pink = s.box(X(865), .55, X(950), Y(812))
pdoor = s.box(X(958), .05, X(996), Y(850))
h.face(ST, DEEP, head, red + [side, dark, pink, pdoor])
for i, w in enumerate(red):
    x0, y0, x1, y1 = w.bounds
    if i in (0, 3):
        h.shopwin(w, ST, 2, R)
        f.box(R, x0, x1, y1 - .75, y1 - .68, -.16, -.12, (4,))
    else:
        h.shopwin(w, ST, 2, R)
        f.box(R, x0, x1, .05, .7, -.16, -.12, (4,))
    f.box(R, x0 - .03, x1 + .03, Y(812), Y(783), 0, .06, (4,))
for txt, a, b in (("FLYING GOOSE", 236, 354), ("SRIRACHA", 378, 445)):
    word(h, txt, X(a), X(b), Y(807), Y(789), .065)
f.reveal(ST, side, -.5, 0)
f.relief(R, side, -.5, -.5, "none")
f.reveal(ST, dark, -.5, 0)
f.relief("iron", dark, -.5, -.5, "none")
for x0, x1 in ((135, 231), (730, 866)):
    f.box(ST, X(x0), X(x1), Y(772), Y(766), 0, .14, (4,))
    f.gable(ST, X(x0), X(x1), Y(766), .5, 0, .13)
    for a in (x0 + 5, x1 - 22):
        f.box(ST, X(a), X(a + 16), 0, Y(772), 0, .09, (4,))
for a in (360, 456, 560):
    flat(h, ST, X(a), X(a + 14), 0, Y(780), .04)
f.box(P, X(850), W, DEEP, Y(775), -.03, .01, (0, 4)) if False else None
f.relief(P, s.box(X(850), 0, W - .02, Y(772)).difference(s.union_all([pink, pdoor])), .02, .02, "none")
h.shopwin(pink, P, 2, P)
h.door(pdoor, P, P, .5, -.18, True, P)
f.box(P, X(848), W, Y(775), Y(762), 0, .09, (4,))
h.goods(X(240), X(710), (1.4,), (R, "wood", "sash"), 3)
h.goods(X(870), X(990), (1.4,), ("wood", P, "sash"), 2)
f.box(B, .1, .55, H - .35, 19.1, -2.5, -1.5, (0,))
f.box(B, W - .55, W - .1, H - .35, 19.2, -4.5, -2.5, (0,))
h.save()
