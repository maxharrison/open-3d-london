"""The lower south fence, way/990872228. The three service entrances open into the grounds."""

import numpy as np
from ironwork import Model, PALETTE, courses, fence, frame, ribbon, save, spear

m = Model(PALETTE)
runs = [
    [(138.46, 616.05, 5.72), (138.76, 614.89, 5.65), (127.17, 572.7, 5.54), (124.89, 567.07, 5.46), (112.36, 558.37, 5.25)],
    [(107.41, 555.03, 5.25), (95.67, 547.33, 5.23)],
    [(90.73, 543.93, 5.23), (79.89, 536.09, 5.15)],
    [(75, 532.62, 5.15), (69.61, 528.89, 5.31), (62.11, 538.45, 5.32), (27.62, 515.3, 5.3)]]
for run in runs:
    fence(m, run, .36, 2.67)
for left, right in zip(runs, runs[1:]):
    for e, n, y in (left[-1], right[0]):
        f = frame(m, (e, n), (-.57, .82))
        courses(f, 0, y, [("course", .4, -4, .46), ("stone", .34, .46, 2.93), ("carving", .435, 2.93, 3.13)])
        for h in (.16, .84, 2.69):
            f.box("iron", .34, 2.98, y+h, y+h+.064, -.046, .046)
        for x in np.linspace(.36, 2.95, 15):
            ribbon(f, "iron", [(x, y+.16), (x, y+2.75)], .053)
            spear(f, x, y+2.75)
save(m, __file__, (95, 558), 6.32)
