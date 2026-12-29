"""Leicester Square between Charing Cross Road and Cranbourn Street."""
from pathlib import Path
import numpy as np

from tube import Axis, PLATFORM, point, panel, lining
from tube_large import flight, returns
from tube_hub import track, gallery, tube_pair, concourse, write_station

ROOT = Path(__file__).parent
ORIGIN = (530000,180800)
LEVEL = 20
H,N,P = -6.3,-26.5,-33.2
northern = Axis((-24,65),(-.054,1))
piccadilly = Axis((24,41),(1,.6))
buildings = [
    (22.4,[[-4.9, 47.84], [-5.07, 60.43], [-15.32, 60.0], [-14.82, 34.23], [-13.15, 33.99], [15.08, 53.09], [14.12, 54.71], [14.0, 60.05], [6.94, 59.85], [4.05, 58.92], [1.59, 52.33], [1.58, 49.07], [0.51, 48.03]]),
    (19.5,[[-42.37, 50.92], [-45.02, 47.11], [-46.4, 26.11], [-36.15, 20.67], [-34.12, 23.74], [-33.16, 49.21], [-34.33, 50.51]]),
    (13.4,[[-13.09, 13.22], [-12.91, 9.11], [-5.62, 9.21], [-6.12, 17.96]]),
]
# Front centre, run, width to either side, building and ring edge.
doors = [(Axis((7.24,47.79),(-.56,.828)),10,2.1,0,4),
         (Axis((-33.77,33.10),(-.999,.038)),12,2.25,1,4),
         (Axis((-12.98,11.06),(.999,.044)),12,1.65,2,0),
         (Axis((-15.24,58.67),(1,.02)),10,1.22,0,2)]
entries = [(a,r,z) for (a,r,*_),z in zip(doors,(.18,0,-.25,.43))]
banks = [(Axis(northern.at(-27,0),northern.u),39,N),(Axis(piccadilly.at(-39,0),piccadilly.u),51,P)]
lines = [(northern,N,[18,36,58]),(piccadilly,P,[18,37,58])]
names = ['fronts','ticket','escalators','northern','piccadilly']
paint = dict(tile=0xE3E0D3,iron=0x262433,steel=0x97979A,blue=0x282B55,wood=0x885B54,
             green=0x484853,lamp=0xFFFFF6)
film = PLATFORM | dict(tile=0xF1F0E8,steel=0x9E9F99,blue=0x154A9A,wood=0x95735B)


def fronts(m):
    for i,(height,ring) in enumerate(buildings):
        mat = 'tile' if i==2 else 'wood'
        m.prism(mat,ring,4.2,height,'steel')
        for k,(p,q) in enumerate(zip(ring,ring[1:]+ring[:1])):
            a = Axis(p,np.subtract(q,p))
            span = np.linalg.norm(np.subtract(q,p))
            edges = [0,span]
            for door,r,w,j,n in doors:
                if (i,k)==(j,n):
                    t = (door.o-a.o)@a.u
                    edges = [0,t-w,t+w,span]
            for x,y in zip(edges[::2],edges[1::2]):
                if y-x>.02:
                    a.box(m,mat,x,y,-.03,.08,-1,4.2)
                    if m.detail and y-x>1.3:
                        a.box(m,'iron',x+.33,y-.33,-.08,0,.22,3.43)
            if not m.detail or span<1.6:
                continue
            for z in np.arange(4.65,height-2.5,3.55):
                a.box(m,'tile' if i else 'iron',0,span,-.18,0,z-.38,z-.14)
                for x in np.arange(.28,span-1.6,2.3):
                    a.box(m,'iron',x,x+1.52,-.1,0,z,z+2.38)
                    a.box(m,'steel',x+.73,x+.78,-.12,-.09,z,z+2.38)
            if i==0 and k==4:
                for x in np.arange(3,span-2,5.1):
                    for t in np.arange(12)*np.pi/12:
                        pts = [(x+r*np.cos(b),5.1+r*np.sin(b)) for r,b in
                               [(2.1,t),(2.36,t),(2.36,t+np.pi/12),(2.1,t+np.pi/12)]]
                        m.hexa('wood',[point(a.at(u,y),z) for y in (-.34,-.11) for u,z in pts])
    for (a,r,w,i,k),(_,_,z) in zip(doors,entries):
        a.box(m,'steel',-.25,1,-w,w,z-.3,z)
        run = 9 if i==2 else r
        a.stairs(m,1,run,w,z,H,round((z-H)/.17))
        if run<r:
            a.box(m,'steel',run,r,-w,w,H-.32,H)
        a.box(m,'tile',0,r,-w,w,4.15,4.33,-H)
        a.box(m,'tile',r,r+.1,-w,w,H+3.2,H+4.2)
        for y in (-w,w):
            a.box(m,'tile',0,r,y-.08,y+.08,-2.25 if i==2 else min(-.35,z-.35),4.18,-H)
        if i==0:
            canopy(m,a,w)
        if m.detail:
            a.box(m,'lamp',-1.14,0,-w,w,3.27,3.37)
            for x in np.arange(.3,r-.4,1.5):
                h = 3.88+H*x/r
                a.box(m,'lamp',x,x+.18,-w+.15,w-.15,h,h+.1)


