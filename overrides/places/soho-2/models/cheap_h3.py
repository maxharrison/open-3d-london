"""Fewer triangles for the houses with two fronts."""
from block import *
from strokes_h3 import sign


Block.sign = sign


def face(h, name, h0, h1, holes, d=0, s0=0, s1=None):
    """Only the ground floor is cut open. The windows above lie on the wall."""
    r = s.box(s0, h0, h.W if s1 is None else s1, h1)
    h.f.relief(name, r.difference(s.union_all([q for q in holes if q.bounds[1] < 3.3])), d, d, "none")
    h.f.relief(name, r, d - .45, d, "all", False)


def win(h, shape, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    if shape.bounds[1] < 3.3:
        return House.win(h, shape, wall, cols, rows, d, sill, wood, split, glass)
    f = h.f
    x0, h0, x1, h1 = shape.bounds
    f.relief(glass, shape, .008, .008, "none")
    f.relief(wood, shape.buffer(.02, join_style="mitre").difference(shape.buffer(-.07, join_style="mitre")), .025, .025, "none")
    f.relief(wood, s.box(x0, (h0 + h1) / 2 - .03, x1, (h0 + h1) / 2 + .03), .02, .02, "none")
    if sill:
        f.box(sill, x0 - .08, x1 + .08, h0 - .1, h0, 0, .08, (0, 3, 4, 5))


Block.face, Block.win = face, win


def shopwin(h, shape, wall, cols, frame="iron", rows=1):
    f = h.f
    x0, h0, x1, h1 = shape.bounds
    f.reveal(wall, shape, -.16, .02)
    f.relief("clear", shape, -.16, -.16, "none")
    f.relief(frame, shape.difference(shape.buffer(-.07, join_style="mitre")), -.14, -.14, "none")
    for k in range(1, cols):
        x = x0 + (x1 - x0) * k / cols
        f.relief(frame, s.box(x - .025, h0, x + .025, h1).intersection(shape), -.135, -.135, "none")


def door(h, shape, wall, leaf, light=0.0, d=-.2, glazed=False, frame="sash", knob="iron"):
    f = h.f
    x0, h0, x1, h1 = shape.bounds
    f.reveal(wall, shape, d, .02)
    f.relief(frame, shape, d, d, "none")
    f.relief("clear" if glazed else leaf, s.box(x0 + .1, h0, x1 - .1, h1 - light - .08), d + .01, d + .01, "none")
    if light:
        f.relief("glass", s.box(x0 + .1, h1 - light, x1 - .1, h1 - .08), d + .01, d + .01, "none")
    f.box(knob, x1 - .24, x1 - .18, h0 + 1.0, h0 + 1.1, d, d + .05, (0, 1, 3, 4, 5))


Block.shopwin, Block.door = shopwin, door
