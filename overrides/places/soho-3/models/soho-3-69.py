from big_r2 import *

Block.keep = ("bronze", "yellow", "in")

G, L, K = "stucco", "stucco:light", "iron"
h = Big("69", {G: (0x565a5d, 0, .8), L: (0x7c8184, 0, .8), K: (0x191b1d, .2, .5), "sash": (0x6d8593, .3, .4), "white": (0xe9e9e4, 0, .5),
               "yellow": (0xd9b92c, 0, .5), "bronze": (0x66543f, .3, .5), "lamp": (0xffb45c, 0, .4), "wood": (0x7a4b2c, 0, .7),
               "glass": (0x86a6ba, .35, .1), "in": (0xc79a66, 0, .8)}, 23.2, [0, 1])
H = 23.2
f, W = h.use(0).f, h.W
rows = [(8.25, 9.8), (11.8, 13.4), (15.4, 17.15)]
E0 = 2.4                                            # the glass corner tower stands to the left of this
M0, M1 = 13.7, 22.0                                 # the glass middle


def canopy(x0, x1, lo=18.4, hi=19.8, out=1.1):
    f = h.f
    p = [f.at(x0, lo, 0), f.at(x0, hi, out), f.at(x1, hi, out), f.at(x1, lo, 0), f.at(x0, hi + .1, 0), f.at(x0, hi + .1, out), f.at(x1, hi + .1, out), f.at(x1, hi + .1, 0)]
    f.m.hexa(G, p, (4,))


def block(x0, x1, smalls, bay):
    f = h.f
    c = (bay[0] + bay[1]) / 2
    holes = [R(a, lo, b, hi) for a, b in smalls for lo, hi in rows]
    tall = R(bay[0], 8.25, bay[1], 13.7)
    door = R(bay[0] + .3, 15.1, bay[1] - .3, 17.15)
    strip = R(c - .55, 17.15, c + .55, 19.9)
    top = [R(x0 + 1, 19.95, c - 1, 21.65), R(c - .5, 19.9, c + .5, 21.3), R(c + 1, 19.95, x1 - 1, 21.65)]
    for w in holes:
        h.pane(w, G, 1, 1, -.25)
    h.pane(door, G, 3, 1, -.3)
    h.pane(strip, G, 1, 3, -.15)
    h.pane(tall, G, 3, 1, -.3)
    h.bayglass(bay[0] + .05, bay[1] - .05, .3, .8, 8.25, 13.7, mid=1)
    for y in (9.95, 12.05):
        h.bay(bay[0] + .05, bay[1] - .05, .33, .8, y, y + .07, "sash")
    for lo, hi, out in ((7.95, 8.25, .5), (7.4, 7.65, .2), (13.85, 15.0, .75)):
        h.bay(bay[0] - .3, bay[1] + .3, out, .9, lo, hi, G)
    h.rail(K, bay[0], bay[1], 15.0, .7, 1.2)
    for k, w in enumerate(top):
        h.pane(w, L, (4, 1, 4)[k], 2, -.35)
    canopy(x0 - .05, c - .6)
    canopy(c + .6, x1 + .05)
    return holes + [tall, door, strip], top


a1, t1 = block(E0, M0, [(3.7, 4.9), (11.3, 12.6)], (6.4, 9.9))
a2, t2 = block(M1, W, [(23.2, 24.5), (30.9, 32.2)], (26.1, 29.6))
up1, up2 = [R(4.3, 3.9, 11.8, 6.25)], [R(23.7, 3.9, 31.2, 6.25)]
shop1, shop2, hall = R(4.3, .05, 11.8, 2.5), R(23.7, .05, 31.2, 2.6), R(M0, 0, 21.0, 6.3)
h.face(G, 7.4, 19.85, a1, 0, E0, M0)
h.face(G, 7.4, 19.85, a2, 0, M1, W)
h.face(L, 19.85, H, t1, 0, E0, M0)
h.face(L, 19.85, H, t2, 0, M1, W)
h.face(G, DEEP, 7.4, up1 + up2 + [shop1, shop2, hall])
for x0, x1 in ((E0, M0), (M1, W)):
    f.box(L, x0, x1, 21.95, H, 0, .25, (4,))
    for y in (8.0, 10.1, 13.6, 15.2, 17.4):
        h.flat(K, x0, x0 + 1.1, y, y + .04, .01)
        h.flat(K, x1 - .8, x1, y, y + .04, .01)
for w, sign in ((up1[0], "white"), (up2[0], "bronze")):
    x0, x1 = w.bounds[0], w.bounds[2]
    h.pane(w, G, 5, 1, -.3, K, t=.09)
    f.box(sign, x0, x1, 2.75, 3.78, 0, .12, (4,))
