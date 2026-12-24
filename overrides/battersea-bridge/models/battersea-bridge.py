"""Battersea Bridge, 1890. Station t runs from Chelsea towards Battersea.
Local x points upriver, and heights are metres above Ordnance Datum."""

from pathlib import Path
import sys

import numpy as np
import shapely as s
from kit import Front, Model

sys.path.insert(0, str(Path(__file__).parents[2] / "tower-bridge/models"))
from bridge import SIDES, loft, solid

MATERIALS = {"iron": (0x4B504C, .16, .62), "black": (0x25292A, .18, .55),
             "gold": (0xE6BD67, .23, .48), "stone": (0xA59C91, 0, .86),
             "tidal": (0x736F59, 0, .94), "rib": (0x938B79, .1, .75),
             "ivory": (0xCDC7B1, .08, .45)}

# Breakpoints of the two deck edges of way/378295022 v12. The first
# cross-section clips the corner of the approach, so use the rims instead.
EAST = [(.955, 4.033), (1.945, 4.337), (4.75, 6.192), (5.117, 6.292),
        (41.27, 4.276), (119.579, 4.463), (208.298, 5.022), (235.192, 5.466)]
WEST = [(1.046, 8.908), (51.82, 8.412), (90.568, 8.154), (235.282, 6.902)]
ROAD = [(0, 7.494), (15, 8.058), (35, 8.762), (65, 9.758), (90, 10.614),
        (100, 10.921), (110, 11.158), (115, 11.23), (120, 11.228), (125, 11.142),
        (135, 10.879), (145, 10.56), (190, 9.043), (215, 8.182), (236, 7.436)]
# Pier centres from the pairs of shared nodes in the outline. The banks
# follow the step down to water on the 1 m DSM.
SUPPORTS = (6.8, 43.8, 90.45, 144.55, 191.4, 228.5)
PARTS = [("-chelsea", (526950, 177459)), ("-north", (526973, 177420)),
         ("", (526999, 177377)), ("-south", (527024, 177333)),
         ("-battersea", (527047, 177296))]


def road(t):
    return np.interp(t, *zip(*ROAD))


def edge(q, t):
    return np.interp(t, *zip(*(WEST if q > 0 else EAST)))


def side(m, q):
    return Front(m, (0, 0), (0, 1), (-q, 0))


def strip(f, name, stations, section, hidden=()):
    """Sweep through (back, front, bottom, top) sections."""
    rows = [section(t) for t in stations]
    for i, (a, b) in enumerate(zip(stations, stations[1:])):
        left, right = rows[i:i+2]
        skip = list(hidden) + ([2] if i else []) + ([4] if i < len(rows)-2 else [])
        f.m.hexa(name, [f.at(t, r[j], r[k]) for j in (2, 3)
                        for t, r, k in ((a, left, 0), (a, left, 1), (b, right, 1), (b, right, 0))], skip)


def pier(m, t, far):
    def ring(width, length):
        return [(q*(edge(q, t)+length*np.cos(a)), t+q*width*np.sin(a))
                for q in (1, -1) for a in np.linspace(-np.pi/2, np.pi/2, 5 if far else 13)]

    loft(m, "tidal", [(-6.25, ring(2.55, 3.95)), (4.02, ring(2.55, 3.95))])
    loft(m, "rib", [(4.02, ring(2.49, 3.81)), (4.83, ring(1.88, 1.78))])
    if not far:
        for y in (.44, 1.09, 1.74, 2.39, 3.04):
            loft(m, "tidal", [(y, ring(2.585, 3.99)), (y+.056, ring(2.585, 3.99))])
        loft(m, "rib", [(3.53, ring(2.63, 4.02)), (4.025, ring(2.63, 4.02))])
    h = road(t)
    side(m, 1).box("stone", t-1.33, t+1.33, 4.78, h-.35, -edge(-1, t)-1.05, edge(1, t)+1.05)
    for q in SIDES:
        d = edge(q, t)
        f = side(m, q)
        f.box("stone", t-1.36, t+1.36, h-.85, h+1.52, d-.06, d+1.12)
        f.box("stone", t-1.54, t+1.54, h+1.25, h+1.77, d-.04, d+1.27)
        if not far:
            f.sweep("stone", [(d+1, 4.82), (d+1.55, 4.89), (d+1.28, 5.22),
                                (d+1.15, 5.46), (d+1, 5.55)], t-1.49, t+1.49)
            for y, w in ((h-1.24, 1.41), (h-.49, 1.56), (h+1.51, 1.63)):
                f.box("stone", t-w, t+w, y, y+.147, d-.034, d+1.36)
            for k in SIDES:
                x = t+k*1.14
                f.box("stone", x-.108, x+.108, h-.38, h+1.52, d+1.08, d+1.2)
            standard(f, t, d+.64, h, True)
        else:
            distant_lamp(f, t, d+.64, h, True)