def canopy(m,a,w):
    a.box(m,'blue',-1.21,.09,-w-.26,w+.26,3.37,3.87)


def ticket(m):
    # Include one entrance canopy in each adjoining room so that it stays
    # visible from the top step while the camera is still near street level.
    canopy(m,doors[1][0],doors[1][2])
    mouths = [(Axis(a.at(r,0),a.u),w) for a,r,w,*_ in doors]+[(Axis(a.o,-a.u),2.55) for a,r,z in banks]
    paths = []
    for (a,w),turns in zip(mouths,[[(0,67),(16,65),(16,34),(-17,34)],
                                   [(-55,33),(-55,24),(-18,24)],[(8,11),(16,11),(16,34)],
                                   [(1,59),(1,67)], [(-22,24),(-17,24)], [(-18,16),(-18,34)]]):
        paths.append(([a.o,a.at(3,0)],w))
        paths.append(([a.at(3,0),*turns],3.2))
    concourse(m,H,paths,mouths)
    if m.detail:
        for x in range(-12,14,4):
            for y in (31.65,36.35):
                for z in np.arange(.18,2.97,.32):
                    m.prism('wood' if int(z*3)%2 else 'tile',
                            [(x,y),(x+.42,y),(x+.42,y+.42),(x,y+.42)],H+z-.18,H+z+.14)


def escalators(m):
    canopy(m,doors[2][0],doors[2][2])
    for a,r,z in banks:
        returns(m,a,H)
        flight(m,a,r,H,z,2.55,True)
        if m.detail:
            for side in (-1,1):
                for j,x in enumerate(np.arange(.45,r-1.1,1.35)):
                    h = H+1.39-(H-z)*x/r
                    y = side*2.41
                    a.box(m,('wood','blue','green')[j%3],x,x+1.1,y-.02,y+.02,h,h+.69,1.1*(H-z)/r)


def platforms(m,line):
    a,z,links = lines[line]
    tube_pair(m,a,z,links)
    gallery(m,a,z,12,61,links,3.7)
    if m.detail:
        for d in (-1,1):
            q = Axis(a.at(-63.5*d,-9*d),a.u*d)
            # A continuous inner skin covers the kit's exposed ribs.
            profile = [(-1.91,-.19),(-1.91,1.05)]
            profile.extend((1.65-3.56*np.cos(t),1.05+3.45*np.sin(t))
                           for t in np.linspace(0,np.pi*.79,41)[1:])
            lining(m,q,z,-7,134,profile,'tile')
            for h in np.arange(.36,2.46,.18):
                def seam(k):
                    t = max(0,np.arcsin((k-1.05)/3.45))
                    return 1.65-3.548*np.cos(t),k
                lining(m,q,z,-7,134,[seam(h),seam(h+.009)],'steel')
            for x in np.arange(-6.9,133.95,.48):
                lining(m,q,z,x,x+.009,[(-1.898,.3),(-1.898,1.05),(-1.831,1.7),(-1.58,2.48)],'steel')
            for h in (.08,2.48):
                def band(x,u,depth,mat):
                    def edge(k):
                        t = max(0,np.arcsin((k-1.05)/3.45))
                        return 1.65-(3.56-depth)*np.cos(t),k
                    lining(m,q,z,x,u,[edge(h),edge(h+.21)],mat)
                band(-7,134,.012,'blue')
                for x in np.arange(-6.9,133.75,.48):
                    band(x,x+.22,.024,'tile')
                    if all(abs(x-63.5-d*t)>1.8 for t in links):
                        panel(m,q,'blue',x+.22,x,5.15,z+h,z+h+.21)
            for i,x in enumerate(np.arange(-6,130,3.6)):
                face = [(-1.87,.39),(-1.87,1.05),(-1.81,1.63),(-1.61,2.29)]
                lining(m,q,z,x,x+2.91,face,('steel','wood','steel','tile')[i%4])


def tracks():
    for i,(a,z,links) in enumerate(lines):
        for j,d in enumerate((1,-1)):
            name = ['Northern','Piccadilly'][i]
            direction = [('southbound','northbound'),('westbound','eastbound')][i][j]
            yield track('Leicester Square',ORIGIN,LEVEL,name,[2,1,4,3][2*i+j],direction,
                        Axis(a.at(0,-9*d),-a.u*d),z,70.5,'right')


if __name__ == '__main__':
    write_station(ROOT,tracks(),[(names[0],fronts,paint),(names[1],ticket,paint),(names[2],escalators,paint),
                                  (names[3],lambda m:platforms(m,0),film),
                                  (names[4],lambda m:platforms(m,1),film)])
