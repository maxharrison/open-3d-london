from mine_h7 import *
h = start("141", {"brick": (0x6e5c46, 0, .9), "red": (0x9c2a2c, 0, .6), "blue": (0x2348a8, 0, .6)}, (137, 322, 700, 188), 11.1)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
B = "brick"
head = Y(508)
h.shell(B, head, H, floor="wood")
ups = [h.rect(180, 270, 452, 510), h.rect(183, 272, 345, 402), h.rect(185, 277, 245, 295)]
h.face(B, head, H, ups)
for w, c in zip(ups, (4, 3, 3)):
    sash(h, [w], B, c, 1, sill="stone")
    h.lintel("dark", w, .14, .02, .02)
# The opened casements of the middle and top floors.
for x in (183, 272):
    f.box("sash", X(x) - .02, X(x) + .02, Y(400), Y(330), 0, .12)
f.box("iron", X(183), X(272), Y(405), Y(402), 0, .12)
h.parapet(B, H, "iron")
shop = s.box(X(178), .45, X(264), Y(588))
door = s.box(X(268), .02, X(297), Y(588))
flats = s.box(X(147), .02, X(172), Y(588))
h.face("red", DEEP, head, [shop, door, flats])
h.shopwin(shop, "red", 3, "dark")
h.door(door, "red", "red", .4, glazed=True, frame="dark")
h.door(flats, "red", "red", .4, frame="dark")
board(h, "red", .02, W - .02, Y(556), Y(510), None, d=.08)
h.sign("64", X(140), X(176), Y(546), Y(516), .08, "sash", .15)
h.awning("blue", .05, W - .05, Y(559), Y(575), .7, .18)
for a in (143, 288):
    f.box("iron", X(a), X(a + 19), Y(497), Y(476), 0, .12)
for a in (150, 222, 294):
    h.lamp(a, 507)
room(h, X(178), X(264), 6, (1.5, 2.0), 2)
h.chimneys(B, H)
h.save()
