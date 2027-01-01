from lib8_h8 import *

h = green("158", (.47, .81, .13), (), (0x4a2a1e, 0, .6))
h.f.box("brick", h.W * .29 - .05, h.W * .29 + .05, HEAD, 11.9, 0, .1, (4,))
ground(h, "dark", HEAD, [(5, 30, .8, 2.75, 3), (38, 64, .8, 2.75, 3), (70, 94, .8, 2.75, 3)])
board(h, "teal", 3.35, 3.7, .05, h.W - .05, .12)
text(h, "CAFE BOHEME", .22, .82, 3.4, .25, .13)
finish(h)
