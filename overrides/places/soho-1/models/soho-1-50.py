from big_r1 import *

B, K, G, D, O = "brick", "brick:dark", "brick:tile", "sash:dark", "wood"
h = Big("50", BASE | {B: (0x847760, 0, .9), K: (0x5f5546, 0, .9), G: (0x22402f, .1, .35), D: (0x24262a, .1, .5), O: (0x86683c, 0, .7),
                      "in": (0xb07a58, 0, .8), "sash": (0xd8d5cc, 0, .6), "stone": (0x9b9180, 0, .8)}, 22.0)
h.use(0)
h.room(.9, 21.9, 2.95, 3)
h.use(1)
h.room(1.1, 3.5, 2.9, 1.8)
h.solid([(h.plan, 21.7, B, "slate")])
h.prism(B, h.plan.buffer(-2.2, join_style="mitre"), 21.6, 24.5, "slate")
rows = [(5.5, 7.55), (9.15, 11.15), (12.65, 14.5), (15.9, 17.2), (19.0, 20.5)]


def upper(cols, w):
    low = [curve(c, w / 2, a, b - .2, .2, 3) for a, b in rows[:3] for c in cols]
    top = [curve(c, w / 2, a, b - .2, .2, 3) for a, b in rows[3:] for c in cols]
    h.face(K, 4.4, 11.9, [o for o in low if o.bounds[1] < 11])
    h.face(B, 11.9, 22.0, [o for o in low if o.bounds[1] > 11])
    h.deep(low, K, "sash", 2, 2, -.25, "stone", b=.07)
    for o in top:
        x0, y0, x1, _ = o.bounds
        h.f.relief(K, o.buffer(.07, join_style="mitre"), .03, .03, "none")
        h.pane(o, "sash", 2, 1, .05, .07)
        h.f.box("stone", x0 - .08, x1 + .08, y0 - .14, y0, 0, .12, (4,))
    edge = [0] + [c for x in cols for c in (x - w / 2 - .15, x + w / 2 + .15)] + [h.W]
    for a, b in zip(edge[::2], edge[1::2]):
        h.strip(K, a, b, 4.5, 11.9, .09)
        h.strip(B, a, b, 11.9, 14.9, .09)
    h.f.box("stone", 0, h.W, 22.0, 22.12, -.5, .06, (0,))


# Sutton Row.
h.use(0)
f, W = h.f, h.W
upper([2.34, 5.73, 9.6, 13.0, 16.8, 20.1], 1.75)
piers = [(0, .8), (7.3, 8.15), (14.65, 15.5), (21.9, W)]
posts = [(3.85, 4.2), (11.15, 11.55), (18.2, 18.85), (21.5, 21.9)]
opens = [s.box(a, 0, b, 2.95) for a, b in ((.8, 3.85), (4.2, 7.3), (8.15, 11.15), (11.55, 14.65), (15.5, 18.2), (18.85, 21.5))]
h.face(G, DEEP, 4.0, opens)
f.cornice("stone", 0, W, 4.0, 4.5, .15, ends=False)
f.box("sash", 0, W, 2.95, 3.03, 0, .06, (4,))
for a, b in posts:
    f.box(O, a, b, 0, 2.95, 0, .08, (0, 1, 4))
for k, w in enumerate(opens):
    a, _, b, _ = w.bounds
    if k == 0:
        # The pale folding doors of the first opening.
        f.reveal(G, w, -.15, 0)
        f.relief("stone", w, -.15, -.15, "none")
        for q in range(1, 4):
            f.relief(O, s.box(a + q * (b - a) / 4 - .015, 0, a + q * (b - a) / 4 + .015, 2.9), -.13, -.13, "none")
        continue
    h.shop(w, G, D, 3, -.18, .07, 1.0)
    f.relief(D, s.box(a, 0, b, .95), -.13, -.13, "none")
    if k in (2, 5):
        h.cafe((a + b) / 2, -1.0, O)
h.leaf(5.2, 6.2, 2.5, D, d=-.12)
f.box(O, 9, 16, .05, 1.2, -2.7, -2.2, (0, 4))
h.sign("21SOHO", 15.7, 18.6, 3.2, 3.85, .03, "sash", .17)
f.lathe("iron", 1.0, .15, [(.03, 3.9), (.09, 3.7)], 4)
for k in range(5):
    c = 2.3 + k * 4.5
    f.box("sash", c - .05, c + .05, 3.1, 3.2, 0, .14, (4,))
# Falconberg Mews.
h.use(1)
f, W = h.f, h.W
upper([2.5, 6.6, 11.3], 1.75)
win, shut, fire, door = s.box(1.2, 0, 3.4, 2.85), s.box(5.2, 0, 6.8, 3.5), s.box(7.1, 0, 8.4, 2.8), s.box(9.2, 0, 11.2, 3.0)
h.face(K, DEEP, 4.0, [win, shut, fire, door])
f.relief(G, s.box(0, 0, 4.1, 4.0).difference(win), .03, .03, "none")
f.cornice("stone", 0, W, 4.0, 4.5, .15, ends=False)
f.box("sash", 0, 4.1, 2.9, 2.98, 0, .07, (4,))
h.shop(win, G, D, 3, -.18, .07, .8)
for w, n in ((shut, 7), (fire, 0), (door, 0)):
    a, _, b, y = w.bounds
    f.reveal(K, w, -.35, 0)
    f.relief(D, w, -.35, -.35, "none")
    for k in range(n):
        f.relief("iron", s.box(a, .1 + k * .48, b, .3 + k * .48), -.33, -.33, "none")
f.relief("glass", s.box(7.2, 2.0, 8.3, 2.7), -.32, -.32, "none")
f.box("iron", 7.73, 7.77, 0, 2.0, -.35, -.3, (0, 4))
f.box("stone", 10.9, 10.95, .9, 1.3, -.35, -.28, (4,))
h.save()