def approach(m, north, far):
    # Leave the banks open beneath the slab, including the path ending
    # at the east rim in Chelsea and the flight of river steps upstream.
    a, b = (.955, SUPPORTS[0]) if north else (SUPPORTS[-1], 235.282)
    ts = [a, 1.945, 4.75, 5.117, b] if north else [a, b]
    f = side(m, 1)
    strip(f, "stone", ts, lambda t: (-edge(-1, t), edge(1, t), road(t)-.88, road(t)-.2))
    walls = ([1.05, 1.58], [4.95, b+.1]) if north else ([a-.1, 230.4], [234.59, 235.18])
    for wall in walls:
        strip(f, "stone", wall, lambda t: (-edge(-1, t), edge(1, t)-.22, -6.25, road(t)-.5))
    for q, rim in zip(SIDES, (EAST, WEST)):
        ends = [rim[0][0], *ts[1:]] if north else [a, rim[-1][0]]
        f = side(m, q)
        strip(f, "stone", ends, lambda t: (edge(q, t)-.025, edge(q, t)+.54, road(t)-.91, road(t)+1.43))
        if not far:
            for h in (-.43, 1.26):
                strip(f, "stone", ends, lambda t: (edge(q, t)-.077, edge(q, t)+.63,
                                                  road(t)+h, road(t)+h+.14))
            t = b-.85 if north else a+.85
            d, h = edge(q, t), road(t)
            f.box("stone", t-.74, t+.74, h-.6, h+1.59, d-.055, d+.74)
            f.box("stone", t-.81, t+.81, h+1.45, h+1.68, d-.059, d+.83)


def distant_lamp(f, t, d, h, triple):
    # At the switch a quarter-metre post is about one pixel wide.
    top = h+(7 if triple else 5.76)
    w = .66 if triple else .25
    f.box("black", t-.125, t+.125, h+1.33, top-.76, d-.125, d+.125)
    f.box("iron", t-w, t+w, top-.78, top, d-.26, d+.26)


def standard(f, t, d, h, triple):
    """A three-light candelabrum on each pier and single lanterns between."""
    start = h+(1.74 if triple else 1.3)
    neck = h+(5.51 if triple else 4.58)
    f.lathe("black", t, d, [(.19, start), (.17, start+.17), (.092, start+.44),
                            (.063, neck-.41), (.125, neck-.35), (.07, neck-.24), (.08, neck)], 7)
    if triple:
        for k in SIDES:
            f.beam("black", (t, neck-.34), (t+k*.5, neck-.18), .105, .11, d)
    for k in ([-1, 0, 1] if triple else [0]):
        x, y = t+k*.5, neck+(.36 if triple and not k else 0)
        f.lathe("black", x, d, [(.061, neck-.22), (.07, y), (.17, y+.19), (.17, y+.25)], 6)
        f.lathe("ivory", x, d, [(.145, y+.24), (.218, y+.72)], 6)
        f.lathe("black", x, d, [(.22, y+.71), (.26, y+.76), (.24, y+.84)], 6)
        f.lathe("ivory", x, d, [(.237, y+.83), (.16, y+.98), (.07, y+1.03)], 6)
        f.lathe("black", x, d, [(.09, y+1), (.052, y+1.13), (.005, y+1.2)], 5)
        for k in SIDES:
            f.beam("black", (x+k*.14, y+.21), (x+k*.203, y+.74), .1, .1, d)


