"""Westminster Bridge. x runs towards Lambeth, heights are metres OD.
The six projections on the LiDAR rim locate the cutwaters. Photo 34 gives
the rise and ring depth against the two central spans, 31 the pier profile.
"""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"iron": (0x9DAE9B, .14, .6), "green": (0x637660, .18, .58),
             "stone": (0xC2B4A2, 0, .83), "stone:base": (0x695F55, 0, .93),
             "gold": (0xEEB844, .35, .4), "lead": (0x20252A, .18, .6),
             "lantern": (0xCFDDCB, .06, .41), "white": (0xF5F0DA, .12, .6)}
SIDES = (-1, 1)
PIERS = (-121.35, -93.35, -57.8, -19.9, 19.55, 57.55, 93.1, 121.7)
SPRING = 4.42
ORIGINS = [(530356, 179664), (530387, 179663), (530424, 179663), (530463, 179662),
           (530502, 179661), (530538, 179661), (530570, 179660)]


def road(x):
    # Sampled at the edge of the generated deck of relation/19306462.
    return np.interp(x, [-126, -109, -94, -79, -60, -45, -30, -20, -10, 0,
                         10, 20, 30, 40, 54, 69, 84, 103, 118, 127],
                     [8.77, 9.14, 9.46, 9.75, 10.07, 10.26, 10.41, 10.48, 10.524, 10.544,
                      10.535, 10.497, 10.436, 10.34, 10.156, 9.91, 9.638, 9.27, 8.955, 8.74])


def solid(f, name, shape, back, face):
    """Close the rear of the extrusion, as on Tower Bridge."""
    f.relief(name, shape, back, face)
    tris = [np.asarray(s.geometry.polygon.orient(p).exterior.coords)[:3]
            for p in s.get_parts(s.constrained_delaunay_triangles(shape))]
    v = f.map(np.array(tris), back)
    f.m.add(name, v if f.flip else v[:, ::-1])


def block(m, name, plan, bottom, top):
    m.prism(name, plan, bottom, top)
    base = m.tris[name][-1][:, ::-1].copy()
    base[..., 1] = bottom
    m.add(name, base)


