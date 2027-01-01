from lib8_h8 import *

h = start("159", {"brick": (0x8c7350, 0, .9), "stucco": (0x77776f, 0, .9), "dark": (0x202226, 0, .6), "green": (0x1d6b50, 0, .6),
                  "blue": (0x1f4f8c, 0, .6), "white": (0xf0efe9, 0, .7)}, (168, 473, 850, 92), 14.5)
cols = [(218, 266), (285, 336), (353, 406)]
top = h.wins([(216, 265), (282, 332), (349, 402)], 128, 198)
panel = h.rect(210, 408, 250, 630)
head = h.Y(632)
base(h, "brick", head, top + [panel])
h.glaze(top, "brick", 2, 2)
rows = [w for y0, y1 in ((262, 335), (410, 483), (553, 628)) for w in h.wins(cols, y0, y1)]
h.f.reveal("brick", panel, -.1, 0)
h.f.relief("stucco", panel.difference(s.union_all(rows)), -.1, -.1, "none")
h.glaze(rows, "stucco", 2, 2, d=-.2, sill=None)
for y in (338, 486):
    h.f.box("dark", h.X(210), h.X(408), h.Y(y) - .08, h.Y(y), -.1, .03, (4,))
ground(h, "dark", head, [(237, 372, .55, 2.6, 3)], [(203, 235, 2.65, "blue", False), (380, 448, 2.75, "iron", True)])
board(h, "white", h.Y(692), h.Y(634))
h.sign("LA PORCHETTA", h.X(195), h.X(440), h.Y(662), h.Y(645), .09, "dark", .17) if False else None
h.sign("LA PORCHETTA", h.X(190), h.X(445), h.Y(664), h.Y(664) + .25, .09, "dark", .17)
h.sign("POLLO BAR", h.X(260), h.X(400), h.Y(689), h.Y(689) + .22, .09, "dark", .17)
h.awning("green", h.X(198), h.X(465), h.Y(692), h.Y(705), .7, .24)
h.sign("20", h.X(220), h.X(232), h.Y(745), h.Y(745) + .2, -.19, "white")
h.keep = ("green", "white", "blue")
finish(h)
