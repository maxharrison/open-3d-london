"""The O2, Greenwich. Bearings run anticlockwise from east.
The centre fitted to the OSM mast ring is E539133.2 N180124.4.
"""
from pathlib import Path

import numpy as np
import shapely as s
from scipy.interpolate import PchipInterpolator
from scipy.spatial import Delaunay

from kit import Model, Wall

MATERIALS = {"fabric": (0xF4F3ED, 0, .8), "mast": (0xE6A739, .18, .52),
             "steel": (0xB4BBC2, .3, .5), "frame": (0x34435C, .2, .55),
             "dark": (0x2B343D, .2, .35), "wire": (0x8C8B85, .18, .6),
             "shade": (0x777F89, .2, .6), "lining": (0xD0D1CE, 0, .78)}
# The wall under the roof edge is not called glass, because the viewer would mirror houses in it.
# Centres of ways 151983290 to 151983301, in order, from the fitted centre.
DRUMS = [(-152.99, 81.28), (47.95, 166.46), (120.65, -125.05), (-47.73, -167.11),
         (147.28, 91.87), (-168.15, -42.11), (153.23, -81.47), (168.41, 41.95),
         (-146.92, -92.16), (6.13, -173.52), (-5.93, 173.19), (-120.22, 124.70)]
UP = np.array([0., 1., 0.])
MASTS = 8 + np.arange(12) * 30
# Heights from the 1 m survey, in metres above the ground at 5.5 m. The cloth is (distance from the middle, height).
CLOTH = PchipInterpolator(*np.array([
    (0, 48.4), (21, 47.7), (33, 46.7), (39, 46.2), (45, 45.2), (57, 43.4), (69, 41.2), (81, 38.4), (93, 35.4), (105, 32),
    (117, 28.2), (129, 23.7), (141, 18.7), (147, 15.9), (153, 13.1), (159, 10.1), (163, 7.95), (167, 5.9), (171, 3.75), (175, 1.7)]).T)
# The climbing path, from the middle down to each side: the bearing, then (distance, height).
PATHS = {113: [(5, 53.2), (20, 52.2), (40, 51.2), (60, 47.5), (80, 43.2), (100, 37.9), (120, 31.1), (140, 22.5), (158, 12.4), (181, 0)],
         -67: [(5, 53.2), (20, 52.2), (40, 51.2), (60, 47.5), (80, 43.2), (100, 37.9), (120, 31.1), (140, 22.7), (170, 7.6), (176.5, 7.6)]}
MAST_TOP, DRUM_TOP = 96, 21.2
PLANT = [16.3, 18.8, 16.7, 16.4, 18.8, 20.7, 19, 19, 20.7, 16, 18.8, 16.3]     # The machinery inside each drum
VENT, VENT_SIZE = np.array([-74.8, 0, 95]), np.array([25.8, 1, 23.2])


def radial(angle):
    a = np.radians(angle)
    return np.stack([np.cos(a), np.zeros_like(a), -np.sin(a)], axis=-1)


def ring(n, r, h, offset=0):
    return radial(offset + np.arange(n) * 360 / n) * r + h * UP


def strip(m, name, low, high):
    """Join two rings, anticlockwise as seen from above."""
    a, b = np.roll(low, -1, 0), np.roll(high, -1, 0)
    m.add(name, np.concatenate([np.stack([low, a, b], 1), np.stack([low, b, high], 1)]))


def solid(m, name, rows, under=True):
    for low, high in zip(rows, rows[1:]):
        strip(m, name, low, high)
    for row in (rows[0][::-1], rows[-1])[not under:]:
        m.add(name, [[row[0], a, b] for a, b in zip(row[1:-1], row[2:])])


def rod(m, name, a, b, width):
    axis = b - a
    u = np.cross(axis, UP)
    u *= width * 2/3 / np.linalg.norm(u)
    v = np.cross(axis, u) / np.linalg.norm(axis)
    section = np.array([u, -.5*u + .866*v, -.5*u - .866*v])
    solid(m, name, [a + section, b + section])


def height(r):
    return CLOTH(r)


