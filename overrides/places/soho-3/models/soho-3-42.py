from util_h3 import *

B, R, D, S, G = "brick", "brick:red", "sash:dark", "stucco", "gold"
h = Block("42", BASE | {B: (0x746044, 0, .9), R: (0x5c2c26, 0, .9), D: (0x222428, .15, .5), S: (0xd6d4cc, 0, .85), G: (0xd0a84a, .2, .4),
                        "wood": (0x8a6a45, 0, .7), "in": (0xe6d6b4, 0, .8), "lamp": (0xffd890, 0, .4)},
          [(90, 800, 835, 100), (35, 875, 800, -60)], 14.4)
H, head = h.H, 5.25
h.sign = lambda word, x0, x1, h0, h1, d, name, thick: h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.05), d, d, "none")
h.body(B, head, floor="wood")
# Bays between the brick piers, in picture pixels: (left, right, windows), and the doors.
LAY = [[(135, 330, 2), (378, 590, 2), (637, 765, 1)], [(125, 345, 2), (400, 680, 2), (768, 845, 1)]]
for i, bays in enumerate(LAY):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    ups, shops, doors = [], [], []
    for k, (a, b, n) in enumerate(bays):
        x0, x1 = X(a), X(b)
        c0, c1 = x0 + .12, x1 - .12
        ups += [(0, s.box(c0, 5.5, c1, 7.65), n), (1, s.box(c0, 9.1, c1, 10.4), n), (2, s.box(c0, 12.35, c1, 13.45), n)]
        if i == 1 and k == 2:
            doors.append(s.box(x0 + .08, .15, x1 - .08, 3.9))
        elif i == 0 and k == 0:
            doors.append(s.box(x0 + .15, .05, x0 + 1.55, 2.6))
            shops.append(s.box(x0 + 2.0, .65, x1 - .15, 3.7))
        else:
            shops.append(s.box(x0 + .06, .65, x1 - .06, 3.7))
    h.face(B, head, H, [w for k, w, _ in ups if k < 2])
    h.face(B, DEEP, head, shops + doors)
    for kind, w, n in ups:
        x0, y0, x1, y1 = w.bounds
        d, frame = (.012, "sash") if kind == 2 else (-.22, D if kind == 0 else "sash")
        if kind < 2:
            f.reveal(B, w, d, 0)
        f.relief("glass", w, d, d, "none")
        bars = [s.box(x0, y1 - .52, x1, y1 - .46)] if kind == 1 else []
        bars += [s.box(c - .03, y0, c + .03, y1) for c in (x0 + (x1 - x0) * j / (2 * n) for j in range(1, 2 * n))]
        for q in bars:
            f.relief(frame, q, d + .02, d + .02, "none")
        if n == 2 and kind < 2:
            f.box(B, (x0 + x1) / 2 - .14, (x0 + x1) / 2 + .14, y0, y1, -.22, .02, (4,))
    for a, b, n in bays:
        x0, x1 = X(a), X(b)
        # Dark metal and white stone heads over the windows.
        for name, y, tall in ((D, 7.65, .75), (S, 10.4, .85)):
            quad(f, name, [(x0, y, .02), (x1, y, .02), (x1, y + tall, .2), (x0, y + tall, .2)])
    if i == 0:
        f.box(S, 0, W, 8.9, 9.08, 0, .06, (4,))
    else:
        f.relief(S, s.box(0, 8.9, W, 9.08), .012, .012, "none")
    f.box(D, 0, W, 4.35, 5.4, 0, .07, (4,))
    for w in shops:
        x0, y0, x1, y1 = w.bounds
        f.reveal(D, w, -.16, 0)
        f.relief("clear", w, -.16, -.16, "none")
        for q in (s.box((x0 + x1) / 2 - .03, y0, (x0 + x1) / 2 + .03, y1), s.box(x0, 2.95, x1, 3.03)):
            f.relief(D, q, -.14, -.14, "none")
    for w in doors:
        h.door(w, B, D, 1.2 if w.bounds[3] > 3 else .4, -.3, i == 0, D)
    # Piers with red feet, up to the top.
    edges = [0, *[v for a, b, _ in bays for v in (X(a), X(b))], W]
    for a, b in zip(edges[::2], edges[1::2]):
        a, b = max(a, 0), min(b, W)
        if b - a < .15:
            continue
        f.box(B, a + .04, b - .04, 1.6, 11.75, 0, .11)
        f.box(R, a + .02, b - .02, 0, 1.3, 0, .13)
    f.box(R, 0, W, 11.75, 12.0, 0, .2)
    f.relief(R, s.box(0, 11.55, W, 11.75), .012, .012, "none")
    f.box(S, 0, W, 13.65, 14.0, 0, .14)
    h.parapet(B, H, S)
    for a, b, n in bays:
        if i == 0 and a == 135:
            h.sign("CHOCOLATERIE", X(a) + .6, X(b) - .6, 4.7, 5.02, .155, S, .14)
        elif not (i == 1 and a == 768) and not (i == 0 and a == 637):
            h.sign("DR MARTENS", X(a) + .5, X(b) - .5, 4.6, 5.05, .155, G, .2)
h.use(0)
h.keep = ("gold",)
h.use(0)
h.m.tris["in"].pop()
h.save()
