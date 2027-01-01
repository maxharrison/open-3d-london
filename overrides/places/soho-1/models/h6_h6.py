from block import *

def start(key, mats, view, H):
    return Block(key, BASE | {"stucco:in": (0xd9cbb0, 0, .8), "wood": (0x7a5434, 0, .7), "lamp": (0xffc060, 0, .4)} | mats, [view], H)

def body(h, wall, head_py, **kw):
    head = h.Y(head_py)
    h.body(wall, head, inner="stucco:in", floor="wood", **kw)
    return head

def windows(h, wall, xs, ys, cols=2, rows=2, sill="stone", lintel=None, lh=.22, **kw):
    out = []
    for y0, y1 in ys:
        for a, b in xs:
            w = h.rect(a, b, y0, y1)
            h.win(w, wall, cols, rows, sill=sill, **kw)
            if lintel:
                x0, _, x1, t = w.bounds
                h.f.box(lintel, x0 - .08, x1 + .08, t, t + lh, 0, .03, (4,))
            out.append(w)
    return out

def board(h, x0, x1, y0, y1, bg, word=None, ink="sash", pad=.06, lx=None, d=.09):
    f, X, Y = h.f, h.X, h.Y
    a, b = max(X(x0), 0), min(X(x1), h.W)
    f.box(bg, a, b, Y(y1), Y(y0), -.05, d)
    if word:
        c, e = (X(lx[0]), X(lx[1])) if lx else (a + .15, b - .15)
        mid, hh = (Y(y0) + Y(y1)) / 2, max(.19, min(.34, Y(y0) - Y(y1) - 2 * pad))
        h.sign(word, c, e, mid - hh / 2, mid + hh / 2, d, ink, .16)

def door(h, x0, x1, top, wall, leaf, **kw):
    s_ = s.box(h.X(x0), .05, h.X(x1), h.Y(top))
    h.door(s_, wall, leaf, **kw)
    return s_

def shop(h, x0, x1, sill_py, top_py, wall, cols, frame="iron"):
    w = s.box(h.X(x0), max(h.Y(sill_py), .15), h.X(x1), h.Y(top_py))
    h.shopwin(w, wall, cols, frame)
    return w

def cafe(h, x0, x1):
    a, b = h.X(x0), h.X(x1)
    n = max(1, int((b - a) / 1.6))
    for k in range(n):
        h.cafe(a + (k + .5) * (b - a) / n, -.8 - .2 * (k % 2))
    h.goods(a + .1, b - .1, (1.6,), ("sash", "wood", "lamp"), 5)
    h.lights(a, b, 2.25, -.9, 2)

def store(h, x0, x1, names=("sash", "wood", "lamp"), n=6):
    a, b = h.X(x0), h.X(x1)
    h.goods(a + .1, b - .1, (.6, 1.15, 1.7), names, n)
    h.lights(a, b, 2.25, -.9, 2)

def cheap(h, w, wall, wood="sash", rows=2, cols=2, sill="stone", d=-.14):
    """A window of few triangles."""
    f = h.f
    x0, h0, x1, h1 = w.bounds
    f.reveal(wall, w, d, 0)
    f.relief(wood, w.difference(w.buffer(-.07, join_style="mitre")), d + .01, d + .01, "none")
    f.relief("glass", w, d, d, "none")
    for k in range(1, cols):
        c = x0 + k * (x1 - x0) / cols
        f.relief(wood, s.box(c - .02, h0, c + .02, h1), d + .02, d + .02, "none")
    for k in range(1, rows):
        c = h0 + k * (h1 - h0) / rows
        f.relief(wood, s.box(x0, c - .025, x1, c + .025), d + .025, d + .025, "none")
    if sill:
        f.box(sill, x0 - .08, x1 + .08, h0 - .1, h0, -.05, .08, (0, 3, 4, 5))

def lean():
    """Thin parts lose their edges, for houses with very many windows."""
    box, relief = Front.box, Front.relief
    def thin_box(f, name, s0, s1, h0, h1, d0, d1, skip=()):
        if d0 >= -.06:
            skip = (0, 3, 4, 5) if h1 - h0 < .5 else (0, 1, 4)
        box(f, name, s0, s1, h0, h1, d0, d1, skip)
    def thin_relief(f, name, shape, d0, d1, sides="all", face=True):
        relief(f, name, shape, d0, d1, "none" if face and abs(d1 - d0) < .08 else sides, face)
    Front.box, Front.relief = thin_box, thin_relief

def flat(h, w, rows=2, cols=2, sill="stone", wood="sash"):
    """A window laid on the wall: a white frame with panes on it."""
    f = h.f
    x0, h0, x1, h1 = w.bounds
    f.relief(wood, w, .012, .012, "none")
    a, b = (x1 - x0 - .06) / cols, (h1 - h0 - .06) / rows
    for i in range(cols):
        for j in range(rows):
            f.relief("glass", s.box(x0 + .06 + i * a, h0 + .06 + j * b, x0 + i * a + a, h0 + j * b + b), .022, .022, "none")
    if sill:
        f.box(sill, x0 - .08, x1 + .08, h0 - .1, h0, -.05, .08)

def skin(h, name, h0, h1, holes, s0=0, s1=None):
    h.f.relief(name, s.box(s0, h0, h.W if s1 is None else s1, h1).difference(s.union_all(holes)), 0, 0, "none")