def lamp(f, x, h):
    """Clustered standard, pierced bracket and three lanterns, photos 12 and 19."""
    def turn(name, dx, profile, sides=8, d=13.65):
        f.lathe(name, x+dx, d, [(r, h+z) for r, z in profile], sides)

    turn("green", 0, [(.38, 1.44), (.38, 1.61), (.32, 1.69), (.32, 1.8),
                      (.19, 1.93), (.122, 2.14), (.106, 3.3), (.14, 3.33),
                      (.14, 3.41), (.245, 3.46), (.26, 3.53), (.225, 3.59)])
    turn("gold", 0, [(.225, 3.58), (.206, 3.65)])
    for dx, d in ((-.265, 0), (.265, 0), (0, -.265), (0, .265)):
        turn("green", dx, [(.147, 1.44), (.147, 1.67), (.114, 1.75), (.114, 1.91),
                           (.139, 1.95), (.088, 2.01), (.088, 2.51), (.147, 2.55),
                           (.147, 2.6), (.04, 2.73)], 6, 13.65+d)
        turn("gold", dx, [(.152, 2.59), (.152, 2.63)], 6, 13.65+d)
        turn("gold", dx, [(.04, 2.7), (.068, 2.77), (.012, 2.86)], 5, 13.65+d)

    # Bowed arms with a gold bead on each lower edge and a pierced rose.
    arm = np.array([(0, 3.55), (.052, 3.81), (.142, 4), (.29, 4.15), (.496, 4.25),
                    (.77, 4.285), (.77, 4.411), (.51, 4.44), (.319, 4.52),
                    (.177, 4.65), (.078, 4.85), (.055, 5)])
    void = np.array([(0, 3.868), (.122, 4.076), (.286, 4.246), (.513, 4.36),
                     (.31, 4.424), (.14, 4.563), (0, 4.747)])
    mirror = np.array([-1, 1])
    bracket = s.Polygon(np.vstack([arm, arm[:0:-1]*mirror])+[x, h],
                        [np.vstack([void, void[-2:0:-1]*mirror])+[x, h]])
    solid(f, "green", bracket, 13.565, 13.735)
    rose = s.Point(x, h+4.316).buffer(.355, quad_segs=5)
    petals = [s.Point(x+u, h+4.316+v).buffer(.112, quad_segs=3)
              for u, v in ((-.173, 0), (.173, 0), (0, -.173), (0, .173))]
    rosette = rose.difference(s.union_all(petals))
    for side, d in ((f, 13.74), (Front(f.m, (0, 0), (1, 0), f.out), -13.56)):
        side.relief("gold", rosette, d, d, "none")
        for q in SIDES:
            curve = arm[:6]*[q, 1]+[x, h]
            trim = s.Polygon(np.vstack([curve, curve[::-1]+[q*.031, -.051]]))
            side.relief("gold", trim, d, d, "none")
            for u, v in curve[1:]:
                drop = s.Polygon([(u, v), (u+q*.102, v-.044), (u+q*.066, v-.115), (u+q*.027, v-.088)])
                side.relief("gold", drop, d, d, "none")

    for dx, z in ((-.78, 4.325), (0, 4.94), (.78, 4.325)):
        turn("green", dx, [(.075, z-.09), (.147, z-.04), (.147, z+.022), (.095, z+.06)])
        turn("lead", dx, [(.09, z+.05), (.225, z+.18), (.225, z+.21), (.212, z+.21)])
        # Dark margins between the pale panes follow the taper of the cage.
        angles = np.arange(8)*np.pi/4
        rows = [np.array([f.at(x+dx+r*np.cos(t), h+z+y, 13.65+r*np.sin(t)) for t in angles])
                for r, y in ((.218, .205), (.287, .756))]
        low, high = rows
        for name, left, right in (("lead", 0, .14), ("lantern", .14, 1)):
            a, b, c, e = [row+(np.roll(row, -1, 0)-row)*t for row, t in
                          ((low, left), (low, right), (high, right), (high, left))]
            v = np.concatenate([np.stack([b, a, e], 1), np.stack([b, e, c], 1)])
            f.m.add(name, v[:, ::-1] if f.flip else v)
        turn("lead", dx, [(.28, z+.748), (.301, z+.748), (.303, z+.81), (.146, z+.91), (.066, z+.95)])
        turn("gold", dx, [(.308, z+.809), (.272, z+.838)])
        turn("gold", dx, [(.052, z+.936), (.076, z+1.012), (.015, z+1.112)], 6)


def masonry(f, x, h):
    """Half octagonal shafts, sloping water table, string and projecting cornice."""
    def ring(w, d, z):
        return np.array([f.at(x+u*w, z, 12.98+v*d) for u, v in
                         ((-1, 0), (-1, .52), (-.43, 1), (.43, 1), (1, .52), (1, 0))])

    rows = [ring(*p) for p in [(1.48, 2.87, SPRING-.06), (1.07, 1.66, SPRING+.57),
              (1.07, 1.66, 6.32), (1.19, 1.82, 6.42), (1, 1.62, 6.79),
              (1, 1.62, h-.64), (1.22, 1.85, h-.45), (1.1, 1.73, h-.28),
              (1.1, 1.73, h+1.13), (1.25, 1.89, h+1.23), (1.08, 1.7, h+1.46)]]
    for a, b in zip(rows, rows[1:]):
        v = np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)])
        f.m.add("stone", v[:, ::-1] if f.flip else v)
    cap = rows[-1]
    v = np.array([[cap[0], cap[i], cap[i+1]] for i in range(1, 5)])
    f.m.add("stone", v[:, ::-1] if f.flip else v)
    f.box("stone", x-1.07, x+1.07, h-.5, h+1.46, 12.94, 12.99, (0, 2))
    f.box("stone:base", x-.83, x+.83, h+.29, h+1.15, 12.92, 13, (0, 1, 2, 3, 5))
    lamp(f, x, h)