def arcade(f, q, a, b, n):
    """One panel between the square posts. All its iron has the same paint."""
    step = (b-a)/n
    # In photo 00 the centres are 220 pixels apart, the arch 155 across.
    # The arc returns below its spring line and rises to a shallow cusp.
    angle = np.linspace(-.39, np.pi+.39, 11)
    r = step*.347
    curve = np.c_[r*np.cos(angle), .862+.163*np.sin(angle)]
    curve[:, 1] += .007*(1-abs(np.cos(angle)))**3
    head = s.Polygon([(-step/2, 1.19), (step/2, 1.19), (step/2, .8),
                      *curve, (-step/2, .8)])
    tris = np.array([s.get_coordinates(s.geometry.polygon.orient(p))[:3]
                     for p in s.get_parts(s.constrained_delaunay_triangles(head))])

    def casting(points, depth):
        v = f.map(points, 0)
        v[..., 0] = q*(edge(q, points[..., 0])+depth)
        v[..., 1] += road(points[..., 0])
        return v

    def sheet(xs, low, high):
        lo = casting(np.c_[xs, low], .22)
        hi = casting(np.c_[xs, high], .22)
        panel = np.concatenate([np.stack([lo[:-1], lo[1:], hi[1:]], 1),
                                np.stack([lo[:-1], hi[1:], hi[:-1]], 1)])
        f.m.add("iron", np.concatenate([panel, panel[:, ::-1]]))

    for i in range(n):
        t = a+(i+.5)*step
        post = i == n-1
        # Both faces of the arcade have a deep reveal. The last
        # arch is blind and its square surround steps out towards the road.
        depth = .198 if post else .1
        for k in SIDES:
            v = casting(tris+[t, 0], .22+k*depth)
            f.m.add("iron", v[:, ::-1] if f.flip == (k > 0) else v)
        arch = curve[::-1]+[t, 0]
        back, face = casting(arch, .22-depth), casting(arch, .22+depth)
        reveal = np.concatenate([np.stack([back[:-1], back[1:], face[1:]], 1),
                                 np.stack([back[:-1], face[1:], face[:-1]], 1)])
        f.m.add("iron", reveal[:, ::-1] if f.flip else reveal)

        x = t-step/2
        h, d = road(x), edge(q, x)+.22
        for k in SIDES:
            f.lathe("iron", x+k*.052, d, [(.052, h+.287), (.05, h+.736)], 6)
        f.box("iron", x-.099, x+.099, h+.225, h+.303, d-.112, d+.112, (0,))
        f.box("iron", x-.112, x+.112, h+.724, h+.808, d-.128, d+.128, (1,))

        if post or i%2:
            sheet([x, x+step], [.21]*2, [1.09]*2)
            if post:
                for u in (x+.023, x+step-.023):
                    f.box("iron", u-.026, u+.026, road(u)+.22, road(u)+1.16,
                          edge(q, u)+.011, edge(q, u)+.429, (0, 1))
                f.box("iron", x, x+step, road(t)+1.115, road(t)+1.432,
                      edge(q, t)-.023, edge(q, t)+.463)
            else:
                # The tiny floral casting reads as paired leaves at this scale.
                leaves = np.array([[[t+k*.005, y], [t+k*.053, y+.023], [t+k*.031, y+.041]][::k]
                                   for y in (.36, .523, .686, .849) for k in SIDES])
                for k in SIDES:
                    v = casting(leaves, .22+k*np.array([.002, .014, .002]))
                    f.m.add("iron", v[:, ::-1] if f.flip == (k > 0) else v)
        else:
            # A shared honeycomb set behind the two faces. Alternating
            # rows interlock, with the outside cells clipped by the shafts.
            pitch = (step-.155)/4
            xs = t+np.arange(-2, 3)*pitch
            for j in range(5):
                y = .349+j*.154
                for u in ([t] if j%2 == 0 else [t-pitch, t+pitch]):
                    sheet([u-.016, u+.016], [y-.069]*2, [y+.074]*2)
                if j != 4:
                    mid = y+.077+(-1)**j*np.array([-.026, .026, -.026, .026, -.026])
                    sheet(xs, mid-.016, mid+.016)


def railing(f, q, a, b, stations):
    # Wide coping, stepped mouldings and a continuous foot casting.
    for back, front, lo, hi in ((-.025, .5, -.46, .234), (-.04, .51, -.54, -.42),
                                (.15, .29, .226, .299), (.067, .373, 1.122, 1.237),
                                (.029, .411, 1.186, 1.273), (.005, .435, 1.245, 1.361),
                                (-.023, .463, 1.33, 1.4)):
        strip(f, "iron", stations, lambda t: (edge(q, t)+back, edge(q, t)+front, road(t)+lo, road(t)+hi))
    # Photos 02 and 29 show twelve arches between broad posts, with a
    # lantern on alternate posts. The shorter spans have fewer castings.
    n = min(13, round((b-a)/8/.447))
    step = (b-a)/(8*n)
    posts = np.linspace(a, b, 9)
    for i, (x, y) in enumerate(zip(posts, posts[1:])):
        arcade(f, q, x, y, n)
        if i in (1, 3, 5):
            t = y-step/2
            standard(f, t, edge(q, t)+.22, road(t), False)


