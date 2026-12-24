"""Canada Gate, three central bays. The middle pair opens into Green Park."""

import numpy as np
from ironwork import Model, PALETTE, courses, foil, frame, gilt_gate, ribbon, save, state_lamp

m = Model(PALETTE)
f = frame(m, (100.68, 813.77), (.8445, .5356))
for q in (-1, 1):
    x, y = q*2.42, 5.77
    courses(f, x, y, [("iron", .475, -3, .32), ("gold", .42, .32, .38), ("iron", .386, .38, 3.91),
                      ("gold", .435, 3.91, 3.99), ("iron", .52, 3.99, 4.18), ("gold", .53, 4.18, 4.23),
                      ("iron", .38, 4.23, 4.45)])
    for a in (-.285, .285):
        f.box("gold", x+a-.02, x+a+.02, y+.38, y+3.91, -.397, .397)
    for z in np.arange(.5, 3.84, .29):
        for d in (-.401, .401):
            ribbon(f, "gold", [(x-.13, y+z), (x, y+z+.145), (x+.13, y+z)], .035, d)
    state_lamp(f, x, y+4.45)
    gilt_gate(f, q*2.79, q*5.45, 5.73)
    # The central gate has a higher arch. The top rises towards each free end.
    g = frame(m, f.a+q*f.along*2.01, -f.out+q*.065*f.along)
    for h in (.16, .83, .97, 2.94):
        g.box("iron", 0, 2, y+h-.04, y+h+.04, -.074, .074)
    for k in range(13):
        a = k/6
        h = y+3.87+.94*(.5-.5*np.cos(a*np.pi/2))
        g.box("iron", a-.025, a+.025, y+.13, h, -.03, .03, (0, 1))
        foil(g, "gold", [(a-.058, h-.17), (a+.058, h-.17), (a, h-.045)], .062)
    for a in (.07, 1.93):
        g.box("iron", a-.07, a+.07, y+.12, y+3.9+.94*(a>1), -.08, .08)
        for h in np.arange(.28, 3.94, .21):
            foil(g, "gold", [(a-.05, y+h), (a, y+h+.072), (a+.05, y+h), (a, y+h-.072)], .09)
    for h, name, r in [(3.85, "iron", .14), (3.93, "gold", .05)]:
        ribbon(g, name, [(a, y+h+.94*(.5-.5*np.cos(a*np.pi/2))) for a in np.linspace(0, 2, 9)], r, .042)
    for k in range(8):
        a = k*np.pi/8
        ribbon(g, "gold", [(1.95, y+3.7), (1.95-.67*np.sin(a), y+3.7+.83*np.cos(a)),
                           (1.95-.89*np.sin(a), y+3.7+.85*np.cos(a))], .044, .11)
save(m, __file__, (101, 814), 6.32)
