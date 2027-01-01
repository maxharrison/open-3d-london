from meard_x1 import *

h = Terrace("120", .9, {"lamp": (0xd08a3c, 0, .5)})
f, W = h.f, h.W
bays = (.78, 2.45, 4.1)
holes = [h.doorcase(.78, .46, 2.85, .26)]
for c in bays[1:]:
    holes += h.sash(c, (GROUND,))
# The black basement wall with its two lit windows, behind the railing.
f.box("iron", 1.72, W, 0, 1.1, 0, .03, (4,))
for c in bays[1:]:
    f.relief("lamp", s.box(c - .4, .12, c + .4, .62), .035, .035, "none")
f.railing("iron", 1.7, W - .05, 0, 1.25, .2)
h.pipe(1.62)
h.finish(11.6, bays, holes)