def eaves(m, far):
    # One large and one small arch per mast. The small arch turns sharply
    # back into the roof between the two low anchor pads.
    profile = [(-15, 164.5), (-12.5, 174.5), (-10.5, 174), (-5, 162.5), (5, 162.5), (10.5, 174), (12.5, 174.5)]
    if not far:
        for sign in (-1, 1):
            profile.extend((sign*a, r) for a, r in
                           [(14, 165.2), (13, 167.3), (12.6, 170.5), (7.5, 166.8), (2.5, 160.5)])
        profile.append((0, 159.9))
    da, r = np.array(sorted(profile)).T
    if not far:
        # Round the folds beside the arches.
        fine = np.sort(np.concatenate([da, [-9, -7.8, -6.3, -3.8, 3.8, 6.3, 7.8, 9]]))
        around = [np.concatenate([v[-3:] - 30*k, v, v[:3] + 30*k]) for v, k in ((da, 1), (r, 0))]
        da, r = fine, PchipInterpolator(*around)(fine)
    angles = (MASTS[:, None] + da).ravel()
    rays = radial(angles)
    r = np.tile(r, 12)[:, None]
    y = height(r)          # The cloth runs on down to its edge without a bend.
    lip = rays * r + y * UP
    spring = 155 * rays + height(155) * UP
    wall = 155 * rays + (height(155) - .85) * UP
    base = 155 * rays - 3 * UP
    strip(m, "fabric", lip, spring)
    strip(m, "lining", lip - .65*UP, lip)
    strip(m, "shade", wall, lip - .65*UP)
    strip(m, "dark", base, wall)
    if not far:
        for h in (3.2, 6.4, 9.6):
            strip(m, "shade", ring(96, 155.15, h), ring(96, 155.15, h+.18))
        for a in np.arange(0, 360, 1.5):
            strip_points = 155.12 * radial(np.array([a-.04, a+.04]))
            p, q = strip_points
            m.add("steel", [[p, q, q+10.7*UP], [p, q+10.7*UP, p+10.7*UP]])
    return spring, base