def foil(count, offset, radius, steps):
    """Outline of intersecting circular lobes. Start each arc at its cusp."""
    sweep = np.pi/count + np.arcsin(offset*np.sin(np.pi/count)/radius)
    arc = np.linspace(-sweep, sweep, steps, endpoint=False)
    axes = np.pi/2 + np.arange(count)[:, None]*2*np.pi/count
    ring = offset*np.exp(1j*axes) + radius*np.exp(1j*(axes+arc))
    return np.column_stack([ring.real.ravel(), ring.imag.ravel()])


def strip(a, b):
    """Join two ordered rings. Each row is a point in three dimensions."""
    c, d = np.roll(a, -1, 0), np.roll(b, -1, 0)
    return np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, b], 1)])


def casting():
    # One trefoil, with a straight bore and bevels rolling out to a shared
    # ridge. The outer lobes meet the next casting at its widest point.
    inside = foil(3, .19, .175, 13)
    rim = foil(3, .19, .253, 8)
    ridge = foil(3, .19, .279, 8)
    frame = s.Polygon(rim, [inside])
    face = np.array([np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
                     for t in s.get_parts(s.constrained_delaunay_triangles(frame))])

    def at(xy, depth):
        return np.concatenate([xy, np.broadcast_to(depth, (*xy.shape[:-1], 1))], axis=-1)

    # Bevel from the bore to a raised lip on both the pavement and river faces.
    on_bore = np.any(np.all(face[:, :, None] == inside, axis=-1), axis=-1)
    front = at(face, np.where(on_bore, .053, .098)[..., None])
    return np.concatenate([front, front[:, ::-1]*[1, 1, -1],
                           strip(at(inside, .053), at(inside, -.053)),
                           strip(at(rim, -.098), at(ridge, 0)),
                           strip(at(ridge, 0), at(rim, .098))])


TREFOIL = casting()


def railing(f, a, b):
    a, b = a+1.04, b-1.04
    n = round((b-a)/.865)
    pitch = (b-a)/n
    x = a + (np.arange(n)+.5)*pitch
    v = TREFOIL[None, ...]*[pitch/.865, 1, 1]
    v = np.broadcast_to(v, (n, *v.shape[1:])).copy()
    v[..., 0] += x[:, None, None]
    v[..., 1] += road(v[..., 0])+.661
    points = f.map(v[..., :2], 13.21) + v[..., 2:]*f.normal
    f.m.add("iron", points[:, :, ::-1] if f.flip else points)

    # Recessed triangles under the top rail, between neighbouring lobes.
    for t in x[:-1]+pitch/2:
        z = road(t)
        infill = s.Polygon([(t-.29, z+1.1), (t+.29, z+1.1), (t+.18, z+.795),
                            (t, z+.676), (t-.18, z+.795)],
                           [[(t-.116, z+1.032), (t+.116, z+1.032), (t, z+.87)]])
        f.relief("iron", infill, 13.165, 13.255, "holes")
        back = Front(f.m, (0, 0), (1, 0), f.out)
        back.relief("iron", infill, -13.165, -13.165, "none")

    # Gilded studs in the recessed frieze below the sill.
    for x in np.linspace(a+.45, b-.45, round((b-a)/1.3)):
        z = road(x)-.425
        f.relief("gold", s.Polygon([(x-.095, z), (x, z-.095), (x+.095, z), (x, z+.095)]),
                 13.35, 13.35, "none")
    for u, v in ((a, (a+b)/2), ((a+b)/2, b)):
        band(f, "iron", u, v, -.33, .33, 12.98, 13.41)
        band(f, "green", u, v, -.53, -.29, 13, 13.33)
        band(f, "iron", u, v, 1.087, 1.26, 13.035, 13.385)
        # Rounded handrail with a projecting bead on both edges.
        profile = [(12.99, 1.277), (13.015, 1.236), (13.405, 1.236), (13.43, 1.277),
                   (13.42, 1.331), (13.369, 1.37), (13.051, 1.37), (13, 1.331)]
        rows = [np.array([f.at(t, road(t)+h, d) for d, h in profile]) for t in (u, v)]
        cap = strip(*rows)
        f.m.add("iron", cap if f.flip else cap[:, ::-1])
        for h in (.307, 1.067):
            band(f, "iron", u, v, h, h+.058, 13.07, 13.35)


