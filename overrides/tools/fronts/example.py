"""An example for MODEL.md: 36 Lamb's Conduit Street, a brick house of about 1800 with a blue bow-windowed shop. An agent wrote it in the trial.

It was read from the flat photo in pixels. X turns them into metres along the front, which is 6.05 m wide, and Y into metres above the
pavement, so that the top of the wall comes to the 13.4 m of the survey. The picture had 100 pixels for a metre, and yours has 50."""

from pathlib import Path

import shapely as s
import shapely.affinity
from kit import Front, Model, inset

DEEP = -1.7
m = Model({"brick": (0xa8926c, 0, .9), "stucco:blue": (0x2b5272, 0, .55), "sash": (0xe6e3da, 0, .6), "slate": (0x6d7072, .1, .7),
           "iron": (0x1f2326, .3, .5), "glass": (0xb4c0c4, .3, .1), "clear": (0xbfd0d4, .1, .05), "plant": (0x55703c, 0, .9)})
O = (530661, 181946)
foot = [(e - O[0], n - O[1]) for e, n in ((530669.49, 181952.22), (530671.7, 181946.56), (530662.38, 181943.1), (530660.07, 181948.7))]
MID = (5, 2)
f = Front(m, *inset(foot[3], foot[2], MID, .12), inside=MID)
W, TOP = f.length, 13.4
X = lambda px: (px - 240) * W / 590
Y = lambda px: (1665 - px) * TOP / 1097
BLUE = "stucco:blue"


def strokes(font, text, x, y, high, weight, slant=0, gap=.28):
    """Letters as flat shapes from a (width, lines) table, in metres. Returns the shape and its right end."""
    out = []
    for ch in text:
        if ch == " ":
            x += .55 * high
            continue
        wide, lines = font[ch]
        out += [s.LineString([(x + (px + slant * py) * high, y + py * high) for px, py in l]).buffer(weight / 2, cap_style="flat", join_style="mitre", mitre_limit=2) for l in lines]
        x += (wide + gap) * high
    return s.union_all(out), x - gap * high


def body(d0, d1):
    """The plan between two distances behind the front."""
    far = lambda q, d: f.a + f.along * q - f.out * d
    return s.Polygon(foot).intersection(s.Polygon([far(-3, d0), far(9, d0), far(9, d1), far(-3, d1)])).exterior.coords[:-1]


def bars(name, lines, d, t=.025):
    """Thin flat bars, for panes and panels."""
    for (a, b), (c, e) in lines:
        f.beam(name, (a, b), (c, e), t, t, d)


def panel(name, x0, x1, h0, h1, d, t=.03):
    """A raised frame on a door or a stall."""
    shape = s.box(x0, h0, x1, h1)
    f.relief(name, shape.difference(shape.buffer(-t, join_style="mitre")), d, d + .035)


# The body: open behind the shop window, solid above and behind.
m.prism("brick", body(2.8, 8), DEEP, TOP - .3, "slate")
m.prism("brick", body(8, 20), DEEP, 10.8, "slate")
m.prism("brick", body(.3, 2.8), 3.5, TOP - .3, "slate")
f.box("brick", 0, W, TOP - .3, TOP - .06, -.3, 0, (0,))
f.box("slate", 0, W, TOP - .06, TOP, -.34, .04)
for a, b in ((0, .25), (W - .25, W)):  # Party walls.
    f.box("brick", a, b, TOP - .3, TOP, -7.9, -.34, (0,))
    f.box("brick", a, b, DEEP, 3.5, -2.8, -.3, (0, 1))
f.box("brick", 0, W, TOP - .3, TOP, -8, -7.75, (0,))

# The brick wall with its six windows. The lower two stand in round-headed recesses.
low = Y(1362)
top_floor = [s.box(X(a), Y(760), X(b), Y(658)) for a, b in ((372, 466), (629, 724))]
second = [s.box(X(a), Y(1027), X(b), Y(871)) for a, b in ((372, 466), (627, 721))]
first = [s.box(X(a), Y(1352), X(b), Y(1146)) for a, b in ((374, 468), (620, 714))]
arches = [f.opening(c, X(487) - X(417), low, Y(1077), True, 14) for c in (X(419), X(669))]
holes = top_floor + second
f.relief("brick", s.box(0, low, W, TOP - .3).difference(s.union_all(holes + arches)), -.3, 0)
for arch, w in zip(arches, first):
    f.relief("brick", arch.difference(w), -.3, -.12, "holes")
    c = w.centroid.x
    f.relief("brick", f.opening(c, .82, low, Y(1077) + .11, True, 14).difference(arch), 0, .03)
    edge = arch.difference(f.opening(c, .69, low - 1, Y(1077) - .028, True, 14))
    f.relief("slate", edge, -.12, -.1, "none")  # The dark joint round the recess.
    f.reveal("brick", w, -.3, -.12)
