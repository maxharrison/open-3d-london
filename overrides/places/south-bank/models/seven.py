"""Seven. The survey predates the tower. Height follows OSM, bays estimated."""
from place import build


def tower(m):
    ring = [(-.9, 34.5), (-2.3, 21.1), (-8.8, -9), (-18.8, -6.7),
            (-23.8, -18.7), (5.8, -28.6), (16.7, 27.8)]
    m.office(ring, 50, 15, range(7), "stone")
    for f in m.faces(ring)[4:]:
        for z in range(5, 49, 3 if not m.far else 9):
            f.box("stone", 0, f.length, z, z + .25, .25, .83)
            if not m.far:
                f.box("green", 0, f.length, z + .25, z + 1.22, .71, .79)


build(__file__, tower)