f.box("yellow", 11.2, 11.8, 2.75, 3.78, .1, .14, (4,))
h.word("ITSU", 8.0, 3.02, .5, .12, K, 2.2)
for c, w in ((3.3, 1.5), (12.75, 1.5), (22.5, 1.7), (32.3, 1.5)):   # the piers with two stone drops each
    for q in (-.45, .2):
        f.box(G, c + q, c + q + .28, 5.2, 6.4, 0, .12, (4,))
    for y in (1.1, 1.7, 2.3):
        h.flat(L, c - w / 2, c + w / 2, y, y + .04, .012)
h.room(4.3, 11.8, 2.6)
h.room(23.7, 31.2, 2.6, wall="in")
h.room(M0, 21.0, 6.3, 3.2)
h.pane(shop1, G, 5, 1, -.3, K, glass="clear", t=.08, rim=True)
h.pane(shop2, G, 3, 1, -.3, K, glass="clear", t=.08, rim=True)
f.box("bronze", 25.9, 28.9, .05, 2.6, -.28, -.2, (4,))
h.pane(hall, K, 5, 1, -1.2, K, glass="clear", t=.09, rim=True)
f.box(K, M0, 21.0, 3.0, 3.6, -1.2, -1.1, (4,))
f.lathe(K, 17.6, -1.2, [(1.15, 0), (1.15, .1)], 8, half=True)
f.lathe("clear", 17.6, -1.2, [(1.1, .1), (1.1, 2.6)], 8, half=True)
f.lathe(K, 17.6, -1.2, [(1.2, 2.6), (1.2, 3.1), (.01, 3.1)], 8, half=True)
h.flat(K, 21.02, 21.98, 0, 7.3, .015)
h.word("FORA", 21.5, 2.5, .2, .015, "white", .9)
h.lights(M0 + .3, 20.7, 5.9, -2, 4)
h.lights(4.5, 11.6, 2.3, -1.2, 5)
h.goods(5, 8.4, (1.1, 1.7), ("white", "yellow", "wood"), 6)
h.counter(8.8, 11.2, "white", "wood")
h.goods(28.9, 31, (1.2,), ("white", "wood", K), 3, size=.4)
# the glass middle: a flat glass wall set back, and the round tower in front of it
h.cuts.append(h.zone(0, M0, M1, 2, -1.52))
h.flat("glass", M0, M1, 7.4, 21.0, -1.5)
for y in (9, 10.5, 12, 13.5, 15, 16.5, 18, 19.5):
    for a, b in ((M0, 15.2), (20.0, M1)):
        h.flat("sash", a, b, y, y + .06, -1.48)
for x in (M0, M1):
    i = .01 if x == M0 else -.01
    f.m.add(G, [[f.at(x, 7.4, -1.5), f.at(x, 7.4, 0), f.at(x, H, 0)], [f.at(x, 7.4, -1.5), f.at(x, H, 0), f.at(x, H, -1.5)]] if x == M0 else
            [[f.at(x, 7.4, 0), f.at(x, 7.4, -1.5), f.at(x, H, 0)], [f.at(x, 7.4, -1.5), f.at(x, H, -1.5), f.at(x, H, 0)]])
f.box(L, M0, M1, 21.0, H, -1.5, -1.0, (4,))
f.box(G, M0, M1, 7.1, 7.9, -1.5, .15, (4,))
h.bay(15.2, 20.0, .6, 1.3, 7.3, 7.9, G)
f.box(G, 20.0, M1, 11.7, 12.3, -1.5, .05, (4,))
f.box(G, 20.1, 20.45, 7.9, 11.7, -.6, -.1, (4,))
h.rail(K, 20.0, M1, 12.3, .03, .7)


def tower(f, c, d, r, lo, hi, lines, n, half, high, flare):
    f.lathe("glass", c, d, [(r, lo), (r, hi)], n, half=half)
    for y in lines:
        f.lathe("sash", c, d, [(r + .03, y), (r + .03, y + .09)], n, half=half)
    f.lathe(K, c, d, [(r * .93, hi), (r * .93, hi + high)], n, half=half)
    f.lathe(L, c, d, [(r * 1.0, hi + high), (r + flare, hi + high + flare * .9), (r + flare, hi + high + flare * .9 + .15), (.01, hi + high + flare + .5)], n, half=half)


tower(f, 17.6, -1.5, 2.45, 7.9, 22.6, (9.4, 11.2, 13.2, 15.2, 17.4, 19.8), 7, True, 1.3, 1.5)
for a in (-1.25, 0, 1.25):
    d = -1.5 + (2.47 ** 2 - a * a) ** .5
    f.beam("sash", (17.6 + a, 7.9), (17.6 + a, 22.6), .07, .07, d)
cut = h.zone(0, -4, E0, 3, -3.4)
h.cuts.append(cut)
tower(f, .6, -1.7, 1.75, 7.6, 21.6, (10.0, 12.9, 15.8, 18.7), 10, False, .6, .9)
f.lathe(G, .55, -1.75, [(2.0, 7.0), (2.1, 7.7), (.01, 7.75)], 10)

