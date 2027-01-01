from lib8_h8 import *

h = start("160", {"brick": (0x474b4d, 0, .9), "teal": (0x1f7a66, 0, .6), "dark": (0x35383a, 0, .6), "yellow": (0xe8ac10, 0, .6)}, (170, 442, 900, 135), 15.0)
bands = [h.rect(210, 398, a, b) for a, b in ((148, 233), (285, 376), (430, 520), (580, 670))]
head = h.Y(692)
base(h, "brick", head, bands)
for w in bands:
    h.win(w, "brick", 4, 1, -.25, None, "iron", False)
    h.f.relief("teal", w.buffer(.14, join_style="mitre").difference(w), 0, .08)
    x0, y0, x1, y1 = w.bounds
    h.f.box("teal", x0, x1, y1 - .2, y1, -.24, 0, (4,))
for y in (262, 408, 550):
    h.lamp(184, y)
door = s.box(h.X(178), .05, h.X(232), 2.9)
glass = [s.box(h.X(a), .05, h.X(b), h.Y(755)) for a, b in ((250, 300), (305, 360), (365, 416))]
h.face("dark", DEEP, head, [door], s1=h.X(244))
h.face("yellow", DEEP, head, glass, s0=h.X(244))
h.door(door, "dark", "iron", .4, -.25, True)
for w in glass:
    h.door(w, "yellow", "wood", .35, -.12, True, "wood")
board(h, "yellow", h.Y(745), h.Y(695), h.X(244), h.W, .08)
h.sign("18A", h.X(185), h.X(232), h.Y(738), h.Y(738) + .42, .02, "stone")
h.sign("THE BREAKFAST CLUB", h.X(262), h.X(430), h.Y(730), h.Y(730) + .22, .09, "sash", .16)
h.cafe(h.X(330), -1.2)
h.counter(h.X(260), h.X(400))
h.lights(h.X(260), h.X(400), 2.7, n=3)
h.keep = ("yellow", "teal", "wood")
finish(h)