def roof(m, far):
    spring, base = eaves(m, far)
    # Triangulate in plan, normalised so the vent rim is a circle.
    # The empty circumcircle leaves its boundary intact in both meshes.
    centre, scale = VENT, VENT_SIZE
    hole = centre + ring(12 if far else 32, 1, 0) * scale
    radius = np.linalg.norm(hole, axis=1)
    hole[:, 1] = height(radius)
    # People walk on the roof of the simple file. Its flat faces cut below the round cloth, so its points lie a little above the cloth.
    rings = [(32, 12), (57, 20), (82, 27), (107, 32), (131, 36)] if far else [(r, 144) for r in (16, 38, 58, 78, 102, 126, 142)]
    cloud = [np.array([[0, height(0), 0]]), spring, hole]
    for r, n in rings:
        row = ring(n, r, height(r), 10.5)
        row[:, 1] += .2 if far else np.where(np.arange(n) % 2, -.15, .15) * r/155
        d = ((row - centre)/scale)[:, [0, 2]]
        cloud.append(row[np.linalg.norm(d, axis=1) > 1.09])
    points = np.concatenate(cloud)
    plan = ((points - centre)/scale)[:, [0, 2]] * [1, -1]
    faces = Delaunay(plan).simplices
    on_rim = np.isclose(np.linalg.norm(plan, axis=1), 1)
    m.add("fabric", points[faces[~on_rim[faces].all(1)]])
    foot = hole.copy()
    foot[:, 1] = -3
    strip(m, "lining", hole, foot)
    floor = s.Polygon(base[:, [0, 2]], [foot[:, [0, 2]]])
    for t in s.get_parts(s.constrained_delaunay_triangles(floor)) if not far else ():
        m.add("frame", [[x, -3, z] for x, z in list(s.geometry.polygon.orient(t).exterior.coords)[:3]])
    # The raised cap over the middle ring, then the platform and the path across the crown on the line of
    # ways 168484527 and 195459791. The path hangs about 4.5 m above the cloth.
    n = 10 if far else 36
    solid(m, "fabric", [ring(n, r, h) for r, h in [(16.8, 47.8), (15, 49), (13, 49.5), (6, 50)]], not far)
    solid(m, "frame", [ring(n//3 + 2, r, h) for r, h in [(3, 51.5), (6.6, 53.6), (6.6, 53.9)][::2 if far else 1]])
    for a, points in PATHS.items():
        path = [radial(a)*r + (h-.2)*UP for r, h in points]
        for p, q in zip(path, path[1:]):
            if far:                             # without the hidden ends
                side, up = radial(a + 90) * 3.3, .2*UP
                m.hexa("lining", [c + x*side + y*up for c in (p, q) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 1))
            else:
                m.beam("lining", p, q, 6.6, .4, UP)
    end = radial(-67)
    for r in (170.5, 176):
        for side in (-3, 3):
            p = end*r + radial(23)*side
            m.beam("frame", p - 3*UP, p + 7.3*UP, .5, .5, end)
    if far:
        return
    rim = centre + (hole-centre)*[.977, 1, .977]
    strip(m, "steel", hole, rim)
    strip(m, "shade", rim, rim - .6*UP)
    for p in rim[::2]:
        m.beam("shade", p*[1, 0, 1], p, .4, .4, radial(0))
    for a in np.arange(10.5, 370, 5):
        tangent = radial(a+90) * .14
        last = None
        for r in [row[0] for row in rings] + [155]:
            p = radial(a)*r + (height(r)+.15*r/155+.09)*UP
            if np.linalg.norm(((p-centre)/scale)[[0, 2]]) < 1.09:
                last = None
                continue
            if last is not None:
                m.add("steel", [[last-tangent, p-tangent, p+tangent],
                                [last-tangent, p+tangent, last+tangent]])
            last = p
    # Dark struts carry the cables above the cloth, in rings (20 and 25).
    for k, a in enumerate(np.arange(10.5, 370, 5)):
        for r in (38, 58, 78, 102, 126, 142):
            if r < 60 and k % 2:
                continue
            p = radial(a)*r + height(r)*UP
            if np.linalg.norm(((p-centre)/scale)[[0, 2]]) > 1.09:
                foot, tip = p + ring(3, .3, -.1, a), p + 1.5*UP
                m.add("frame", [[u, v, tip] for u, v in zip(foot, np.roll(foot, -1, 0))])


def mast(m, a, far):
    # In 22 and 25 the outermost uprights move out about 20 m in 67 m. The mast is drawn to 100 m and pressed to its height.
    direction = radial(a)

    def axis(h):
        h = h if h < 34 else 34 + (h-34) * (MAST_TOP-34)/66
        return direction * (107 + .30*(h-34)) + h*UP

    if far:
        rows = [axis(h) + ring(3, r, 0, a) for h, r in [(25, 2.1), (48, 2.7), (100, .6)]]
        strip(m, "mast", rows[0], rows[1])
        strip(m, "mast", rows[1], rows[2])
        return
    # Six longitudinal tubes and triangular-section hoops, as in 01.
    profile = [(27, 1.43), (45, 1.92), (62, 1.77), (80, 1.30), (96, .65)]
    for along in radial(a + np.arange(6)*60):
        solid(m, "mast", [axis(h) + r*along + ring(3, .21, 0, a) for h, r in profile])
    for h in np.linspace(34, 95, 21):
        r = np.interp(h, *zip(*profile))
        rows = [axis(h) + ring(6, r+dr, dy, a) for dr, dy in [(.12, -.15), (.12, .15), (-.18, 0)]]
        for lo, hi in zip(rows, rows[1:]+rows[:1]):
            strip(m, "mast", lo, hi)
    solid(m, "mast", [axis(h) + ring(6, r, 0, a) for h, r in
                      [(95.6, .8), (96.4, 1.23), (97.6, 1.23), (98, .46), (100, .31)]])
    # The dark ladder inside the yellow foot.
    solid(m, "shade", [axis(h) + ring(4, r, 0, a) for h, r in [(30, .75), (40, .8)]])
    for d in radial(a + 45 + np.arange(4)*90):
        rod(m, "mast", axis(0) + d*6, axis(28) + d, .75)
    for offset in (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5):
        ray = radial(a+offset)
        for r in (38, 78, 126):
            p = r*ray + height(r)*UP
            if np.linalg.norm(((p-VENT)/VENT_SIZE)[[0, 2]]) > 1.04:
                rod(m, "wire", axis(97), p + .1*UP, .1)
    for offset in (-11.5, 11.5):
        rod(m, "wire", axis(97), 181*radial(a+offset), .1)


def drum(m, x, north, plant, far):
    c = np.array([x, 0, -north])
    n = 6 if far else 16

    def rim(h):
        return c + ring(n, 7.25, h)
    for v in radial(45 + np.arange(4)*90):
        leg = c + 4.8*v
        strip(m, "frame", *(leg + ring(3 if far else 4, .74, h) for h in (-3, 4.6)))
    if far:
        solid(m, "shade", [rim(4.4), rim(DRUM_TOP)], False)
        return
    # An open cage of upright slats round the plant, in three tiers. The middle one is half closed (43).
    core = [c + ring(8, 5.5, h) for h in (4.8, plant)]
    solid(m, "shade", core)
    solid(m, "frame", [rim(4.2), rim(4.75)])
    for h in (9.5, 15.3, DRUM_TOP-.4):
        rows = [c + ring(n, r, y) for r, y in ((7.42, h), (7.42, h+.4), (7, h+.4), (7, h))]
        for lo, hi in zip(rows, rows[1:]+rows[:1]):
            strip(m, "frame", lo, hi)
    slats = c + ring(36, 7.22, 0)
    for k, p in enumerate(slats):
        for lo, hi in ((4.7, 9.55), (9.85, 15.35), (15.65, DRUM_TOP-.35)):
            w = .3 if lo != 9.85 or k > 17 else .5
            base = p + ring(3, w/1.7, 0, 10*k)
            strip(m, "steel" if w < .4 else "shade", base + lo*UP, base + hi*UP)


def vent(m, far):
    """The two oval white funnels of the tunnel vent, ways 1203940978 and 1203940979, on their flared feet."""
    for x, north, east, along, foot, top in ((-72, -97, 3.1, 6.2, 10.5, 28), (-80.3, -96.8, 3.3, 5.4, 8.4, 15.9)):
        # Part of the full size, metres added by the foot, and height.
        rows = [(1, 0, -3), (1, 0, top)] if far else [
            (1, 9, -3), (1, 8.5, 1), (1, 6, foot/2), (1, 3.6, .72*foot), (.95, 1.8, foot), (.9, .3, .55*top), (.92, 0, .82*top), (1, 0, top)]
        solid(m, "lining", [np.array([x, 0, -north]) + ring(5 if far else 20, 1, 0) * [east*k + d, 0, along*k + .6*d] + h*UP
                            for k, d, h in rows])


def entrance(m, far):
    # The three footways across Peninsula Square meet the doors at E539232 N179998.
    d = radial(-52)[[0, 2]] * [1, -1]
    f = Wall(m, (0, 0), (-d[1], d[0]), -d)
    f.box("dark", -14, 14, -3, 10.5, 153, 157.5)
    f.box("frame", -12, 12, 5, 5.65, 157, 160.5)
    if not far:
        for x in range(-14, 15, 2):
            f.box("steel", x-.08, x+.08, 0, 10.6, 157.45, 157.7)
        for h in (3.2, 7.8, 10.4):
            f.box("frame", -14, 14, h, h+.18, 157.4, 157.75)
        arch = [(5*np.cos(t), 5.6 + 3.5*np.sin(t)) for t in np.linspace(0, np.pi, 11)]
        for p, q in zip(arch, arch[1:]):
            f.beam("frame", p, q, .32, .45, 157.86)


for far in (False, True):
    m = Model(MATERIALS)
    roof(m, far)
    for a in MASTS:
        mast(m, a, far)
    for (x, north), plant in zip(DRUMS, PLANT):
        drum(m, x, north, plant, far)
    vent(m, far)
    entrance(m, far)
    for parts in m.tris.values():
        for part in parts:
            part += [-1.8, 0, 1.6]
    m.save(Path(__file__).with_name("the-o2-far.glb" if far else "the-o2.glb"))
