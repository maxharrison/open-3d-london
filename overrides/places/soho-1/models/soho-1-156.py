from lib8_h8 import *

h = green("156", (.28, .72))
ground(h, "dark", HEAD, [(12, 34, .25, 2.75, 2), (40, 64, .25, 2.75, 2), (70, 92, .25, 2.75, 2)], [(2, 9, 2.75, "iron", False)])
board(h, "pale", 3.1, 3.55, .15, h.W - .15)
text(h, "PIZZA BAR", .32, .68, 3.2, .24, .09, "dark")
for x in (.8, 2.6, 4.6):
    h.lamp(x / h.kx, -2.6 / h.ky, "lamp")
finish(h)