def spandrel(f, x, q, scale):
    """Cusped roundels decrease in size along the haunch, as in photos 08 and 31."""
    h = road(x)-.92

    def panel(points):
        return s.Polygon([(x+q*u*scale, h+v*scale) for u, v in points])

    frame = panel([(0, 0), (6.7, 0), (5.35, -.53), (4.2, -1.01), (3.17, -1.48),
                   (2.38, -1.885), (1.6, -2.38), (1, -2.85), (.45, -3.38), (0, -3.91)])
    inner = frame.buffer(-.12*scale, join_style="mitre")
    f.relief("iron", frame.difference(inner), 13.15, 13.37)
    # The rings sit proud of the deeply recessed web, with pierced cusps.
    holes = []
    for u, v, r in ((1.208, -1.185, 1.075), (2.897, -.718, .618),
                    (3.912, -.502, .393), (4.567, -.36, .248), (.548, -2.702, .453)):
        centre = s.Point(x+q*u*scale, h+v*scale)
        segments = 6 if r > .5 else 4
        outer = centre.buffer(r*scale, quad_segs=segments)
        bore = centre.buffer((r-.091)*scale, quad_segs=segments)
        holes.append(bore)
        f.relief("iron", outer.difference(bore), 13.13, 13.34)
        aperture = panel(foil(4, .485, .398, segments)*(r-.084) + [u, v])
        f.relief("green", bore.difference(aperture), 13.01, 13.215, "holes")
        f.relief("iron", aperture.buffer(.045*scale, join_style="mitre").difference(aperture),
                 13.21, 13.27, "holes")
    holes.extend([panel([(4.871, -.164), (5.83, -.164), (4.855, -.491)]),
                  panel([(.22, -.21), (.621, -.21), (.22, -.607)]),
                  panel([(1.813, -.204), (2.418, -.204), (2.19, -.507)])])
    f.relief("green", inner.difference(s.union_all(holes)), 13.04, 13.14, "none")

    # Plain quartering inside a raised gold rim. Omit the arms.
    shield = panel([(.61, -.43), (.92, -.5), (1.21, -.43), (1.5, -.5), (1.81, -.43),
                    (1.92, -.67), (1.81, -.95), (1.78, -1.33), (1.91, -1.63),
                    (1.58, -1.75), (1.41, -1.95), (1.21, -2.04), (1.01, -1.95),
                    (.84, -1.75), (.51, -1.63), (.64, -1.33), (.61, -.95), (.5, -.67)])
    inset = shield.buffer(-.081*scale, join_style="mitre")
    solid(f, "gold", shield, 13.17, 13.4)
    f.relief("gold", shield.difference(inset), 13.39, 13.46, "holes")
    for i in SIDES:
        for j in SIDES:
            field = panel([(1.21, -1.19), (1.21+i, -1.19), (1.21+i, -1.19+j), (1.21, -1.19+j)])
            f.relief("white" if i == j else "lead", field.intersection(inset, grid_size=.0001), 13.41, 13.41, "none")
    return frame


