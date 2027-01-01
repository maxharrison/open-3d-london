from lib8_h8 import *

h = green("155", (.28, .73))
ground(h, "dark", HEAD, [(8, 36, .25, 2.75, 2), (42, 70, .25, 2.75, 2)], [(76, 94, 2.75, "iron", True)])
board(h, "pale", 3.1, 3.55, .15, h.W - .15)
text(h, "PIZZA BAR", .28, .72, 3.2, .24, .09, "dark")
for x in (.4, 2.4, 3.6):
    h.lamp(x / h.kx, -2.6 / h.ky, "lamp")
finish(h)
