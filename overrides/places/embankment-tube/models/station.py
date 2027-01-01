"""Embankment. Local x runs from the Villiers Street entrance to the river."""
from pathlib import Path
import numpy as np
import shapely as s
from tube import lining, tunnel_caps, point, Axis
from tube_link import Station, Track, GRID

ROOT = Path(__file__).parent
district_curve = [(-95.5,-1.4),(-48,-1.2),(0,-.8),(48,2.6),(95.5,10)]
rails = [
    Track((0,0),(0,-1),district_curve,-.4,41,1,'District','eastbound','right'),
    Track((-4.32,0),(0,1),[(-x,-y) for x,y in district_curve[::-1]],-.4,86,2,'District','westbound','right'),
    Track((0,0),(-1,0),[(-96,-19),(-44,-6.7),(-12,-3.9),(9,-3.8),(34,-7.5),(55,-12.4),(96,-21)],-11.4,46,3,'Northern','northbound','left'),
    Track((0,0),(1,0),[(-96,41),(-45,40.9),(12,40),(61,41.6),(96,43)],-11.2,34,4,'Northern','southbound','left'),
]
baker = [(-96,-105),(-10,-89.2),(18,-86.6),(33,-86),(52,-87),(96,-93.2)]
rails.extend([
    Track((0,0),(-1,0),[(-x,-y) for x,y in baker[::-1]],-14.9,54,5,'Bakerloo','northbound','left'),
    Track((0,6.2),(1,0),baker,-14.9,61,6,'Bakerloo','southbound','left')])
# A tight curve begins behind this end.
rails[2].ends = (-32,149.5)
site = Station(ROOT,'Embankment',(530408.45,180373.6),(.896,-.444),5.,rails)
site.exits = [[(x,-2.7),(x,2.7)] for x in (-13.4,13.4)]
site.cuts = [s.union_all([s.box(-13.35,-9.95,13.35,9.95),s.box(8.02,-16.6,12.88,-9.8),
                          s.box(-13.22,9.8,-10.78,16.4),s.box(7.58,9.8,10.02,16.4)])]
doors = site.exits.copy()
for x,r in zip([8.8,-12],rails):
    top,foot = site.run('hall',5,-.4,(x,10),(x,20),1.27)
    doors.append(top)
    a,b = sorted(r.mouth(),key=lambda p:p[1])
    outer = x+np.sign(x)*1.27
    site.room('hall',-.4,s.Polygon([a,b,(outer,b[1]),(outer,20),(2*x-outer,20)]),[foot,[a,b]])
top,foot = site.run('change',5,-5.9,(10.45,-10),(10.45,-31),2.5,True)
site.room('hall',5,s.box(-13.4,-10,13.4,10),doors+[top])
landing = [foot]
for r,x,y,t in zip(rails[2:],[17.5,-29.5,9.5,-2.5],[-31,59,-117,-39],[-12,49,-98,-63]):
    top,foot = site.run(r.line.lower(),-5.9,r.z,(x,y),(x,t),2.5,True)
    landing.append(top)
    site.link(r.line.lower(),r.z,[],foot,r.mouth())
plan = s.union_all([s.box(-23,-39,22,-31),s.box(-23,-31,-17,65),
                    s.box(-34,59,-21,65),s.box(-15,-123,-9,-39),s.box(-15,-123,14,-117)])
site.room('change',-5.9,plan,landing)

