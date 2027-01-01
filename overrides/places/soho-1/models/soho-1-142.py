from mine_h7 import *
h = start("142", {"brick": (0x824c3a, 0, .9), "red": (0xa62e2a, 0, .6), "cream": (0xd8d6cc, 0, .7)}, (140, 1182, 850, 200), 13.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
B = "brick"
head = 3.95
h.j["roofs"][0]["height"] = H + .3
h.shell(B, head, H + .3, floor="wood")
cols = [(172, 216), (269, 317), (396, 446), (502, 557), (661, 720), (775, 839), (908, 977), (1048, 1123)]
ups = [h.rect(a, b, y - 33, y + 33) for a, b in cols for y in (608, 465, 325)]
h.face(B, head, H, ups)
lean(h, ups, B)
h.parapet(B, H)
for x in (150, 374, 628, 884):
    f.box("iron", X(x) - .05, X(x) + .05, head, Y(260), 0, .11, (0, 3, 4))
# Dormers behind the parapet.
for x in (222, 318, 440, 540, 690, 797, 922, 1055):
    c = X(x)
    f.box("dark", c - .68, c + .68, H - .1, H + 1.1, -1.9, -.7, (0,))
    f.relief("sash", s.box(c - .55, H + .15, c + .55, H + .9), -.69, -.69, "none")
    f.relief("glass", s.box(c - .48, H + .22, c + .48, H + .83), -.68, -.68, "none")
for x in (385, 850):
    f.box(B, X(x) - .22, X(x) + .22, H, H + 1.4, -1.6, -.5, (0,))
disc = s.Point(X(757), Y(610)).buffer(.24, quad_segs=1)
f.relief("iron", disc, .02, .02, "none")
# Coarser letters, to stay within the triangles.
def sign(word, x0, x1, h0, h1, d, name="sash", thick=.15):
    f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.06), d + .015, d + .015, "none")
h.sign = sign
# Four shops.
shops = [(140, 382, "dark", "FISH AND CHIPS", "sash"), (386, 645, "dark", "POPPIE'S", "red"),
         (649, 878, "dark", "FISH AND CHIPS", "sash"), (892, 1182, "cream", "ALL'ANTICO VINAIO", "red")]
holes, draw = [], []
for i, (a, b, frame, word, ink) in enumerate(shops):
    x0, x1 = max(X(a), 0), min(X(b), W)
    w = x1 - x0
    win = s.box(x0 + .25, .5, x0 + w * .68, 2.75)
    door = s.box(x0 + w * .73, .02, x1 - .2, 2.75)
    holes += [win, door]
    draw.append((x0, x1, win, door, frame, word, ink))
h.face("dark", DEEP, head, holes)
for x0, x1, win, door, frame, word, ink in draw:
    f.reveal("dark", win, -.16, 0)
    f.relief("clear", win, -.16, -.16, "none")
    a, y0, b, y1 = win.bounds
    f.box("sash" if frame == "cream" else "red", (a + b) / 2 - .03, (a + b) / 2 + .03, y0, y1, -.16, -.12, (0, 1, 3, 5))
    f.reveal("dark", door, -.2, 0)
    f.relief("clear", door, -.2, -.2, "none")
    f.box("red", door.bounds[0], door.bounds[2], .02, .6, -.2, -.17, (0, 3, 4, 5))
    board(h, frame, x0 + .08, x1 - .08, 3.05, 3.85, word, ink, .09, .42)
    f.box("wood", a, b, .04, 1.05, -1.9, -1.45, (0, 3, 4, 5))
    h.lights(a, b, 2.4, -.9, 1, "sash")
h.save()
