from shared_h5 import *
B, P, Y_ = "brick", "stucco:red", "brick:yellow"
h = Block("88", BASE | {"wood": (0x7a5a38, 0, .7), B: (0x66574c, 0, .9), Y_: (0x9c8660, 0, .9), P: (0xbc241c, 0, .45), "in": (0xe4ded2, 0, .9),
                        "green": (0x3f6436, 0, .8), "stone:grey": (0xa8a89a, 0, .8), "iron:dark": (0x35282a, .2, .5)}, [(173, 415, 694, 62)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
sh = Y(503)
h.body(B, Y(556) + .05, inner="in")
cols = ((217, 259), (306, 353))
low = [R(h, a, b, y0, y1) for y0, y1 in ((250, 331), (397, 499)) for a, b in cols]
top = [R(h, a, b, 118, 180) for a, b in cols]
split = Y(243)
h.face(B, sh, split, low)
h.face(Y_, split, H, top)
for w in low + top:
    wall = Y_ if w.bounds[1] > split else B
    h.win(w, wall, 2, 2, -.14)
    flat_arch(h, Y_, w, .3)
    x0, y0, x1, y1 = w.bounds
    for a in (x0 - .08, x1):
        f.relief("stone:grey", s.box(a, y0, a + .08, y1), .015, .015, "none")
h.parapet(Y_, H)
f.box("slate", 0, W, H + .07, H + .2, -.5, -.05, (0,))
g = lambda a, b, n=1: (R(h, a, b, 578, 668), n)
glass = [g(200, 234, 2), g(305, 343, 2), g(364, 395, 2)]
doors = [(s.box(X(243), .12, X(296), Y(578)), "iron:dark", .35, True)]
shopfront(h, P, sh, glass, doors, P, (Y(558), sh), P)
for a, b in ((176, 196), (236, 243), (297, 303), (346, 361), (397, 414)):
    pier(h, P, X(a), X(b), Y(558))
h.sign("DIESEL", X(185), X(320), Y(548), Y(511), .1, "sash", .22)
f.box(P, X(405), X(414), Y(545), Y(492), .1, .26)
for a, b in ((180, 220), (262, 300)):
    plants(h, X(a), X(b), Y(500), 3)
f.box("iron", X(363), X(373), Y(470), Y(458), 0, .05)
clothes(h, X(200), X(236), ("iron:dark", "stone:grey"), 4)
clothes(h, X(305), X(400), ("sash", "iron:dark", "stone:grey"), 8)
h.goods(.4, 5.0, (1.9, 2.25), ("stone:grey", "iron:dark", "sash"), 10)
h.table(1.2, -1.5)
h.lights(.4, 5.0, 2.45, -.8, 3, "sash")
h.chimneys(B, H)
h.save()