def ornament(f, q, start, sign, length, far):
    # The gilded scrolls taper from a round boss to a long point. Map
    # the pattern onto the sloping face of the spandrel (photos 23, 27).
    t = start+sign*1.78
    width = length*.268
    depth = (road(t)-5.85)*.77

    def panel(name, coords, offset):
        points = np.asarray(coords)
        x = t+sign*points[:, 0]
        shape = s.Polygon(np.stack([x, road(x)-1.11-points[:, 1]], 1))
        if far:
            # The dark boss remains visible inside the gilt even at 380 m.
            centre = t+sign*depth*.51
            boss = s.Point(centre, road(centre)-1.11-depth*.452)
            shape = shape.difference(boss.buffer(depth*.253, quad_segs=2))
            first = len(f.m.tris[name])
            solid(f, name, shape, offset-.55, offset)
            for xyz in f.m.tris[name][first:]:
                xyz[..., 0] += q*edge(q, -xyz[..., 2])
            # Only the two triangles from the far rim of the boss to the
            # point carry the gold. Keep the rest of the solid dark.
            face = f.m.tris[name][first]
            gilt = np.all(sign*(-face[..., 2]-t) > depth*.6, axis=1)
            f.m.tris[name][first] = face[~gilt]
            f.m.add("gold", face[gilt])
            return
        v = np.array([s.get_coordinates(s.geometry.polygon.orient(p))[:3]
                      for p in s.get_parts(s.constrained_delaunay_triangles(shape))])
        xyz = f.map(v, 0)
        xyz[..., 0] = q*(edge(q, v[..., 0])+offset)
        f.m.add(name, xyz[:, ::-1] if f.flip else xyz)

    def wedge(name, inset, offset):
        panel(name, [(inset, inset), (width-inset*width/depth*2, inset),
                     (inset, depth-inset*1.3)], offset)

    if far:
        wedge("black", .17, .255)
        return
    wedge("black", 0, .28)
    wedge("gold", .066, .303)
    wedge("black", .139, .327)
    # A raised roundel and coiled leaves, of decreasing radius.
    x = depth*.51
    y = depth*.452
    angle = np.linspace(0, 2*np.pi, 21)[:-1]
    for scale, colour, level in ((.354, "gold", .346), (.317, "black", .366),
                                 (.245, "iron", .39), (.093, "black", .418)):
        panel(colour, np.c_[x+depth*scale*np.cos(angle), y+depth*scale*np.sin(angle)], level)
    for a in angle[::2]:
        c = [x+depth*.165*np.cos(a), y+depth*.165*np.sin(a)]
        panel("gold", c+depth*.022*np.array([[0, 1], [-1, 0], [0, -1], [1, 0]]), .409)
    x = depth*.93
    for j in range(5):
        r = (depth*(1-x/width)-.31)*.35
        if r < .125:
            break
        x += r
        y = depth*(1-x/width)/2
        theta = np.linspace(-1.6, 6.4, 22)
        radius = r*np.linspace(1, .12, len(theta))
        curl = np.c_[x+radius*np.cos(theta), y+(-1)**j*radius*np.sin(theta)]
        leaf = s.LineString(curl).buffer(r*.17, quad_segs=2, join_style="mitre")
        panel("gold", s.get_coordinates(leaf.exterior)[:-1], .352)
        for k in SIDES:
            panel("gold", [(x-r, y), (x-.71*r, y+k*.96*r), (x+.4*r, y+k*.94*r),
                           (x-.39*r, y+k*.69*r)], .363)
        x += .99*r


