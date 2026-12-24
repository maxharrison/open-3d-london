"""Tower Bridge in metres across and along the roadway, north positive.
The centre and the slope of the axes come from the deck and the two OSM towers.
Heights are absolute, including the level of the road in the deck survey."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"stone:granite": (0xB4AA9B, 0, .85), "stone": (0xDCD2BC, 0, .8),
             "slate": (0x636973, .12, .72), "lead": (0x35444F, .15, .36),
             "gold": (0xEDB951, .38, .38), "blue": (0x268DBB, .23, .5),
             "navy": (0x1C4875, .2, .5), "white": (0xECECE3, .12, .6)}
SIDES = (-1, 1)


def save(script, build):
    path = Path(script)
    for far in (False, True):
        m = Model(MATERIALS)
        build(m, far)
        # From the bascule joint at 533671.27, 180264.85 to British National Grid.
        c, t = .93167336, .36329705
        for name, parts in m.tris.items():
            if parts:
                v = np.concatenate(parts)
                v = v @ [[c, 0, t], [0, 1, 0], [-t, 0, c]] + [.27, 0, .15]
                m.tris[name] = [v]
        m.save(path.with_name(path.stem + ("-far" if far else "") + ".glb"))


def front(m, x, y, dx, dy):
    """A facade with its origin on the centre line and its normal pointing out."""
    return Front(m, (x, y), (x + dx, y + dy), (x + dy, y - dx))


def solid(f, material, shape, back, face):
    """Close the back of an extrusion too, including the soffit through an arch."""
    f.relief(material, shape, back, face)
    for p in s.get_parts(shape):
        tris = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3]
                for q in s.get_parts(s.constrained_delaunay_triangles(p))]
        v = f.map(np.array(tris), back)
        f.m.add(material, v if f.flip else v[:, ::-1])


def loft(m, name, rings):
    """Closed solid through convex rings in plan, in anticlockwise order."""
    rows = [np.array([(x, h, -y) for x, y in ring]) for h, ring in rings]
    for a, b in zip(rows, rows[1:]):
        c, d = np.roll(a, -1, 0), np.roll(b, -1, 0)
        m.add(name, np.concatenate((np.stack([a, c, d], 1), np.stack([a, d, b], 1))))
    for r in (rows[0][::-1], rows[-1]):
        m.add(name, [[r[0], r[i], r[i+1]] for i in range(1, len(r)-1)])


def drum(m, name, x, y, profile, sides=12):
    a = (np.arange(sides) + .5) * 2 * np.pi / sides
    loft(m, name, [(h, zip(x + r*np.cos(a), y + r*np.sin(a))) for r, h in profile])


def hip(m, x, y, profile):
    loft(m, "slate", [(h, [(x-w, y-d), (x+w, y-d), (x+w, y+d), (x-w, y+d)]) for w, d, h in profile])


def arch(r, spring, rise, n):
    """A low four-centred arch, with a short point where the quadrants meet."""
    a = np.linspace(0, np.pi, n+1)
    return s.Polygon([(-r, 0), (r, 0), *zip(r*np.cos(a), spring + rise*np.sin(a)**.81*(1-.065*abs(np.cos(a))))])


def flat(f, name, shape, d):
    f.relief(name, shape, d, d, "none")


def lights(f, c, width, lo, hi, count, d, pointed=True):
    """Stone window surround with recessed lancets and a shared transom."""
    step = width / count
    holes = []
    for x in c + (np.arange(count) - (count-1)/2)*step:
        r = step*.39
        if pointed:
            p = s.Polygon([(x-r, lo), (x+r, lo), (x+r, hi-r), (x+.68*r, hi-.36*r),
                           (x, hi), (x-.68*r, hi-.36*r), (x-r, hi-r)])
        else:
            p = s.box(x-r, lo, x+r, hi)
        holes.append(p)
        flat(f, "lead", p, d+.025)
    w = width/2 + .12
    frame = s.box(c-w, lo-.12, c+w, hi+.13)
    f.relief("stone", frame.difference(s.union_all(holes)), d, d+.21)
    h = lo + (hi-lo)*.61
    f.box("stone", c-w, c+w, h-.075, h+.075, d+.04, d+.23, (4,))
    f.box("stone", c-w-.11, c+w+.11, lo-.24, lo-.1, d-.03, d+.32, (4,))


def finial(f, x, d, h, r, height, name="stone"):
    f.lathe(name, x, d, [(r*a, h+height*b) for a, b in
                         ((.54, 0), (1, .36), (.37, .5), (.5, .77), (.04, 1))], 5)


def wall(m, name, line, width, bottom, top):
    """A closed wall along a parapet line in plan."""
    shape = s.LineString(line).buffer(width/2, join_style="mitre", cap_style="flat")
    m.prism(name, shape.exterior.coords[:-1], bottom, top)
    bottom_faces = m.tris[name][-1][:, ::-1].copy()
    bottom_faces[..., 1] = bottom
    m.add(name, bottom_faces)