def ironwork(m, a, b, arc):
    c = (a+b)/2
    # Deck soffit and transverse floor beams suspended over the arched ribs.
    f = Front(m, (0, 0), (1, 0), (0, 1))
    for u, v in ((a, c), (c, b)):
        band(f, "green", u, v, -.64, -.19, -13.05, 13.05)
    for x in np.linspace(a+2.2, b-2.2, 10):
        h = road(x)
        f.box("lead", x-.12, x+.12, h-.89, h-.59, -13, 13, (1, 2, 4))
    rib = arc[::2]
    shape = s.Polygon([*rib, *(rib[::-1]+[0, .56])])
    for y in np.linspace(-10, 10, 7):
        solid(f, "green", shape, y-.14, y+.14)
    for q in SIDES:
        face = Front(m, (0, 0), (1, 0), (0, -q))
        railing(face, a, b)
        web = s.Polygon([*arc, (a+1.2, road(a)-.49), (c, road(c)-.49), (b-1.2, road(b)-.49)])
        for sign in SIDES:
            x = c+sign*((b-a)/2-1.57)
            window = spandrel(face, x, -sign, (road(x)-SPRING-1.5)/4.55)
            web = web.difference(window.buffer(-.045, join_style="mitre"))
        solid(face, "iron", web, 12.83, 13.19)
        # The raised lip follows the intrados.
        lip = face.map(arc, 13.34)
        rim = face.map(arc+[0, .21], 13.18)
        v = np.concatenate([np.stack([lip[1:], lip[:-1], rim[:-1]], 1),
                            np.stack([lip[1:], rim[:-1], rim[1:]], 1)])
        m.add("green", v[:, ::-1] if face.flip else v)
        inner = face.map(arc, 13.19)
        bottom = np.concatenate([np.stack([inner[1:], inner[:-1], lip[:-1]], 1),
                                 np.stack([inner[1:], lip[:-1], lip[1:]], 1)])
        m.add("green", bottom[:, ::-1] if face.flip else bottom)


def pier(m, x, far):
    h = road(x)
    if x in (PIERS[0], PIERS[-1]):
        a, b = sorted((x + np.sign(x)*4, x - np.sign(x)*1.26))
        block(m, "stone", [(a, -13), (b, -13), (b, 13), (a, 13)], -6.5, h-.32)
    else:
        for name, r, d, lo, hi in (("stone:base", 1.84, 16.1, -6.5, SPRING),
                                   ("stone", 1.26, 14.42, SPRING-.1, h-.25)):
            block(m, name, [(x-r, -13), (x, -d), (x+r, -13), (x+r, 13),
                            (x, d), (x-r, 13)], lo, hi)
    for q in SIDES:
        if not far:
            masonry(Front(m, (0, 0), (1, 0), (0, -q)), x, h)
            continue
        block(m, "stone", [(x+u, q*v) for u, v in
              [(-1.11, 12.99), (1.11, 12.99), (1.11, 13.72), (.5, 14.4),
               (-.5, 14.4), (-1.11, 13.72)]], SPRING-.05, h+1.42)
        f = Front(m, (0, 0), (1, 0), (0, -q))
        f.box("green", x-.25, x+.25, h+1.32, h+4.38, 13.4, 13.91)
        # Three dark lanterns and the gilded bracket share one solid head.
        head = s.Polygon([(x-1, h+4.22), (x+1, h+4.22), (x+1, h+5.19), (x, h+5.85), (x-1, h+5.19)])
        solid(f, "patina", head, 13.39, 13.92)
        for side, d in ((f, 13.93), (Front(m, (0, 0), (1, 0), f.out), -13.38)):
            for dx, z in ((-.75, 4.45), (0, 4.91), (.75, 4.45)):
                pane = s.Polygon([(x+dx-.25, h+z+.73), (x+dx+.25, h+z+.73), (x+dx, h+z)])
                side.relief("lead", pane, d, d, "none")
            trim = s.Polygon([(x-.81, h+4.59), (x+.81, h+4.59), (x, h+4.22)])
            side.relief("gold", trim, d, d, "none")


def ends(m, far, side):
    # The generated approach walls start at the ends of the surveyed rim.
    for q, line in ((-1, [(-126.061, 11.116), (-125.24, 11.82), (-124.45, 12.9), (-123.89, 13), (-121.35, 13)]),
                    (1, [(-125.277, 14.255), (-124.34, 14.24), (-123.76, 13.63), (-123.06, 13.2), (-121.35, 13)]),
                    (-1, [(121.7, 13), (123.08, 13), (123.87, 12.87), (124.903, 12.781)]),
                    (1, [(121.7, 13), (123.23, 13), (124.65, 13.26), (126.694, 13.292)])):
        if np.sign(line[0][0]) != side:
            continue
        plan = s.LineString([(x, q*y) for x, y in line]).buffer(.58*q, single_sided=True, join_style="mitre")
        block(m, "stone", plan.exterior.coords[:-1], -6.5, 10.16)
        if not far:
            coping = plan.buffer(.065, join_style="mitre")
            block(m, "stone", coping.exterior.coords[:-1], 10.06, 10.25)


