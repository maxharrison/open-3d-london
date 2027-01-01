from common_low2 import *

B, G, IN = "brick", "stucco", "stucco:in"
IN = "stone"
h = House("03", BASE | {B: (0x6f493a, 0, .9), "brick:red": (0x844637, 0, .9), G: (0x9aa58a, 0, .85), "stucco:dark": (0x5d675a, 0, .8),
                        "wood": (0x5c3c28, 0, .7), "blue": (0x2a4f9a, 0, .5)}, (178, 495, 730, 250, None))
f, W = h.f, h.W
j, o = h.j, h.j["origin"]
fb = j["fronts"][1]
a, b = [(q[0] - o[0], q[1] - o[1]) for q in (fb["left"], fb["right"])]
c = h.plan.representative_point()
g = Front(h.m, *inset(a, b, (c.x, c.y), IN if False else .12), inside=(c.x, c.y))
H = 11.9

def strip(fr, depth0, depth1):
    p = lambda q, d: fr.a + fr.along * q + fr.out * d
    return s.Polygon([p(-1, -depth0), p(fr.length + 1, -depth0), p(fr.length + 1, -depth1), p(-1, -depth1)])

def outside(fr):
    return strip(fr, -2, .3)

core = h.plan.difference(outside(f)).difference(outside(g))
shop = strip(g, 0, 2.2).difference(strip(f, -2, .3))
h.prism(B, core.difference(shop), DEEP, H - .3, "slate")
h.prism(B, core.intersection(shop), 3.25, H - .3, "slate")
h.prism("wood", core.intersection(shop), DEEP, .04)
inn = core.intersection(strip(g, 2.15, 2.2))
h.prism(IN, inn, .04, 3.25)

def px(fr, left, right, ground, top, high):
    kx, ky = fr.length / (right - left), high / (ground - top)
    X = lambda p: (p - left) * kx
    Y = lambda p: (ground - p) * ky
    return X, Y, lambda x0, x1, y0, y1: s.box(X(x0), Y(y1), X(x1), Y(y0))

def wall(fr, name, h0, h1, holes):
    fr.relief(name, s.box(0, h0, fr.length, h1).difference(s.union_all(holes)), 0, 0, "none")
    fr.relief(name, s.box(0, h0, fr.length, h1), -.3, 0, "all", False)

def sash(fr, w, cols, rows, mat=B):
    h.f = fr
    h.win(w, mat, cols, rows, -.14, "stone", "sash", False)
    h.f = f

def blind(fr, w, name, back):
    fr.reveal(back, w, -.1, 0)
    fr.relief(back, w, -.1, -.1, "none")

def arch(fr, w):
    x0, _, x1, y1 = w.bounds
    fr.relief("brick:red", s.Polygon([(x0 - .12, y1), (x1 + .12, y1), (x1 + .06, y1 + .22), ((x0 + x1) / 2, y1 + .3), (x0 - .06, y1 + .22)]), 0, .025)

# Bateman Street: one row of real windows, two rows bricked up.
X, Y, R = px(f, 178, 495, 730, 250, 11.9)
gy = Y(566)
real = [R(248, 290, 497, 565), R(251, 292, 394, 458), R(248, 288, 306, 356)]
blinds = [R(a, b, y0, y1) for a, b, y0, y1 in ((334, 374, 482, 561), (414, 456, 474, 553), (331, 370, 381, 446), (411, 452, 372, 440), (325, 364, 309, 341), (407, 445, 297, 330))]
gwin = R(253, 299, 605, 664)
panels = [R(342, 377, 600, 669), R(423, 461, 598, 667)]
wall(f, B, gy, H, real + blinds)
wall(f, G, DEEP, gy, [gwin] + panels)
for w in real:
    sash(f, w, 2, 3)
    arch(f, w)
for w in blinds:
    blind(f, w, B, B)
    f.relief("brick:red", w.buffer(.12, join_style="mitre").difference(w), 0, .02, "none")
sash(f, gwin, 4, 4, G)
for w in panels:
    blind(f, w, G, "stucco:dark")
for y in (1.35, 2.15):
    f.box("stucco:dark", 0, X(248), y, y + .02, 0, .012, (4, 0))
    f.box("stucco:dark", X(470), W, y, y + .02, 0, .012, (4, 0))