for group, d, cols, rows in ((top_floor, -.16, 3, 2), (second, -.16, 3, 4), (first, -.2, 2, 4)):
    for w in group:
        x0, h0, x1, h1 = w.bounds
        f.window(w, d, cols, rows, .025, .05, wood="iron", split=(h0 + h1) / 2)
        f.box("sash", x0 - .08, x1 + .08, h0 - .17, h0, -.25, .07)
for w in first:  # Flower boxes on the sills.
    x0, h0, x1, _ = w.bounds
    f.box("slate", x0 + .06, x1 - .06, h0, h0 + .2, -.14, .06)
    for k in range(5):
        f.bump("plant", x0 + .14 + k * (x1 - x0 - .28) / 4, h0 + .24, .12, -.06, .11)
f.box("sash", X(310), X(327), Y(1345), Y(1318), 0, .07)
f.box("iron", 0, W, Y(1050), Y(1047), 0, .03)

# The downpipe on the right, with its hopper.
f.box("iron", X(815), X(824), .2, Y(600), 0, .1)
f.box("iron", X(808), W, Y(600), Y(572), 0, .18)

# The shop: blue piers, the board and a lead flashing on top.
left, right, head = X(332), X(768), Y(1426)
f.box(BLUE, 0, left, DEEP, low, -.75, 0)
f.box(BLUE, right, W, DEEP, low, -.75, 0)
f.box(BLUE, left, right, head, low, -.3, 0)
f.box(BLUE, X(305), X(800), Y(1408), low, 0, .06)
f.sweep(BLUE, [(0, head), (.06, head + .03), (.06, head + .08), (.11, head + .1), (.11, head + .16), (.15, head + .18), (.15, Y(1408)), (0, Y(1408))], X(305), X(800))
f.sweep("slate", [(0, low - .08), (.2, low - .05), (.22, low + .02), (0, Y(1355))], X(255), W)
f.box("sash", X(797), X(810), Y(1428), Y(1410), 0, .09)
FONT = {"T": (.7, [[(0, .95), (.7, .95)], [(.35, 0), (.35, .95)]]),
        "a": (.42, [[(.04, .6), (.2, .66), (.38, .56), (.38, 0)], [(.38, .36), (.12, .34), (.03, .18), (.14, .04), (.38, .12)]]),
        "l": (.06, [[(.03, 0), (.03, 1)]]), "i": (.06, [[(.03, 0), (.03, .66)], [(.03, .8), (.03, .92)]]),
        "s": (.36, [[(.33, .6), (.14, .65), (.05, .5), (.3, .28), (.28, .08), (.03, .06)]]),
        "m": (.8, [[(.04, 0), (.04, .66)], [(.04, .5), (.22, .64), (.4, .5), (.4, 0)], [(.4, .5), (.6, .64), (.76, .5), (.76, 0)]]),
        "n": (.44, [[(.04, 0), (.04, .66)], [(.04, .5), (.24, .64), (.4, .5), (.4, 0)]]),
        "G": (.8, [[(.74, .84), (.48, .95), (.16, .82), (.05, .48), (.16, .14), (.48, .03), (.74, .12), (.74, .46), (.48, .46)]]),
        "e": (.48, [[(.05, .36), (.43, .36), (.38, .58), (.24, .64), (.08, .54), (.04, .32), (.1, .1), (.26, .03), (.43, .1)]]),
        "r": (.28, [[(.04, 0), (.04, .66)], [(.04, .46), (.14, .61), (.28, .62)]]),
        "y": (.46, [[(.02, .66), (.23, .04)], [(.44, .66), (.14, -.24), (0, -.24)]])}
word, end = strokes(FONT, "Talisman Gallery", 0, 0, .155, .02)
f.relief("sash", s.affinity.translate(word, X(548) - end / 2, Y(1403)), .06, .068, "none")

