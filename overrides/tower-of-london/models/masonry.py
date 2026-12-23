"""Stonework shared by the keep, gatehouses and curtain walls."""
import numpy as np
import shapely as s
from kit import Front


def faces(model, ring):
    """Outward fronts, including the returns at re-entrant corners."""
    points = np.array(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)
    for a, b in zip(points, points[1:]):
        yield Front(model, a, b, a + [a[1] - b[1], b[0] - a[0]])


def rubble(f, low, top, density, holes=(), shades=("stone:light", "stone:dark")):
    """Scattered irregular courses of flint and dressed stone, clear of the openings."""
    rng = np.random.default_rng(abs(round(1000 * (f.a[0] + f.a[1]))))
    n = round(f.width * (top - low) * density)
    if not n:
        return
    x = rng.uniform(0, f.width, n)
    y = low + np.floor(rng.uniform(0, top - low, n) / .27) * .27
    w = np.minimum(f.width - x, rng.uniform(.18, .57, n))
    h = rng.uniform(.12, .25, n)
    keep = (w > .08) & (y + h < top)
    for hole in holes:
        a, b, c, d = hole.bounds
        keep &= (x + w < a) | (x > c) | (y + h < b) | (y > d)
    for k, shade in enumerate(shades):
        take = keep & (np.arange(n) % len(shades) == k)
        if take.any():
            q = np.stack([np.stack([x + dx * w, y + dy * h], 1)
                          for dx, dy in ((0, .08), (.95, 0), (1, .87), (.09, 1))], 1)
            v = f.map(q[take], .012 + .005 * k)
            f.m.add(shade, v[:, [0, 2, 1, 0, 3, 2] if f.flip else [0, 1, 2, 0, 2, 3]])


def merlons(f, level, pitch=2.6, height=1, depth=.65, stone="stone", cap="stone:light"):
    n = max(1, round(f.width / pitch))
    step = f.width / n
    for i in range(n):
        a, b = (i + .18) * step, (i + .82) * step
        f.box(stone, a, b, level - .03, level + height - .12, -depth, 0, (0, 1))
        f.box(cap, a - .05, b + .05, level + height - .12, level + height, -depth - .05, .05)


def fortress():
    from kit import Model
    return Model({"stone": (0x978c7b, 0, .91), "stone:light": (0xbaae98, 0, .85), "stone:dark": (0x766f67, 0, .93),
                  "ashlar": (0xd5ccbb, 0, .8), "slate": (0x575b61, .08, .7), "oak": (0x4c382d, 0, .8),
                  "iron": (0x22242a, .2, .62), "brick": (0x865742, 0, .9)})


def lancet(f, x, bottom, height, width=.65, pointed=True, trim="stone:light"):
    """A leaded light in two orders of stone."""
    r = width/2
    y = bottom + height
    if pointed:
        p = s.Polygon([(x-r,bottom),(x+r,bottom),(x+r,y-r*1.6),(x+.74*r,y-r*.76),
                       (x,y),(x-.74*r,y-r*.76),(x-r,y-r*1.6)])
    else:
        p = f.opening(x,r,bottom,y,True,8)
    f.surround(trim,p,.16,-.02,.084,False)
    f.relief("iron",p,.022,.024,"none")
    f.box(trim,x-r-.23,x+r+.23,bottom-.12,bottom,-.03,.132,(4,))
    for z in np.arange(bottom+.4,y-.22,.43):
        f.box("slate",x-r,x+r,z,z+.029,.024,.048,(0,1,3,4,5))
    if width>.66:
        f.box("slate",x-.024,x+.024,bottom,y-.12,.02,.05,(0,1,4))


def loop(f, x, y, height=1.62, cross=True):
    """Splayed slit, with a cruciform embrasure on the curtain."""
    for w, h, z in ((.21,height+.26,.033),(.067,height,.053)):
        p = s.box(x-w,y-h/2,x+w,y+h/2)
        if cross:
            p = p.union(s.box(x-2*w-.16,y-w,x+2*w+.16,y+w))
        f.relief("ashlar" if z<.04 else "iron",p,0,z,"none")


def parapet(m, ring, h, pitch=2.75, stone="stone", depth=.62):
    """A continuous parapet with mitred corners below the individual merlons."""
    shape = s.Polygon(ring)
    wall = shape.difference(shape.buffer(-depth,join_style="mitre"))
    for q in s.get_parts(s.constrained_delaunay_triangles(wall)):
        a = np.array(s.geometry.polygon.orient(q).exterior.coords)[:3]
        m.add("stone:light", [[(x,h,-y) for x,y in a]])
    for edge in (shape.exterior,*wall.interiors):
        for f in faces(m,edge.coords):
            if edge != shape.exterior:
                f = Front(m,f.a,f.b,f.a+f.out)
            f.relief(stone,s.box(0,h-.94,f.width,h),0,0,"none")
            if edge == shape.exterior and pitch and f.width>.85:
                merlons(f,h,pitch,.88,min(depth,f.width*.5),stone)


