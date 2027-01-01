from lib8_h8 import *

h = green("157", (.08, .54, .82), (.31,), (0x4a2a1e, 0, .6))
ground(h, "dark", HEAD, [(8, 24, .8, 2.75, 2), (28, 55, .8, 2.75, 3)], [(66, 78, 2.75, "dark", False), (82, 96, 2.9, "iron", False)])
board(h, "teal", 3.35, 3.7, .05, h.W - .05, .12)
text(h, "CAFE BOHEME", .18, .74, 3.4, .25, .13)
finish(h)