def ribs(m, a, b, soffit):
    f = side(m, 1)
    ts = np.linspace(a, b, 25)
    strip(f, "black", ts, lambda t: (-edge(-1, t), edge(1, t), road(t)-.84, road(t)-.2))
    # The six inner ribs follow alternate arch stations. Their webs
    # terminate inside the slab and the lower flange.
    for i in range(6):
        def web(t):
            x = -edge(-1, t)+1.55+(edge(-1, t)+edge(1, t)-3.1)*i/5
            return x-.118, x+.118, soffit(t), road(t)-.73
        strip(f, "rib", ts[::2], web, (0, 1))
        strip(f, "stone", ts[::2], lambda t: (web(t)[0]-.08, web(t)[1]+.08, soffit(t)-.06, soffit(t)+.105))
    for t in ts[1:-1:2]:
        h = soffit(t)
        f.box("rib", t-.105, t+.105, h+.2, h+.4, -edge(-1, t)+1.53, edge(1, t)-1.53)
    for q in SIDES:
        face = side(m, q)
        strip(face, "iron", ts, lambda t: (edge(q, t)-1.45, edge(q, t)+.25, soffit(t), road(t)-.34), (0, 1))
        strip(face, "black", ts, lambda t: (edge(q, t)-1.48, edge(q, t)+.32, soffit(t)-.064, soffit(t)+.066))
        for t in np.linspace(a+1.45, b-1.45, round((b-a)/.58)):
            h, d = soffit(t), edge(q, t)
            face.box("iron", t-.052, t+.052, h-.153, h+.035, d-1.48, d+.27, (1,))
        # Two hanging navigation lights over each of the main channels.
        if a != SUPPORTS[0] and b != SUPPORTS[-1]:
            t = (a+b)/2
            d, h = edge(q, t), road(t)
            for k in SIDES:
                x = t+k*.51
                face.beam("black", (x, h+1.33), (x-k*.2, h-.51), .112, .14, d+.57)
                face.box("black", x-.15, x+.15, h-1.79, h-.49, d+.42, d+.65)
                face.box("ivory", x-.108, x+.108, h-1.65, h-1.42, d+.635, d+.682)


def span(m, a, b, far):
    # The central arch is deeper than the outer pairs. Scale the rise
    # to the springing on the granite plinths and the depth at midspan.
    def soffit(t):
        u = (2*t-a-b)/(b-a)
        return 4.65+(road(t)-1.52-4.65)*(1-u*u)

    if far:
        strip(side(m, 1), "iron", np.linspace(a, b, 13),
              lambda t: (-edge(-1, t)-.23, edge(1, t)+.23, soffit(t), road(t)-.2))
    else:
        ribs(m, a, b, soffit)
    left = a+(1.35 if a != SUPPORTS[0] else 0)
    right = b-(1.35 if b != SUPPORTS[-1] else 0)
    for q in SIDES:
        f = side(m, q)
        rim = WEST if q > 0 else EAST
        stations = [left, *sorted({t for t, _ in ROAD+rim if left < t < right}), right]
        if far:
            strip(f, "iron", stations,
                  lambda t: (edge(q, t)-.025, edge(q, t)+.5, road(t)-.55, road(t)+1.4))
            # Match the shadow beneath the coping on the sunlit face and
            # the small amount of sky visible through the shaded face.
            strip(f, "screen:upstream" if q > 0 else "screen", stations,
                  lambda t: (edge(q, t)-.037, edge(q, t)+.512, road(t)+.31, road(t)+1.15))
            for t in np.linspace(left, right, 5)[1:-1]:
                distant_lamp(f, t, edge(q, t)+.22, road(t), False)
        else:
            railing(f, q, left, right, stations)
        for start, sign in ((a, 1), (b, -1)):
            ornament(f, q, start, sign, b-a, far)


def build(i, far):
    suffix, (east, north) = PARTS[i]
    m = Model(MATERIALS | {"screen": (0x515750, .1, .62), "screen:upstream": (0x484D49, .16, .62)}
              # From afar the thin scrolls look darker than their gold.
              | ({"gold": (0x9A7F45, .23, .48)} if far else {}))
    a, b = SUPPORTS[i:i+2]
    if i == 0:
        approach(m, True, far)
    else:
        pier(m, a, far)
    if i == 4:
        approach(m, False, far)
    span(m, a, b, far)

    # Deck frame to British National Grid, relative to this span's origin.
    c, s_ = .86176707, .50730416
    for name, parts in m.tris.items():
        if parts:
            xyz = np.concatenate(parts) @ [[-c, 0, s_], [0, 1, 0], [-s_, 0, -c]]
            m.tris[name] = [xyz + [526940.314-east, 0, north-177478.88]]
    path = Path(__file__)
    m.save(path.with_name(path.stem + suffix + ("-far" if far else "") + ".glb"))


for i in range(5):
    for far in (False, True):
        build(i, far)
