from meard_x1 import *

h = Terrace("122", 1.3)
f, W = h.f, h.W
bays = (.82, 2.5, 4.3)
holes = [h.doorcase(.8, .48, 2.85, .2, "bracket")]
for c in bays[1:]:
    holes += h.sash(c, (GROUND,))
f.railing("iron", 1.7, W - .05, 0, 1.25, .2)
h.pipe(1.68)
h.finish(11.6, bays, holes, d1=4.2, d2=9.6)