def band(f, name, a, b, lo, hi, back, face):
    f.m.hexa(name, [f.at(x, road(x)+y, d) for y in (lo, hi)
                    for x, d in ((a, back), (b, back), (b, face), (a, face))])


def span(m, a, b, far):
    c = (a+b)/2
    r = (b-a)/2 - 1.2
    t = np.linspace(0, np.pi, 11 if far else 21)
    arc = np.column_stack((c+r*np.cos(t), SPRING+(road(c)-1.4-SPRING)*np.sin(t)))
    if not far:
        ironwork(m, a, b, arc)
        return
    f = Front(m, (0, 0), (1, 0), (0, 1))
    solid(f, "iron", s.Polygon([*arc, (a+1.2, road(a)-.24), (c, road(c)-.24),
                                (b-1.2, road(b)-.24)]), -13.17, 13.17)
    for q in SIDES:
        face = Front(m, (0, 0), (1, 0), (0, -q))
        band(face, "iron", a, b, -.7, 1.35, 13, 13.51)
        # At the switch a trefoil is only two pixels across. Group pairs
        # into one sky-coloured mark on the upright outer wall.
        panel = s.Polygon([(t, road(t)+h) for t, h in
                           ((a+1.1, -.52), (b-1.1, -.52), (b-1.1, -.3), (a+1.1, -.3))])
        face.relief("green", panel, 13.52, 13.52, "none")
        for t in np.linspace(a+2, b-2, round((b-a-2)/2.05)):
            z = road(t)
            mark = s.Polygon([(t-.8, z+.31), (t+.8, z+.31), (t, z+1.13)])
            face.relief("patina", mark, 13.52, 13.52, "none")
        for x, sign in ((a+1.57, 1), (b-1.57, -1)):
            h = road(x)-.92
            scale = (h-SPRING-.58)/4.55
            shadow = s.Polygon([(x+sign*u*scale, h+v*scale) for u, v in
                                ((0, 0), (5.04, 0), (0, -3.12))])
            face.relief("green", shadow, 13.18, 13.18, "none")
            u = x+sign*1.21*scale
            shield = s.Polygon([(u+dx*scale, h+dy*scale) for dx, dy in
                                ((-.72, -.55), (.72, -.55), (0, -2.18))])
            face.relief("gold", shield, 13.19, 13.19, "none")
            inset = s.Polygon([(u+dx*scale, h+dy*scale) for dx, dy in
                               ((-.51, -.65), (.51, -.65), (0, -1.91))])
            face.relief("lead", inset, 13.2, 13.2, "none")


def save(i, far):
    # Each arch owns its western pier. The last also owns the east abutment.
    m = Model(MATERIALS | {"patina": (0x7D94A1, .12, .63)} if far else MATERIALS)
    a, b = PIERS[i:i+2]
    pier(m, a, far)
    if i == 6:
        pier(m, b, far)
    if i in (0, 6):
        ends(m, far, -1 if i == 0 else 1)
    span(m, a, b, far)
    # Local +/-13 m is the surveyed rim, widening towards the east.
    # Rotate about E530463 N179662, then centre each file on its own span.
    e, n = ORIGINS[i]
    for name, parts in m.tris.items():
        if parts:
            v = np.concatenate(parts)
            v[..., 2] = .144 + v[..., 2]*(12.99 + .001046*v[..., 0])/13
            v = v @ [[.999828, 0, .01855], [0, 1, 0], [-.01855, 0, .999828]]
            m.tris[name] = [v + [530463-e, 0, n-179662]]
    path = Path(__file__)
    m.save(path.with_name(f"{path.stem}-span-{i+1}{'-far' if far else ''}.glb"))


for i in range(7):
    save(i, False)
    save(i, True)
