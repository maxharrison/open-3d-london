"""The brown brick row on Ingestre Place: 118, 119 and 120."""
from block import *

B, IN, DARK = "brick", "stucco:in", "sash:dark"


def house(key, px, H, extra={}):
    return Block(key, BASE | {B: (0x665348, 0, .9), "brick:arch": (0x493a34, 0, .9), IN: (0xcfc4ae, 0, .8), DARK: (0x1d1f21, 0, .55),
                              "wood": (0x6e4a30, 0, .7), "lamp": (0xffd58a, 0, .4)} | extra, [px], H)


def upper(h, cols, rows, shop, head_px, cols_n=2):
    h.body(B, h.Y(head_px), inner=IN, floor="wood")
    f = h.f
    ws = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
    h.face(B, DEEP, h.H, ws + shop)
    for w in ws:
        h.win(w, B, cols_n, 2, -.15, "stone")
        x0, y0, x1, y1 = w.bounds
        # Flat gauged arch.
        f.relief("brick:arch", s.Polygon([(x0 - .03, y1), (x1 + .03, y1), (x1 + .14, y1 + .28), (x0 - .14, y1 + .28)]), .015, .015, "none")
    h.keep = ("brick:arch",)
    h.parapet(B, h.H)
    h.chimneys(B, h.H)
    return ws