# The recess with a door on each side of the window, on stone steps.
BACK = -.75
f.box("iron", left, right, head, head + .05, -2.8, -.02)
f.box("slate", 0, W, DEEP, .05, -2.8, -.1)
f.box("slate", X(330), X(428), DEEP, Y(1630), BACK - .1, .02)
f.box("slate", X(664), X(768), DEEP, Y(1630), BACK - .1, .02)
for x0, x1 in ((X(355), X(414)), (X(686), X(746))):
    a, b = (left, X(418)) if x0 < 3 else (X(680), right)
    door, light = s.box(x0, Y(1630), x1, Y(1478)), s.box(x0, Y(1472), x1, Y(1436))
    f.relief(BLUE, s.box(a, .3, b, head).difference(door).difference(light), BACK - .06, BACK, "holes")
    f.relief(BLUE, door, BACK - .05, BACK - .05, "none")
    f.relief("glass", light, BACK - .05, BACK - .05, "none")
    mid = (x0 + x1) / 2
    for p0, p1 in ((Y(1620), Y(1570)), (Y(1552), Y(1512)), (Y(1504), Y(1486))):
        panel(BLUE, x0 + .05, mid - .03, p0, p1, BACK - .05)
        panel(BLUE, mid + .03, x1 - .05, p0, p1, BACK - .05)
    f.box("sash", mid - .1, mid + .1, Y(1566), Y(1560), BACK - .05, BACK - .02)
    lx0, lh0, lx1, lh1 = light.bounds
    n = 3
    step = (lx1 - lx0) / n
    for k in range(n):  # Lattice panes.
        bars("sash", [((lx0 + k * step, lh0), (lx0 + (k + 1) * step, lh1)), ((lx0 + (k + 1) * step, lh0), (lx0 + k * step, lh1))], BACK - .03, .015)

# The bow window: a front and two slanted sides on a brick stall.
sill, pane = Y(1607), Y(1594)
plan = [(X(418), BACK), (X(418), -.32), (X(436), -.05), (X(662), -.05), (X(680), -.32), (X(680), BACK)]
ring = lambda grow: [tuple(f.a + f.along * (x + grow * (-1 if x < 3 else 1)) + f.out * (d + (grow if d > BACK else 0))) for x, d in plan]
m.prism("brick", ring(-.03), DEEP, sill)
m.prism(BLUE, ring(.04), sill, pane)
m.prism(BLUE, ring(0), head - .09, head)
for (xa, da), (xb, db), cols in zip(plan, plan[1:], (1, 1, 6, 1, 1)):
    g = Front(m, f.a + f.along * xa + f.out * da, f.a + f.along * xb + f.out * db, inside=MID if da == db else f.a + f.along * X(548) + f.out * -.5)
    g.window(s.box(0, pane, g.length, head - .09), -.04, cols, 3, .025, .045, "clear", BLUE)

# The gallery behind the glass.
f.box("sash", X(418), X(680), pane - .1, pane - .02, -2.75, BACK + .02)
f.box("sash", left, right, pane, head, -2.8, -2.7)
for a, b in ((X(414), X(417)), (X(681), X(684))):
    f.box("sash", a, b, pane, head, -2.7, BACK)
f.box("brick", X(490), X(634), pane, pane + .2, -.75, -.3)
for k, (w, h) in enumerate(((.1, .18), (.07, .3), (.13, .12), (.05, .42), (.09, .5), (.11, .16), (.06, .26))):
    c = X(505) + k * .19
    f.lathe(("plant", "slate", "sash")[k % 3], c, -.5, [(w * .5, pane + .2), (w * .7, pane + .2 + h * .5), (w * .25, pane + .2 + h)], 6)
for k in range(3):
    f.box("iron", 2.1 + k * .8, 2.6 + k * .8, 1.5, 2.2, -2.7, -2.66)

# Chimneys on the party walls.
for x0, x1, a, b, top in ((0, .75, 2.9, 4.1, 15.5), (W - .7, W, 2.4, 3.6, 15)):
    f.box("brick", x0, x1, TOP - .4, top - .5, -b, -a, (0,))
    f.box("brick", x0, x1, top - .5, top - .4, -b - .05, -a + .05)
    for k in range(3):
        f.lathe("brick", (x0 + x1) / 2, -a - .25 - k * .35, [(.12, top - .4), (.09, top), (0, top)], 7)
m.save(Path(__file__).with_suffix(".glb"))
