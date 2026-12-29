"""Warren Street. x runs north under Tottenham Court Road."""
from pathlib import Path
import numpy as np
import shapely as s
from tube import Axis, point, passage
from tube_link import GRID, Station, Track

ROOT = Path(__file__).parent
L,H = 27.55,7.9
v = Axis((20.375,68.92),(.55,-.835))
rails = [
    Track((0,0),(1,0),[(-105,1),(-40,7.4),(0,10.4),(59,8.3),(96,3.5)],1.7,39,1,'Northern','northbound','left'),
    Track((0,0),(-1,0),[(-96,16.6),(0,10.2),(30,7.62),(105,9.31)],1.6,88,2,'Northern','southbound','left'),
    Track(v.o,-v.u,[(-96,6.7),(-2,6.4),(57,10.4),(96,11.74)],-3.9,104,3,'Victoria','northbound','right'),
    Track(v.o,v.u,[(-96,5.85),(-68,5.4),(-3,6.4),(41,3.2),(96,.9)],-3.9,23,4,'Victoria','southbound','right')]
site = Station(ROOT,'Warren Street',(529279,182270),(-.39,.92),L,rails)
host = {'way/227879539':18}
photos = [92394918,157544576,4422207,4422020]
# The curved corner has a straight glazed door on each approach.
corner = [(6+5.4*np.cos(t),15.5+5.4*np.sin(t)) for t in np.linspace(np.pi,1.5*np.pi,10)]
outline = s.Polygon([*corner,(19.16,10.1),(22.4,15.5),(23.4,28),(.6,28)])
site.exits = [[(10.6,10.1),(16,10.1)],[(.6,19.1),(.6,24.3)]]
site.cuts = [outline.buffer(-.045,join_style='mitre')]
a,b = site.run('upper',L,H,(10,20.25),(10,65),2.5,True)
site.extra.append('hall')
doors = [b]
# A flight lands beside the back wall, parallel to each platform.
def access(r,axis,x,y,end,w,bank):
    top,foot = site.run(r.line.lower(),H,r.z,axis.at(x,y),axis.at(end,y),w,bank)
    doors.append(top)
    mouth = sorted(r.mouth(),key=lambda p:p@axis.u)
    outer = y+np.sign(y)*w
    u = [(p-axis.o)@axis.u for p in mouth]
    lo,hi = sorted(foot,key=lambda p:(p-axis.o)@axis.v*np.sign(y))
    floor = s.Polygon([lo,hi,axis.at(u[0],outer),*mouth,axis.at(u[1],2*y-outer)])
    site.room(r.line.lower(),r.z,floor,[foot,mouth])

access(rails[0],GRID,-11,20,-21.5,1.55,False)
access(rails[1],GRID,-11,-19,-21.5,1.55,False)
access(rails[2],v,-14,-20,-36.5,2.5,True)
access(rails[3],v,-14,19,-36.5,2.5,True)
edge = [v.at(-14,y) for y in (-28,26)]
def rim(x):
    return (x,edge[0][1]+(x-edge[0][0])*v.v[1]/v.v[0])
change = s.Polygon([(-11,-23),(-4,-23),(-4,65),(38,65),rim(38),rim(-11)])
site.room('interchange',H,change,doors)


def colours(name):
    if name=='hall':
        return dict(tile=0xD6C7AC,wood=0x805043,blue=0xAA382B,steel=0xB4A28A,iron=0x39414A)
    if name.startswith('victoria'):
        return dict(tile=0xE5E4DE,iron=0x2B3844,blue=0x5080AA,steel=0x969A9C,wood=0x444A51)
    return dict(tile=0xD6CDAF,blue=0x302D30,iron=0x242426,steel=0x767474)


