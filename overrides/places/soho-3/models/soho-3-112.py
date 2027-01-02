from green_h6 import *

P = "stucco:pale"
h = house("112", (35, 497, 808, 76), {P: (0xd6d2c6, 0, .85), "red": (0xb52d28, 0, .6), "iron:shutter": (0x50525a, .4, .5)})
f, X, Y, W = h.f, h.X, h.Y, h.W
ws = [arched(h, a, b, 488, 385, 362) for a, b in ((70, 160), (217, 322), (386, 462))] + [arched(h, a, b, 268, 172, 147) for a, b in ((78, 160), (233, 320), (396, 462))]
shut = s.box(X(36), .1, X(322), Y(645))
door = s.box(X(383), .05, X(430), Y(650))
upper(h, ws, [shut, door], 575, (300,))
h.face(P, 0, Y(505), [shut, door], .03)
f.reveal(P, shut, -.15, .03)
f.relief("iron:shutter", shut, -.15, -.15, "none")
for k in range(1, 15):
    f.box("iron", X(36), X(322), k * .2, k * .2 + .03, -.15, -.12, (0, 3, 4, 5))
h.door(door, P, "red", .5, -.5, False, P)
for a, b in ((325, 381), (432, 495)):
    f.box(P, X(a), X(b), 0, Y(628), .03, .1)
    f.box(P, X(a), X(b), 0, .35, .1, .13)
f.cornice(P, 0, W, Y(520), Y(500), .18, ends=False)
h.sign("CDMX TACOS", X(58), X(305), Y(568), Y(538), .06, "red", .22)
f.box("sash", X(36), X(350), Y(603), Y(576), .03, .07)
h.awning("red", X(35), X(372), Y(612), Y(622), .6, .2)
House.sign(h, "CDMX TACOS", X(245), X(355), Y(622) - .2, Y(622) - .02, .605, "sash", .14)
f.box("iron", X(478), X(482), Y(575), Y(555), 0, .14)
f.box(P, 0, W, -.9, .1, 0, .03, (4,))
h.save()
