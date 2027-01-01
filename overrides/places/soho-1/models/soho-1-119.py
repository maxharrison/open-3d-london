from meard_x1 import *

h = Terrace("119", .6)
f, W = h.f, h.W
bays = (.95, 2.75, 4.5)
holes = [h.doorcase(.98, .47, 2.85, .33)]
for c in bays[1:]:
    holes += h.sash(c, (GROUND,))
# The pale wall under the windows, behind the railing.
f.box("stone", 1.95, W, 0, 1.15, 0, .03, (4,))
f.railing("iron", 1.85, W - .05, 0, 1.25, .2)
f.railing("iron", .02, .2, 0, 1.25, .2)
h.pipe(W - .1)
h.finish(11.6, bays, holes)
