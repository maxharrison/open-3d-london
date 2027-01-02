from block import *

def blk(key, views, mats, H=None):
    return Block(key, BASE | {"stucco:in": (0xe4d6b8, 0, .85), "wood": (0x74502f, 0, .7), "lamp": (0xffd080, 0, .4)} | mats, views, H)

def px(h, x0, x1, y0, y1):
    return h.rect(x0, x1, y0, y1)

def door_box(h, x0, x1, ytop):
    return s.box(h.X(x0), .05, h.X(x1), h.Y(ytop))

def board(h, name, x0, x1, y0, y1, d=.08, back=0):
    h.f.box(name, max(h.X(x0), 0), min(h.X(x1), h.W), h.Y(y1), h.Y(y0), back, d)

def word(h, text, x0, x1, y0, y1, d, name="sash", thick=.15):
    h.sign(text, h.X(x0), h.X(x1), h.Y(y1), h.Y(y0), d, name, thick)

def interior(h, x0, x1, seats=2, names=("sash", "wood", "iron"), shelf=1.6, lights=3):
    h.goods(x0 + .2, x1 - .2, (shelf,), names, 5)
    h.lights(x0, x1, 2.4, -.8, lights)
    for k in range(seats):
        h.cafe(x0 + (k + .5) * (x1 - x0) / seats, -.9)
