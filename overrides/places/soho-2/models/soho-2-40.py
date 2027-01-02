from q_h2 import *
B, P, K, C = "brick", "stucco", "iron:black", "stone:cornice"
h = blk("40", [(138, 700, 862, 175), (145, 615, 880, 130)], {B: (0x8c7048, 0, .9), P: (0xe6e5e0, 0, .8), K: (0x202224, .2, .6), C: (0x8f8b86, 0, .8)}, 15.3)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
# one set of levels for both fronts, read on the first
rows = [(Y(b), Y(a)) for a, b in ((305, 383), (455, 532), (598, 678))]
bands = [(Y(b), Y(a)) for a, b in ((276, 290), (422, 445), (568, 590))]
cor, capl, head = Y(255), Y(685), Y(690)
fas = (Y(733), Y(688))
h.body(B, head, inner="stucco:in", floor="wood")

def upper(bays):
    f, X, W = h.f, h.X, h.W
    wins = [(s.box(X(a), y0, X(b), y1), n) for y0, y1 in rows for a, b, n in bays]
    h.face(B, head, H, [w for w, _ in wins])
    for w, n in wins:
        h.win(w, B, n, 2, -.18, None)
    for y0, y1 in bands:
        f.box(P, 0, W, y0, y1, 0, .07, (3, 4, 5))
    f.box(C, 0, W, cor, H - .35, 0, .06)
    f.cornice(C, 0, W, H - .35, H, .15, ends=False)
    pass

def shop(cols, wins, doors):
    f, X, W = h.f, h.X, h.W
    ws = [s.box(X(a), y0, X(b), Y(745)) for a, b, y0 in wins]
    ds = [s.box(X(a), .05, X(b), Y(745)) for a, b in doors]
    h.face(P, DEEP, head, ws + ds)
    for w in ws:
        h.shopwin(w, P, 1, K)
    for d in ds:
        h.win(d, P, 2 if d.bounds[2] - d.bounds[0] > .9 else 1, 1, -.2, None, K, False, "clear")
        f.box(P, d.bounds[0] + .06, d.bounds[2] - .06, .05, .75, -.2, -.16, (0, 3, 4, 5))
    for a, b in cols:
        x0, x1 = max(X(a), 0), min(X(b), W)
        f.box(P, x0, x1, 0, fas[0], 0, .08)
        if x1 - x0 > .6 or x0 < .05 or x1 > W - .05:
            f.box(P, x0, x1, fas[0], capl, .08, .15, (0, 4))
    f.box(P, 0, W, fas[0], fas[1], 0, .08)
    f.cornice(P, 0, W, fas[1], capl + .06, .14, ends=False)

def name(a, b):
    shape = letters.text("STUDIO NICHOLSON", h.X(a), h.X(b), Y(716), Y(716) + .24, .17)
    h.f.relief(K, shape.simplify(.018), .17, .17, "none")

upper(((173, 329, 4), (379, 546, 4), (598, 663, 2)))
shop(((138, 185), (240, 265), (298, 318), (378, 402), (488, 508), (592, 620), (676, 700)),
     ((190, 238, Y(812)), (321, 376, Y(812)), (405, 486, Y(812)), (625, 672, Y(812))), ((268, 296), (510, 566)))
word(h, "STUDIO NICHOLSON", 205, 325, 699, 712, .08, K, .14) if False else None
h.f.box(P, h.X(190), h.X(335), Y(722), Y(694), .08, .155, (4,))
name(194, 331)
h.f.box("sash", h.X(332), h.X(340), Y(722), Y(675), .08, .15)
h.use(1)
upper(((195, 325, 4), (385, 545, 4)))
shop(((145, 190), (250, 300), (326, 350), (532, 612)), ((196, 246, .75), (303, 324, .75), (355, 526, .75)), ())
h.f.box(P, h.X(370), h.X(513), Y(722), Y(694), .08, .155, (4,))
name(374, 509)
h.f.box("iron", h.X(357), h.X(364), head, H - .35, .02, .12, (4,))
h.f.box("iron", h.X(195), h.X(245), .3, .65, 0, .02)
h.save()
