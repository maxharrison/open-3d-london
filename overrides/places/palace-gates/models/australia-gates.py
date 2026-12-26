"""Australia Gate on Spur Road. Fixed gilded fanlights over open pedestrian leaves.
The wall west of the gate follows OSM ways 374947913 and 374947920.
"""

import numpy as np
from ironwork import Model, PALETTE, crest, foil, frame, ribbon, save

m = Model(PALETTE)
gates = [((195.79, 656.06), (198.81, 658.21), 5.23), ((214.58, 669.56), (217.45, 671.79), 5.28)]


def ring(f, x, h, r, d):
    ribbon(f, "gold", [(x+r*np.cos(t), h+r*np.sin(t)) for t in np.linspace(0, 2*np.pi, 7)], .032, d)


for left, right, y in gates:
    f = frame(m, left, np.subtract(right, left))
    w = f.length
    # Side screens frame the opening. The leaves fold against them on the park side.
    for q in (-1, 1):
        hinge = w/2+q*1.055
        end = w/2+q*(w/2+.04)
        for x in (end, hinge):
            f.box("iron", x-.077, x+.077, y-2, y+5.03, -.085, .085)
            for z in np.linspace(.32, 4.83, 21):
                foil(f, "gold", [(x-.059, y+z), (x, y+z+.083), (x+.059, y+z), (x, y+z-.083)], .09)
        for x in np.linspace(hinge, end, 6)[1:-1]:
            ribbon(f, "iron", [(x, y+.11), (x, y+4.94)], .052)
        for h in (.17, .75, 4.06, 4.81):
            f.box("iron", end, hinge, y+h-.045, y+h+.045, -.073, .073)
        c = (hinge+end)/2
        ring(f, c, y+4.41, .255, .09)
        foil(f, "gold", [(c-.14, y+4.47), (c, y+4.55), (c+.14, y+4.47), (c, y+4.24)], .11)
        g = frame(m, f.a+hinge*f.along, -f.out)
        for x in np.linspace(0, 1.055, 8):
            g.box("iron", x-.025, x+.025, y+.135, y+3.46, -.028, .028, (0, 1))
        for z in (.15, .74, 3.32, 3.46):
            g.box("iron", 0, 1.055, y+z-.04, y+z+.04, -.05, .05)
        for x in np.linspace(.1, .95, 6):
            foil(g, "gold", [(x-.055, y+3.38), (x, y+3.46), (x+.055, y+3.38), (x, y+3.32)], .061)
    # The curved head and lower arch remain in place when the gate opens.
    for h, amp in [(3.62, .23), (4.97, .31)]:
        t = np.linspace(-1, 1, 13)
        path = [(w/2+1.055*a, y+h+amp*(1-a*a)) for a in t]
        ribbon(f, "iron", path, .183, .015)
        ribbon(f, "gold", [(x, z+.074) for x, z in path], .048, .03)
        for x, z in path[1:-1]:
            ring(f, x, z-.013, .062, .05)
    for a, b in [(-.05, w/2-1.055), (w/2+1.055, w+.05)]:
        f.box("gold", a, b, y+4.92, y+5.045, -.098, .098)
    for q in (-1, 1):
        for k in range(7):
            x, z = w/2+q*(.42-.024*k), y+4+.152*k
            ribbon(f, "gold", [(x, z), (x+.44*q, z+.043), (x+.49*q, z+.123)], .033, .06)
    crest(f, w/2, y+4.52, .82)

walls = [[(175.12, 641.65), (176.92, 642.83)],
         [(178.04, 644.07), (191.43, 653.7), (191.76, 653.24), (193.6, 654.74)]]
for points in walls:
    for a, b in zip(points, points[1:]):
        f = frame(m, a, np.subtract(b, a))
        for name, lo, hi, d in [("course", 2, 5.85, .39), ("stone", 5.85, 7.25, .31),
                                ("carving", 7.25, 7.35, .35), ("stone", 7.35, 7.56, .42)]:
            f.box(name, -.04, f.length+.04, lo, hi, -d, d)
        for q in (-1, 1):
            for x in np.arange(1.5, f.length, 1.5):
                f.box("stone", x-.112, x+.112, 5.85, 7.25, q*.3, q*.369)

save(m, __file__, (204, 662), 5.31)