f.box(G, 0, W, gy - .08, gy + .04, 0, .07)
f.box("sash", X(448), X(488), Y(540), Y(522), 0, .04)
f.railing("iron", X(195), X(485), 0, 1.0, .1, 1.2)
for k in range(0):
    f.box("stucco:dark", X(250) + k * 1.9, X(250) + k * 1.9 + 1.1, .3, .62, .01, .13, (4,))
# Stepped parapet and chimney.
for a, b, y in ((178, 297, 253), (345, 435, 225), (435, 492, 262)):
    f.box(B, X(a), X(b), H - .1, max(Y(y), H + .1), -.34, 0)
    f.box("stone", X(a), X(b), max(Y(y), H + .1), max(Y(y), H + .1) + .07, -.36, .04)
# Dean Street: Doppo.
X, Y, R = px(g, 177, 450, 750, 232, 11.9)
W2 = g.length
top = [R(222, 261, 263, 315), R(371, 408, 263, 315)]
mid = [R(a, b, 356, 425) for a, b in ((222, 262), (297, 337), (373, 412))]
low = [R(a, b, 480, 557) for a, b in ((222, 262), (299, 338), (378, 416))]
bl = R(297, 336, 263, 312)
cy = Y(562)
wall(g, B, cy, H, top + mid + low + [bl])
for w in top:
    sash(g, w, 2, 2)
for w in mid + low:
    sash(g, w, 2, 2)
    arch(g, w)
blind(g, bl, B, B)
g.box("stone", bl.bounds[0] - .05, bl.bounds[2] + .05, bl.bounds[1] - .08, bl.bounds[1], 0, .07)
door = s.box(X(217), .03, X(253), Y(630))
win = s.union_all([g.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(702), Y(605), True, 3) for a, b in ((272, 307), (309, 344), (346, 381))])
door2 = s.box(X(402), .03, X(445), Y(605))
wall(g, G, DEEP, cy, [door, win, door2])
g.reveal(G, win, -.14, 0)
g.relief("clear", win, -.14, -.14, "none")
g.relief("stucco:dark", win.difference(win.buffer(-.05)), -.14, -.1, "holes")
for w, leaf in ((door, "wood"), (door2, "stucco:dark")):
    g.reveal(G, w, -.25, 0)
    g.relief(leaf, w, -.25, -.25, "none")
    g.box("stucco:dark", w.bounds[0], w.bounds[2], w.bounds[3] - .45, w.bounds[3] - .38, -.25, -.2)
    g.relief("glass", s.box(w.bounds[0] + .05, w.bounds[3] - .38, w.bounds[2] - .05, w.bounds[3] - .05), -.24, -.24, "none")
for a, b in ((180, 196), (256, 271), (384, 400), (449, 470)):
    g.box("stucco:dark", X(a) - (0 if a > 180 else X(180)), min(X(b), W2), 0, Y(600), 0, .07)
g.box("stucco:dark", 0, W2, Y(600), cy, 0, .05)
g.cornice("stucco:dark", 0, W2, cy - .08, cy + .18, .15, ends=False)
g.relief("sash", letters.text("DOPPO", X(206), X(258), Y(598), Y(580), .14).simplify(.022), .06, .07, "none")
g.relief("blue", s.Point(X(281), Y(515)).buffer(.25, quad_segs=1), .03, .05)
for x in (202, 263, 394, 462):
    g.box("iron", X(x) - .1, X(x) + .1, Y(655), Y(636), .07, .14)
g.box("stone", 0, W2, H, H + .07, -.34, .05)
g.box(B, 0, W2, H - .1, H, -.34, 0)
# Corner pier and lamps inside.
h.f = g
for c in ():
    h.table(c, -.9)
g.box("wood", X(275), X(385), .04, 1.05, -2.05, -1.7, (0,))
for k in range(3):
    g.box("sash" if k % 2 else "blue", X(280) + k * .25, X(280) + k * .25 + .1, 1.05, 1.35, -1.9, -1.8, (0, 4))
h.f = f
for ch in j["chimneys"]:
    f.box(B, 0, .45, H - .3, ch["top"] - .35, -5.5, -4.5, (0,))
    f.box("stone", 0, .47, ch["top"] - .35, ch["top"] - .25, -5.52, -4.48)
h.save()