def street(m):
    passage(m,GRID,outline.difference(s.box(7.5,20.25,12.5,29)),site.exits+[a],L,5.7)
    ring = list(outline.exterior.coords)
    m.prism('tile',ring,L+5.71,L+8.1)
    m.prism('wood',ring,L+8.1,L+11.15)
    m.prism('tile',ring,L+11.15,L+11.45)
    GRID.box(m,'wood',2,23,18.9,27.9,L+11.45,L+19.58)
    GRID.box(m,'iron',2,23,18.9,27.9,L+19.58,L+19.91)
    for p,q in zip(ring,ring[1:]):
        e = Axis(p,np.subtract(q,p))
        t = np.linalg.norm(np.subtract(q,p))
        for z,h,d in [(3.23,3.48,.43),(7.84,8.06,.23),(10.92,11.13,.24)]:
            e.box(m,'tile',0,t,-d,.06,L+z,L+h)
        if m.detail:
            for z in (3.81,8.42):
                n = max(1,round(t/2.24))
                for i in range(n):
                    x,y = (i+.18)*t/n,(i+.82)*t/n
                    e.box(m,'iron',x,y,-.136,.14,L+z,L+z+1.96)
                    e.box(m,'steel',x,y,-.16,.155,L+z+1.24,L+z+1.31)
                    e.box(m,'steel',(x+y)/2-.03,(x+y)/2+.03,-.16,.155,L+z,L+z+1.96)
    for p,q in zip(corner,corner[1:]):
        frame = Axis(p,np.subtract(q,p))
        t = np.linalg.norm(np.subtract(q,p))
        frame.box(m,'iron',0,t,-.14,-.1,L+.64,L+2.96)
        frame.box(m,'steel',0,.052,-.17,-.14,L+.64,L+2.96)
    for left,right in site.exits:
        frame = Axis(left,np.subtract(right,left))
        width = np.linalg.norm(np.subtract(right,left))
        frame.box(m,'iron',-.24,width+.24,-.56,.56,L+2.91,L+3.26)
        for x in (-.12,width+.12):
            frame.box(m,'steel',x-.13,x+.13,-.31,.31,L,L+3.2)
    for x,y in [(4.2,15.9),(4.2,25.5),(17.8,15.9),(17.8,25.5)]:
        for radius,z,h in [(.4,0,5.21),(.59,5.21,5.5),(.77,5.5,5.7)]:
            m.prism('blue',[(x+radius*np.cos(t),y+radius*np.sin(t)) for t in np.arange(16)*np.pi/8],L+z,L+h)
    if m.detail:
        for z in (12.03,14.6,17.17):
            for y in (20.4,23.3,26.2):
                GRID.box(m,'iron',1.94,2.07,y-.68,y+.68,L+z,L+z+1.56)
                GRID.box(m,'tile',1.88,1.94,y-.036,y+.036,L+z,L+z+1.56)
        for x in np.arange(3.4,22,2.5):
            for z in (12.03,14.6,17.17):
                GRID.box(m,'iron',x-.69,x+.69,18.81,18.92,L+z,L+z+1.56)
                GRID.box(m,'tile',x-.035,x+.035,18.76,18.83,L+z,L+z+1.56)
        for x in np.arange(6,19,1.66):
            GRID.box(m,'iron',x,x+.29,18,19.6,L,L+1)
            GRID.box(m,'steel',x,x+.29,18,19.6,L+1,L+1.08)
        for x in np.arange(2,22,2.4):
            GRID.box(m,'lamp',x,x+.16,16,27,L+5.55,L+5.65)


def features(m,name,r):
    if name=='hall':
        street(m)
    if name=='interchange' and m.detail:
        for y in range(-21,62,3):
            GRID.box(m,'lamp',-7.65,-7.35,y,y+2.82,H+3.03,H+3.16)
    if r and r.line=='Victoria':
        # Leave room under the Northern track slab at the crossing.
        for chunks in m.tris.values():
            for tri in chunks:
                h = tri[:,:,1]
                h -= .55*np.maximum(0,h-r.z-3.2)
        if m.detail:
            r.box(m,'blue',-7,134,-1.96,-1.9,r.z+.1,r.z+.66)
            for y in np.arange(2.4,4.55,.21):
                r.box(m,'iron',-7,134,y,y+.08,r.z+3.16,r.z+3.23)
    if r and r.line=='Northern' and m.detail:
        for x in np.arange(-5,133,5.5):
            for t,u in zip(np.linspace(.01,2.45,23),np.linspace(.01,2.45,23)[1:]):
                def rib(a,b):
                    return point(r.at(a,1.65-3.61*np.cos(b)),r.z+1.05+3.49*np.sin(b))
                p,q,j,k = rib(x,t),rib(x,u),rib(x+.12,u),rib(x+.12,t)
                m.add('iron',[[p,q,j],[p,j,k]])
        for x,y in [(-7,r.door-1.6),(r.door+1.6,134)]:
            r.box(m,'iron',x,y,5.12,5.19,r.z+.04,r.z+.43)


if __name__=='__main__':
    site.build(colours,features)

views = [('street',(-11,-4,L+1.65),(9,17,L+6.2),.89),
         ('hall',(15,25,L+1.58),(12,10,L+2.6),.64),
         ('stairs',(10,20.25,L+1.58),(10,64,H+1.55),.57)]
