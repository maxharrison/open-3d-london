from q_h2 import *

B, R, K = "brick", "brick:dark", "brick:quoin"
h = Block("13", BASE | {"wood": (0x6a4428, 0, .7), B: (0x5e3a32, 0, .9), R: (0x3c2623, 0, .9), K: (0x74453a, 0, .9), "sash:dark": (0x23272a, 0, .5),
                        "sash:gold": (0xa8935a, .1, .6), "sash:yellow": (0xd8b43c, 0, .6), "sash:green": (0x4fbf6a, 0, .5),
                        "stucco:in": (0xd8ccb4, 0, .9)},
          [(305, 860, 899, 170), (45, 445, 1029, 125)], H=17.4)
D, G, Y_, N, IN_ = "sash:dark", "sash:gold", "sash:yellow", "sash:green", "stucco:in"
H = h.H
h.keep = ("sash:gold", "sash:yellow", "sash:green")
head_ = 3.75
h.body(B, head_, inner=IN_, floor="stone")


def quoins(a, b, top):
    f = h.f
    f.box(K, a, b, head_ + .2, top, 0, .06, (0, 4))
    y = head_ + .5
    while y < top - .4:
        f.box(R, a, b, y, y + .1, .06, .09, (0, 3, 4, 5))
        y += 1.2


def upper(cols, rows):
    ws = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
    h.face(B, head_, H, [])
    for w in ws:
        win(h, w, B, 1, 2, d=.005, sill=R)
        head(h, R, w, .3, .14, None, rise=.12)


# Tisbury Court
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
upper([(378, 430), (478, 517), (655, 708)], [(385, 450), (492, 565), (615, 692)])
quoins(0, .5, 14.2)
quoins(X(800), W, 14.2)
holes = [s.box(X(488), .02, X(575), Y(762)), s.box(X(603), .55, X(788), Y(760))]
h.face(D, DEEP, head_, holes, .02)
shop(h, holes[0], D, D, 2, False)
shop(h, holes[1], D, N, 3, False)
board(h, D, 440, 598, 708, 757)
bx = board(h, D, 598, 800, 705, 757)
words(h, "SOHO CBD", bx, N, .36)
h.goods(X(610), X(780), (.9, 1.6), ("sash:green", "sash"), 5)
h.counter(X(495), X(560), d=-1.5)
f.cornice(R, 0, W, 13.3, 14.0, .15, ends=False)
f.box(K, 0, W, 14.0, 14.5, 0, .04, (4,))
for a in (1.6, 5.5, 9.4):
    f.box(R, a, a + .35, 12.7, 13.3, 0, .12, (4,))
h.parapet(B, H, R)
for a in (.2, W - 1.4):
    f.box(K, a, a + 1.2, H, H + .6, -.4, .03, (0,))

# Rupert Street
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
upper([(138, 178), (205, 262), (291, 333)], [(225, 296), (375, 447), (522, 618), (688, 790)])
quoins(0, X(98), H)
quoins(X(385), W, H)
glass = s.box(X(108), .35, X(220), Y(924))
doorway = s.box(X(311), Y(1033), X(360), Y(920))
h.face(D, DEEP, head_, [glass, doorway], .02)
h.face("sash", DEEP, Y(920), [glass, s.box(X(281), DEEP, W, 9)], .035) if False else None
f.box("sash", X(98), X(107), -.3, Y(920), .02, .06, (4,))
f.box("sash", X(221), X(282), -.3, Y(920), .02, .06, (4,))
f.box("sash", X(107), X(221), -.3, .35, .02, .06, (4,))
shop(h, glass, D, "sash", 2, False)
door(h, 311, 360, 878, Y_, Y_, y0=Y(1033))
f.box("stone", X(86), X(285), Y(922), Y(900), 0, .14, (4,))
bx = board(h, G, 86, 294, 822, 900)
mid = (bx[2] + bx[3]) / 2
words(h, "MAGNOLIA BLOSSOM", (bx[0], bx[1], mid - .05, bx[3]), D, .24, .1)
words(h, "SPA", (bx[0], bx[1], bx[2], mid), D, .36)
h.cafe(X(160), -1.1)
pipe(h, 368, H)
f.cornice(R, 0, W, Y(320), Y(290), .15, ends=False)
h.parapet(B, H, R)
f.box(K, W - .9, W, H, H + 1.3, -.7, .03, (0,))
h.save()
