"""The dark slatted enclosure behind the main entrance of Old Street station. The outline is OSM way/157247473. The
height of 3.6 m is an estimate from two photos. The roof is a guess."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

# Metres to the east and north of E532763 N182479.
OUTLINE = [(13.2, -8.6), (6.4, 13.6), (-11.9, 8.0), (-5.2, -14.2)]
HEIGHT, RADIUS, PITCH = 3.6, 1.2, .42

shape = s.Polygon(OUTLINE).buffer(-RADIUS, join_style="mitre").buffer(RADIUS, quad_segs=3)
for name in ("enclosure", "enclosure-far"):
    m = Model({"wall": (0x17181a, .2, .7), "slat": (0x2a2c2f, .4, .5), "roof": (0x55585a, 0, .95)})
    m.prism("wall", shape.buffer(-.1).exterior.coords[:-1], -1.5, HEIGHT - .25, "roof")
    m.prism("wall", shape.exterior.coords[:-1], -1.5, .35)
    line = shape.exterior
    for at in np.arange(0, line.length, PITCH) if name == "enclosure" else ():
        a, b = (np.array(line.interpolate(at + step).coords[0]) for step in (-.05, .05))
        out = np.array([b[1] - a[1], a[0] - b[0]]) / np.linalg.norm(b - a)
        if not shape.contains(s.Point(*(a - out * .3))):
            out = -out
        c = (a + b) / 2 - out * .07
        m.beam("slat", (c[0], .35, -c[1]), (c[0], HEIGHT, -c[1]), .15, .14, (out[0], 0, -out[1]))
    m.save(Path(__file__).with_name(f"{name}.glb"))
