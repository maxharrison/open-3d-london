from block import *
B, R, G, IN = "brick", "brick:red", "stucco", "stucco:in"
H = 14.4
h = Block("45", BASE | {B: (0x7c6a4a, 0, .9), R: (0x8a4a3a, 0, .9), G: (0x74777b, 0, .85), IN: (0xcfc4ac, 0, .8), "wood": (0x5a2e20, 0, .6)},
          [(82, 418, 575, 575 - 50 * H)], H)
h.j["roofs"] = [h.j["roofs"][0], {"from_front": 2.0, "to": 11.8, "height": 15.2}]
head = 4.4
h.body(B, head, inner=IN)
f, X, Y, W = h.f, h.X, h.Y, h.W

def pointed(a, b, spring, top, y0=.12):
    x0, x1 = X(a), X(b); c = (x0 + x1) / 2; s0, t = Y(spring), Y(top)
    return s.Polygon([(x0, y0), (x1, y0), (x1, s0), (x1 - (x1 - x0) * .14, s0 + (t - s0) * .6), (c, t), (x0 + (x1 - x0) * .14, s0 + (t - s0) * .6), (x0, s0)])

def seg(a, b, sill, top, rise=.18):
    x0, x1 = X(a), X(b); t = Y(top)
    xs = np.linspace(x1, x0, 5)
    return s.Polygon([(x0, Y(sill)), (x1, Y(sill)), *[(x, t - rise * (2 * (x - x0) / (x1 - x0) - 1) ** 2) for x in xs]])

doors = [pointed(95, 137, 458, 425), pointed(162, 206, 458, 425)]
low = [seg(256, 303, 510, 420), seg(331, 378, 510, 420)]
ups = [seg(a, b, sill, top) for sill, top in ((348, 250), (187, 103)) for a, b in ((205, 251), (264, 311), (324, 372))]
third = [h.rect(a, b, -45, 16) for a, b in ((220, 258), (270, 305), (318, 355))]
h.face(B, head, H, ups + third)
h.face(G, DEEP, head, doors + low, .02)
for w in ups:
    h.win(w, B, 1, 2, -.14, None)
for w in third:
    h.win(w, B, 2, 2, -.14, "stone")
for row in (ups[:3], ups[3:]):
    for w in row:
        x0, y0, x1, y1 = w.bounds
        ring = w.buffer(.24, join_style="mitre").difference(w).intersection(s.box(x0 - .16, y1 - .25, x1 + .16, y1 + .5))
        f.relief(R, ring, .005, .04, "none")
    f.box(G, row[0].bounds[0] - .15, row[2].bounds[2] + .15, row[0].bounds[1] - .16, row[0].bounds[1], 0, .1)
    for a, b in zip(row, row[1:]):
        f.box(R, a.bounds[2] + .02, b.bounds[0] - .02, a.bounds[1], a.bounds[3] - .18, 0, .03)
f.box(R, 0, W, Y(280), Y(272), 0, .015)
f.box(G, 0, W, head - .06, head + .1, 0, .09)
for d in doors:
    f.relief("stone:grey" if False else G, d.buffer(.14, join_style="mitre", mitre_limit=2).difference(d).intersection(s.box(0, .1, W, head)), .02, .1)
    x0, _, x1, y1 = d.bounds
    f.reveal(G, d, -.25, .02)
    f.relief("wood", d, -.25, -.25, "none")
    f.relief("sash", d.difference(d.buffer(-.05)).difference(s.box(x0, 0, x1, .25)), -.25, -.2, "none")
    f.box("iron", (x0 + x1) / 2 - .01, (x0 + x1) / 2 + .01, .15, Y(458), -.25, -.23)
    f.box("sash", x1 - .2, x1 - .14, 1.1, 1.18, -.25, -.2)
    f.box("stone", x0 - .05, x1 + .05, -.1, .12, -.25, .12)
for w in low:
    h.win(w, G, 1, 2, -.16, "stone")
    f.relief(G, w.buffer(.09, join_style="mitre").difference(w), .02, .07, "none")
f.box("iron", X(216), X(243), Y(488), Y(458), .02, .05)
f.box("sash", X(225), X(237), Y(509), Y(490), .02, .04)
for a, b in ((262, 298), (338, 372)):
    f.box("glass", X(a), X(b), .02, .4, .02, .03)
    f.box(G, X(a) - .05, X(b) + .05, .4, .48, .02, .08)
f.railing("iron", X(240), X(418), 0, 1.15, .11, .14)
for a in (140, 408):
    f.box("iron", X(a) - .04, X(a) + .04, .1, H - .3, .03, .11)
h.parapet(B, H)
f.cornice(B, 0, W, H - .3, H - .02, .12, ends=False)
h.save()