def vault(m, ring, front, back, spring, rise, top, bottom, stone="stone", trim=.125):
    """Carry the building over the stand-in gap. Each pair of jambs runs in the same direction."""
    a,b = np.array(front)
    c,d = np.array(back)
    ceiling = spring+rise+.22
    cut = s.Polygon([a-.05*(c-a),b-.05*(d-b),d+.05*(d-b),c+.05*(c-a)])
    for part in s.get_parts(s.Polygon(ring).difference(cut)):
        m.prism(stone,part.exterior.coords,bottom,ceiling)
    m.prism(stone,ring,ceiling,top,"slate")
    t = np.linspace(-1,1,17)
    z = spring + rise*np.sqrt(1-np.abs(t)**1.5)
    arcs = []
    for p,q,inside in ((a,b,c),(c,d,a)):
        f = Front(m,p,q,inside)
        x = (t+1)*f.width/2
        opening = s.Polygon([(0,bottom),(f.width,bottom),*zip(x[::-1],z[::-1])])
        f.relief(stone,s.box(0,bottom,f.width,ceiling)-opening,0,0,"none")
        for width,depth,colour in ((.44,trim*.52,"stone:light"),(.22,trim,"ashlar")):
            f.surround(colour,opening,width,-.04,depth,False)
        for side in (0,f.width):
            f.box("stone:light",side-.09,side+.09,spring-.14,spring+.06,0,trim+.015)
        arcs.append(f.map(np.column_stack([x,z]),0))
    for i in range(len(t)-1):
        p,q = arcs[0][i:i+2]
        r,u = arcs[1][i:i+2]
        v = np.array([[p,q,r],[r,q,u]])
        m.add("stone:dark",v if np.cross(q-p,r-p)[1]<0 else v[:,::-1])


def curtain(m, ring, level, bottom, outside, passage=None, pitch=2.84):
    """Walk between a thick outer parapet and a low kerb on the ward side."""
    if passage:
        vault(m,ring,*passage,level,bottom,trim=.078)
    else:
        m.prism("stone",ring,bottom,level,"stone:dark")
    for f in faces(m,ring):
        if f.width<5:
            continue
        outer = np.dot(f.out,outside)>.5
        h = level + (1.04 if outer else .39)
        f.box("stone",0,f.width,level-.04,h,-.64 if outer else -.36,0,(0,))
        f.box("stone:light",0,f.width,h-.1,h+.034,-.7 if outer else -.4,.05)
        if outer and pitch:
            merlons(f,h,pitch,.81)
        if not outer:
            f.box("iron",0,f.width,h+.55,h+.594,-.24,-.19)
            for x in np.linspace(.09,f.width-.09,round(f.width/.82)+1):
                f.box("iron",x-.022,x+.022,h,h+.55,-.24,-.19,(0,1))
        # Trim the decoration at each passage mouth.
        clear = []
        if passage:
            for a,b in passage[:2]:
                x,y = sorted(np.dot(p-f.a,f.along) for p in (a,b))
                clear.append(s.box(x-.56,bottom,y+.56,level))
        rubble(f,max(bottom,-1.8),level-.28,.84,clear)
        if outer:
            f.sweep("stone:light",[(0,level-.34),(.11,level-.28),(.11,level-.12),(0,level-.08)],0,f.width)
            for x in np.arange(3.2,f.width-1,5.4):
                if not any(a.bounds[0]-.55<x<a.bounds[2]+.55 for a in clear):
                    loop(f,x,level-1.91,1.33)


def tower(m, ring, bottom, deck, pitch=2.7, colour="stone", density=1.42):
    """Drum, projecting string course and roof walk."""
    m.prism(colour,ring,bottom,deck,"slate")
    parapet(m,ring,deck+.87,pitch,colour)
    for f in faces(m,ring):
        rubble(f,max(bottom,-2),deck-.27,density)
        f.sweep("stone:dark",[(0,deck-.46),(.12,deck-.35),(.12,deck-.19),(0,deck-.13)],0,f.width,False)
        if f.width>2.68:
            f.box("stone:light",0,.26,max(bottom,-2),deck-.44,-.12,.05,(0,1,4))


def lights(m, ring, positions, levels, slit=False):
    """Place openings by edge index, retaining the different rhythms on each tower."""
    centre = s.Polygon(ring).representative_point().coords[0]
    for i in positions:
        f = Front(m,ring[i],ring[(i+1)%len(ring)],centre)
        for y in levels:
            if slit:
                loop(f,f.width/2,y,1.65,False)
            else:
                lancet(f,f.width/2,y,1.85,min(.67,f.width*.57))


def bartizan(m, ring, low, top):
    m.prism("stone:light",ring,low,top-.83,"slate")
    parapet(m,ring,top,1.57,depth=.45)
    for f in faces(m,ring):
        if f.width>1.14:
            f.box("stone:dark",0,f.width,top-1.22,top-1.05,-.07,.115)
            loop(f,f.width/2,top-2.66,1.29,False)