# Ingestre Place
f, W = h.use(1).f, h.W
garage, oriel = R(.8, 0, 7.2, 3.4), R(1.7, 5.3, 5.7, 10.6)
big, strip = R(9.5, 8.6, 15.3, 16.6), R(11.7, 16.6, 13.0, 19.9)
shop, gal, side = R(9.2, .05, 15.4, 2.6), R(9.2, 3.9, 15.4, 6.25), R(17.9, .05, 19.1, 2.6)
side2 = R(17.9, 3.9, 19.1, 6.25)
pent = [R(8.6, 20.3, 11.0, 21.5), R(13.7, 20.3, 16.2, 21.5), R(8.6, 23.9, 16.0, 25.4)]
h.face(G, DEEP, 11.6, [garage, oriel], 0, 0, 7.3)
h.face(G, DEEP, 7.4, [shop, gal, side, side2], 0, 7.3, W)
h.face(G, 7.4, 19.85, [big, strip], 0, 7.3, 17.9)
h.face(L, 19.85, 26.4, pent, 0, 7.3, 17.0)
f.reveal(G, garage, -.3, 0)
h.flat(K, .8, 7.2, 0, 3.4, -.3)
h.pane(oriel, G, 4, 1, -.25, K)
for y in (6.9, 8.4, 9.1, 9.35, 9.6):
    h.flat(K, 1.7, 5.7, y, y + .09, -.22)
for lo, hi, out in ((4.95, 5.3, .5), (4.3, 4.6, .2)):
    h.bay(1.1, 6.2, min(out, .25) if hi < 6 else out, 1.2, lo, hi, G)
f.box(G, 0, 7.3, 11.3, 11.65, -.45, .12)
h.pane(big, G, 3, 1, -.3, t=.1)
for y in (10.7, 14.6):
    h.flat("sash", 9.5, 15.3, y, y + .1, -.27)
h.pane(strip, G, 1, 3, -.15)
for a, b in ((9.5, 11.5), (13.2, 15.3)):
    h.rail(K, a, b, 8.6, -.1, 2)
canopy(7.3, 11.6)
canopy(13.1, 17.9)
for w, n in zip(pent, (2, 2, 6)):
    h.pane(w, L, n, 1, -.35, L, t=.15)
f.box(L, 7.3, 17.0, 23.1, 23.4, 0, .15, (4,))
f.box(L, 7.3, 17.0, 26.1, 26.5, -.5, .15)
h.room(9.2, 15.4, 2.7)
h.pane(shop, G, 4, 1, -.3, K, glass="clear", t=.08, rim=True)
h.pane(side, G, 1, 1, -.3, K, glass="in", rim=True)
h.pane(gal, G, 4, 1, -.3, K, t=.09)
h.pane(side2, G, 1, 4, -.3, K)
f.box("white", 9.2, 15.4, 2.75, 3.78, 0, .12, (4,))
f.box("yellow", 9.2, 9.9, 2.75, 3.78, .1, .14, (4,))
f.box("white", 17.9, 19.1, 2.75, 3.78, 0, .12, (4,))
h.word("ITSU", 12.3, 3.02, .5, .12, K, 2.2)
h.lights(9.4, 15.2, 2.1, -1.0, 6)
for c in (12.3,):
    h.cafe(c, -1.0)
for c in (8.3, 16.7):
    for q in (-.45, .2):
        f.box(G, c + q, c + q + .28, 5.2, 6.4, 0, .12, (4,))
low = h.near(1, 99).intersection(h.zone(1, -9, 7.3, 9, -5))
e = h.extra((529442.12, 181040.36), (529443.84, 181040.38))
e.box("white", .1, e.length - .1, 2.75, 3.78, -.1, .1, (4,))
h.pane(R(.3, .1, e.length - .3, 2.6), None, 1, 1, .02, K, rim=True)
h.pane(R(.3, 3.9, e.length - .3, 6.25), None, 1, 3, .02, K, rim=True)
set2 = low.intersection(h.zone(1, 1.9, 9, 9, -3))
h.mass(6.35, [(h.zone(1, -9, 7.3, 9, -2.2), 11.4, G, "slate"), (h.zone(1, 1.5, 7.3, 9, -5), 13.9, G, "slate"),
              (h.near(0, 4), H - .3, L, "slate"), (h.near(0, 7), 26.4, L, "slate"), (h.near(0, 14), 29.2, L, "slate"),
              (h.near(0, 16), 26.8, G, "slate"), (h.near(0, 19), 24.4, G, "slate"), (None, 10.4, G, "slate")], G)
# the small windows of the storey above the garage
f = h.use(1).f
for c in (3.1, 4.5, 5.9):
    h.flat("glass", c - .3, c + .3, 12.3, 13.1, -2.0)
h.save()
