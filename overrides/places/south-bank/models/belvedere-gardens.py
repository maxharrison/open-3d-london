"""Two apartment blocks with green glass balconies and a recessed link."""
from place import build


def blocks(m):
    m.prism("stone", [(-5, 30), (19, 21), (10, -6), (13, -7), (5, -30),
                      (-19, -22), (-15, -10), (-18, -9)], -4, 3.8, "roof")
    m.apartments([(-5.3, 29.7), (-12.6, 7.6), (12, -.5), (19.4, 21.5)], 71.6, 21, 7)
    m.apartments([(-10.9, .7), (13.1, -7.2), (5.4, -30.2), (-18.6, -22.3)], 39, 12, 7)
    m.office([(.4, -3), (2.4, 2.7), (8.6, .6), (6.6, -5.1)], 25, 7, [0, 2], "dark")


build(__file__, blocks)