def district(m,r):
    M = r.z
    box = lambda mat,a,b,c,d,z,h: r.box(m,mat,a,b,c,d,M+z,M+h)
    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    tunnel_caps(m,r,M,bore)
    for a,b in ((-32,-7),(134,159)):
        lining(m,r,M,a,b,bore,'iron')
    box('iron',-32,159,-2.16,5.3,-1.58,-1.35)
    box('iron',-7,134,-2.16,1.55,3.32,3.48)
    box('tile',-7,134,1.55,5.3,3.2,3.48)
    box('steel',-7,134,1.55,5.3,-1.35,0)
    for y in (-.75,.75):
        box('steel',-32,159,y-.04,y+.04,-1.16,-.98)
    end = s.box(-2.16,-1.35,5.3,3.48).difference(s.Polygon(bore))
    for x in (-7,134):
        for tri in s.get_parts(s.constrained_delaunay_triangles(end)):
            ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            m.add('iron',[point(r.at(x,y),M+h) for y,h in (ring if x<0 else ring[::-1])])
    for a,b in ((-7,r.door-1.6),(r.door+1.6,134)):
        box('tile',a,b,5.3,5.42,0,3.24)
        if m.detail:
            box('iron',a,b,5.23,5.32,0,.18)
            box('yellow',a,b,5.22,5.31,2.57,2.64)
            for x in np.arange(a+.1,b,.66):
                box('steel',x,x+.012,5.275,5.31,.18,3.19)
            for z in np.arange(.32,3,.32):
                box('steel',a,b,5.28,5.31,z,z+.012)
            for x in np.arange(a+2,b-4,13):
                for seat in np.arange(x,x+2.99,.75):
                    box('iron',seat,seat+.71,4.64,5.25,.38,.48)
                    box('iron',seat,seat+.71,5.04,5.21,.48,.95)
                for foot in (x+.36,x+2.62):
                    box('iron',foot,foot+.09,4.83,5.14,0,.39)
                box('steel',x+3.2,x+3.77,4.45,5.26,0,3.2)
    if not m.detail:
        return
    box('tile',-7,134,1.55,1.69,0,.012)
    box('yellow',-7,134,1.91,2.02,0,.014)
    for x in np.arange(-7,134,2.8):
        box('lamp',x,x+2.73,1.59,1.83,3.07,3.2)
        box('lamp',x,x+.43,1.51,1.56,-.53,-.32)
        box('lamp',x,x+2.15,4.15,4.3,3.1,3.2)
    for x in np.arange(-32,159,.76):
        box('wood',x,x+.2,-1.3,1.3,-1.35,-1.17)
    for y in (0,1.18):
        box('steel',-32,159,y-.055,y+.055,-1.04,-.91)
    for y in np.arange(2.09,2.58,.09):
        box('iron',-7,134,y,y+.027,0,.012)
    for y in np.arange(2.62,5.25,.5):
        box('iron',-7,134,y,y+.012,0,.005)
    for x in np.arange(-7,134,.5):
        box('iron',x,x+.012,2.6,5.29,0,.005)
    for x in range(-5,132,8):
        for y in (2.87,3.37,3.87,4.37):
            ring = [point(r.at(x+u,y+v),M+.009) for u,v in
                    [(-.24,0),(0,-.24),(.24,0),(0,.24)]]
            m.add('iron',[[ring[0],ring[1],ring[2]],[ring[0],ring[2],ring[3]]])


def colours(name):
    return dict(tile=0xE4DACA if name=='hall' else 0xEAEAE6, blue=0x323745,
                iron=0x382B27 if name.startswith('bakerloo') else 0x29292D,
                steel=0xADA9A3, wood=0x56575A)


def features(m,name,r):
    if name.startswith('district-'):
        district(m,r)
    if name=='change' and m.detail:
        for x in (-14.78,-9.22):
            for y in range(-116,-40,4):
                GRID.box(m,'iron',x-.045,x+.045,y,y+3,-5.64,-3.23)
                GRID.box(m,'steel',x-.05,x+.05,y+.07,y+2.93,-5.57,-3.3)
                GRID.box(m,'lamp',x-.11,x+.11,y,y+3.94,-2.89,-2.78)
        for y in np.arange(-116.9,-39,1.4):
            GRID.box(m,'iron',-14.9,-9.1,y,y+.02,-2.72,-2.7)
    if name=='hall':
        GRID.box(m,'iron',-13.55,13.55,-10.15,10.15,8.21,8.5)
        for sign in (-1,1):
            axis = Axis((13.4*sign,0),(sign,0))
            def face(mat,a,b,y,w,z,h):
                axis.box(m,mat,a,b,y-w,y+w,z,h)
            face('tile',-.28,.1,0,10.1,8.2,9.55)
            face('tile',-.27,.21,0,4.75,9.5,11.55)
            face('iron',.1,.6,0,4.8,8.21,9.13)
            face('tile',-.28,.43,0,10.25,9.47,9.67)
            face('tile',-.28,.4,0,4.88,11.49,11.73)
            for d in (-1,1):
                face('blue',.097,.11,d*6.4,3.68,5,8.2)
                if m.detail:
                    for y in (3.02,3.78,7.8,9.7):
                        for w,z,h in [(.26,5,8.25),(.35,5,5.6),(.32,7.91,8.26),(.39,8.24,8.42)]:
                            face('tile',.05,.54,d*y,w,z,h)
                    for y in np.arange(4.18,7.81,.57):
                        face('steel',.11,.16,d*y,.035,5.2,8.2)
                    for i in range(12):
                        face('tile',-.12,.16,d*(4.8+i*.16),.081,9.64,9.73+1.48*(1-i/12)**2)
        if m.detail:
            for x in range(-12,13,2):
                GRID.box(m,'lamp',x-.11,x+.11,-9,9,8.06,8.17)
            for x in np.arange(-6.5,6.6,1.55):
                GRID.box(m,'steel',x,x+.25,-5,-3.5,5,5.96)
                GRID.box(m,'iron',x,x+.25,-5,-3.5,5.96,6.04)


if __name__=='__main__':
    site.build(colours,features)
