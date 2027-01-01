"""61 Oxford Street, on the corner of Soho Street, 2015: shops below, and above them floors of glass that ripples like a curtain.

OSM way/565417079 gives the plan. The 1 m survey gives the terraces, which step up towards the north-east corner. One small photo shows the
building from across Oxford Street. It gives the floors, within about .6 m. NOTES.md says what is guessed. The ground is 26 m above the sea."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

STEEL, WHITE = "steel", "stone"
MATERIALS = {"glass": (0x4C6478, .15, .12), STEEL: (0xA9AEB1, .3, .4), WHITE: (0xCFCEC9, 0, .6), "panel": (0x8C8F91, 0, .8), "lead": (0x7C7E7E, 0, .9),
             "iron": (0x2A2D30, .1, .5)}
FOOT = -3
O = np.array([529620-529645, 181290-181325])
at = lambda *q: np.array(q, float)+O
PLAN = [at(*q) for q in ((15.63, 50.11), (31.08, 52.9), (44.95, 26.29), (36.54, 22.49), (40.08, 14.68), (28.59, 9.26), (22.24, 23.29), (15.16, 20.12), (11.88, 27.66), (3.2, 47.68))]
OUTLINE = s.Polygon(PLAN)
WEST, BEND, CORNER, SOUTH = PLAN[9], PLAN[0], PLAN[1], PLAN[2]
SHOP, CANOPY, BAND = 6.8, 7.9, 17.2                     # the top of the shops, of the canopy, and of the three floors over it
WAVE, SWING = 2.9, .3                                   # the length of a ripple and how far it swings


def street(inset, corner=2.2):
    """The line of both street fronts, moved in by inset, with a round corner. It runs from the west to the south."""
    line = s.LineString([WEST+(WEST-BEND)*.2, BEND, CORNER, SOUTH+(SOUTH-CORNER)*.2])
    inner = line.parallel_offset(inset+corner, "right", join_style="mitre")
    return inner.parallel_offset(corner, "left", 6)


def ripple(inset, step, swing=SWING):
    """Points along the fronts that swing in and out."""
    line = street(inset+swing)
    line = line if s.Point(line.coords[0]).distance(s.Point(WEST)) < s.Point(line.coords[0]).distance(s.Point(SOUTH)) else s.LineString(line.coords[::-1])
    out = []
    for q in np.arange(0, line.length, step):
        a, b = (np.array(line.interpolate(k).coords[0]) for k in (q, min(q+.05, line.length)))
        t = (b-a)/max(np.linalg.norm(b-a), 1e-9)
        out.append(a+np.array([-t[1], t[0]])*swing*np.cos(2*np.pi*q/WAVE))
    return out


def solid(m, name, shape, lo, hi, top="lead", under=False):
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .05:
            continue
        m.prism(name, list(part.exterior.coords)[:-1], lo, hi, top)
        if under:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = [(q[0], lo, -q[1]) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                m.add(name, [c[::-1]])


def behind(points):
    """All of the plan that lies behind a line along the fronts."""
    far = [SOUTH+np.array([-6, -60]), WEST+np.array([-60, -40])]
    return s.Polygon([*points, *far]).buffer(0)


def tier(m, inset, zone, lo, hi, far, floors=(), swing=SWING):
    """One step of the building with rippling glass. zone limits it on the plan."""
    step = WAVE/6 if not far else WAVE/2 if lo == CANOPY else WAVE*1.5
    swing = swing if step < WAVE else 0
    points = ripple(inset, step, swing)
    shape = behind(points).intersection(OUTLINE).intersection(zone)
    solid(m, "glass", shape, lo, hi)
    edge = behind(ripple(inset-.08, step, swing)).intersection(zone).intersection(OUTLINE.buffer(.05))
    solid(m, STEEL, edge, hi-.16, hi+.06, "lead", True)
    if far:
        return
    for h in floors:                                    # a dark joint at each floor
        solid(m, "iron", behind(ripple(inset-.02, WAVE/6, swing)).intersection(zone).intersection(OUTLINE.buffer(.05)), h-.05, h+.05, "iron", True)
    room = zone.intersection(OUTLINE.buffer(.05))
    for a, b, c in zip(points[::3], points[1::3], points[2::3]):
        if not room.contains(s.Point(b)):
            continue
        t = (c-a)/np.linalg.norm(c-a)
        n = np.array([-t[1], t[0]])
        solid(m, STEEL, s.Polygon([b-t*.05-n*.1, b+t*.05-n*.1, b+t*.05+n*.07, b-t*.05+n*.07]), lo, hi-.1, STEEL)


def shops(m, far):
    """Tall shop windows between white columns, below a canopy of steel in three layers."""
    line = street(.75)
    glass = behind([np.array(q) for q in line.coords] if s.Point(line.coords[0]).distance(s.Point(WEST)) < s.Point(line.coords[0]).distance(s.Point(SOUTH)) else [np.array(q) for q in line.coords[::-1]])
    solid(m, "glass", glass.intersection(OUTLINE), FOOT, SHOP+.1)
    limit = OUTLINE.union(s.LineString([WEST, BEND, CORNER, SOUTH]).buffer(.9, cap_style="flat", join_style="round"))
    for inset, lo, hi in ((-.35, 7.15, 7.5),) if far else ((-.1, SHOP, 7.1), (-.6, 7.1, 7.45), (-.3, 7.45, CANOPY)):
        solid(m, STEEL, behind(ripple(inset, WAVE/2 if far else WAVE/6, .15)).intersection(limit), lo, hi, STEEL, True)
    if far:
        solid(m, STEEL, behind(ripple(.1, WAVE/2, .15)).intersection(OUTLINE), 6.9, CANOPY, STEEL, True)
    for a, b, n in ((WEST, BEND, 4), (BEND, CORNER, 5), (CORNER, SOUTH, 9)):
        f = Front(m, a, b, at(22, 34))
        w = f.width
        for k in range(1 if a is CORNER else 0, n+1 if b is SOUTH else n):
            x = min(max(w*k/n, .3), w-.3) if b is not CORNER or k < n else w
            f.box(WHITE, x-.24, x+.24, FOOT, SHOP, -.8, -.1, (0, 1))
        if far:
            continue
        lo, hi = (0 if a is not CORNER else 1.8), (w-1.8 if b is CORNER else w)
        f.box(STEEL, lo, hi, 3.9, 4.05, -.8, -.6, (4,))
        f.box("iron", lo, hi, FOOT, .3, -.8, -.6, (0, 4))
        for x in np.arange(lo+.85, hi, 1.7):
            f.box("iron", x-.03, x+.03, .3, SHOP, -.8, -.68, (0, 1, 4))
    f = Front(m, CORNER, SOUTH, at(22, 34))             # the doors near the corner
    f.box("iron", 4.0, 6.4, 0, 3.0, -.8, -.62, (0, 4))


def build(far=False):
    m = Model(MATERIALS)
    shops(m, far)
    along = (SOUTH-CORNER)/np.linalg.norm(SOUTH-CORNER)
    west = np.array([along[1], -along[0]])
    west = west if west[0] < 0 else -west
    soho = s.LineString([CORNER, SOUTH]).buffer(7.6, cap_style="flat")
    part = lambda a, b: s.Polygon([CORNER+along*a-west*20, CORNER+along*b-west*20, CORNER+along*b+west*60, CORNER+along*a+west*60])
    # The low yards in the south, which the glass does not reach
    zone = lambda *q: s.Polygon([at(*k) for k in q])
    yards = ((zone((0, 37.5), (25.6, 26.1), (22, 15), (0, 15)), 8.0), (zone((21, 17), (28, 17.1), (34.6, 20.1), (34.6, 0), (21, 0)), 4.6), (zone((34.6, 0), (34.6, 20.1), (39.6, 24.1), (45, 16), (45, 0)), 10.0))
    low = s.union_all([q for q, _ in yards])
    for q, h in yards:
        solid(m, "panel", OUTLINE.intersection(q), FOOT, h)
    everything = OUTLINE.buffer(3).difference(low)
    tier(m, .3, everything, CANOPY, BAND, far, (11.0, 14.1))
    # The terraces step up along Soho Street towards the corner
    tier(m, .55, part(-20, 17.5), BAND, 20.5, far)
    tier(m, .8, part(-20, 13.0), 20.5, 22.4, far)
    tier(m, 1.05, part(-20, 9.5), 22.4, 24.4, far)
    tier(m, 2.6, part(17.4, 29).intersection(soho), BAND, 20.0, far)
    tier(m, 4.4, zone((-3, 31.5), (15, 33.2), (21, 35.6), (50, 35.6), (50, 60), (-3, 60)), 20.4, 27.4, True, swing=0)
    solid(m, "panel", OUTLINE.intersection(s.Polygon([at(*q) for q in ((8, 40), (23, 43), (28, 36.5), (15, 34))])), 27.3, 29.3)
    # Plain walls to the west and the south, inside the line of the plan
    for a, b in zip(PLAN[2:], PLAN[3:]):            # the plan runs clockwise
        f = Front(m, a, b, (a+b)/2+np.array([(b-a)[1], -(b-a)[0]]))
        if low.buffer(.5).contains(s.LineString([a, b])):
            continue
        shape = s.box(.7 if a is SOUTH else 0, FOOT, f.width-(.7 if b is WEST else 0), BAND-.2)      # the glass lies behind the plan
        for part in s.get_parts(low.intersection(s.LineString([a, b]))):    # no high wall at the yards
            k = [f.along@(np.array(q)-a) for q in part.coords]
            shape = shape.difference(s.box(min(k), FOOT, max(k), BAND))
        f.relief("panel", shape, 0, .03, "none")
        if f.width > 6 and not far:
            n = round(f.width/3.4)
            for j in range(n):
                for h in (8.6, 11.7, 14.8):
                    c = f.width*(j+.5)/n
                    f.relief("glass", s.box(c-.8, h, c+.8, h+1.7).intersection(shape), .05, .05, "none")
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "61-oxford-street.glb")
    build(True).save(here / "61-oxford-street-far.glb")
