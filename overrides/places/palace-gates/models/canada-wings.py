"""Stone lamp piers and outer bays of Canada Gate. Dimensions scaled from the full frontal view."""

from ironwork import Model, PALETTE, courses, frame, gilt_gate, save, state_lamp, statue

m = Model(PALETTE)
f = frame(m, (100.68, 813.77), (.8445, .5356))
for q in (-1, 1):
    y = 5.65
    x = 5.96*q
    courses(f, x, y, [("course", .62, -3, .33), ("stone", .57, .33, .68), ("stone", .525, .68, 4.16),
                      ("course", .58, 4.16, 4.25), ("carving", .71, 4.25, 4.4), ("stone", .5, 4.4, 4.51)])
    for a in (-.405, .405):
        f.box("carving", x+a-.04, x+a+.04, y+.68, y+4.16, .512, .57)
    state_lamp(f, x, y+4.51)
    gilt_gate(f, q*6.47, q*9.37, y+.045)
    x = 10.19*q
    courses(f, x, y, [("course", .965, -3, .39), ("stone", .9, .39, .62), ("stone", .84, .62, 5.12),
                      ("carving", .893, 5.12, 5.25), ("stone", .943, 5.25, 5.42),
                      ("course", 1.02, 5.42, 5.55), ("carving", 1.065, 5.55, 5.66),
                      ("stone", .823, 5.66, 5.99), ("carving", .72, 5.99, 6.09)])
    for a in (-.58, .58):
        f.box("carving", x+a-.048, x+a+.048, y+.62, y+5.13, .813, .93)
    for h in (2.78, 3.53):
        f.bump("carving", x, y+h, .31, .833, .12, 7)
        f.box("carving", x-.34, x+.34, y+h+.19, y+h+.3, .82, .983)
    f.garland("carving", x-.4, x+.4, y+4.5, .29, .84, .105)
    f.box("carving", x-.44, x+.44, y+4.54, y+4.81, .832, .966)
    statue(f, x, y+6.09, -q)
save(m, __file__, (101, 814), 6.32)
