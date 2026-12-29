"""Clapham Common. Plan points are east and north from BNG 529400, 175300."""
from pathlib import Path

import numpy as np

from tube import Axis, Tube, PLATFORM, escalators, gates, last_stairs, platform, point, room, wall, write_tracks

PALETTE = dict(tile=0xE8E3D5, stone=0xB9A58B, iron=0x28292C, green=0x136657,
               steel=0x94999C, blue=0x202B52, wood=0x6B3924, lamp=0xFFFFF8)
H, L, P = -3.96, -17.24, -21.20


west = Axis((26.85,-8.9),(.79,.613))
east = Axis((46.2,-28.1),(3.8,5.3))
es = Axis((49.2,-11.2),(21.3,13.5))
rail = Axis((82.9,17.2),(31.3,16.1))


def pavilion():
    # The street frontage bows out between the opposite stair openings.
    w = west
    def front(y, offset=0):
        return w.at(-2.36+.063*y*y-offset,y)

    ys = np.linspace(-3.8,3.8,25 if detail else 9)
    for a,b in zip(ys,ys[1:]):
        for mat,lo,hi,d in [('stone',-.16,2.66,0),('iron',-.1,.32,.055),
                            ('iron',2.42,2.52,.06),('stone',2.52,2.72,.12)]:
            m.hexa(mat,[point(p,h) for h in (lo,hi) for p in
                        [front(a,d),front(b,d),w.at(-1.22,b),w.at(-1.22,a)]])
        if detail:
            for z in np.arange(.41,2.42,.32):
                p,q,u,v = [point(front(y,.009),h) for y,h in
                           [(a,z),(b,z),(b,z+.012),(a,z+.012)]]
                m.add('steel',[[p,q,u],[p,u,v]])
    if detail:
        for i in range(3):
            m.prism('stone',[front(y,d) for d,seq in [(0,ys[12:18]),(.68-i*.19,ys[12:18][::-1])]
                             for y in seq],-.03,.095*(i+1))
        for y in [.84,2.86,-3.19]:
            face = Axis(front(y,.047),front(y+.1)-front(y-.1))
            width = .5 if abs(y)<2 else .28
            face.box(m,'iron',-width,width,-.035,.06,.75,2.08)
            face.box(m,'tile',-width+.055,width-.055,.06,.075,.83,1.99)
        vent = Axis(front(-1.47,.045),front(-1.37)-front(-1.57))
        vent.box(m,'iron',-.48,.48,-.03,.05,1.61,2.11)
        for x in np.arange(-.45,.46,.1):
            for slope in (-.09,.09):
                m.beam('steel',point(vent.at(x,.055),1.63),point(vent.at(x+slope,.055),2.09),
                       .012,.012,point(vent.v,0))
    for sign in (-1,1):
        w.box(m,'stone',1.24,1.42,sign*1.15,sign*3.8,0,2.68)
        w.box(m,'iron',1.24,1.46,sign*1.15,sign*3.8,2.42,2.52)
        w.box(m,'stone',-1.48,1.48,sign*1.15,sign*3.83,2.59,2.73)
    w.box(m,'stone',1.15,4.2,-1.36,1.36,2.59,2.73)
    # Square soffit to circular light well, then the stepped drum and shallow dome.
    sides = 40 if detail else 8
    def rim(angle,r,h):
        return point(w.at(r*np.cos(angle),r*np.sin(angle)),h)
    rings = [(1.11,2.59),(1.07,2.63),(1.07,2.71),(1.14,2.76),(1.14,3.32),
             (1.8,3.32),(1.8,2.73),(1.92,2.73),(1.92,2.82),(1.83,2.88),
             (1.83,3.32),(1.88,3.36),(1.88,3.44),(1.76,3.49)]
    dome = [(1.76*np.cos(t),3.49+1.02*np.sin(t)) for t in np.linspace(0,1.5,11 if detail else 5)]
    def band(a,b,mat,r,h,t,k,reverse=False):
        p,q,u,v = rim(a,r,h),rim(b,r,h),rim(b,t,k),rim(a,t,k)
        if t==0:
            m.add(mat,[[p,q,u]])
        else:
            m.add(mat,[[u,q,p],[v,u,p]] if reverse else [[p,q,u],[p,u,v]])
    def corner(angle):
        return rim(angle,1.16/max(abs(np.sin(angle)),abs(np.cos(angle))),2.59)
    for j in range(sides):
        a,b = np.arange(j,j+2)*2*np.pi/sides
        p,q,u,v = corner(a),corner(b),rim(b,1.11,2.59),rim(a,1.11,2.59)
        m.add('tile',[[u,q,p],[v,u,p]])
        for i,((r,h),(t,k)) in enumerate(zip(rings,rings[1:])):
            band(a,b,'blue' if i==9 else 'iron' if i in (7,11) else 'tile' if i<5 else 'stone',r,h,t,k,i<6)
        for (r,h),(t,k) in zip(dome,dome[1:]):
            band(a,b,'steel',r,h,t,k)
            band(a,b,'tile',r,h,t,k,True)
            if detail and j%2==0:
                m.beam('iron',rim(a,r,h),rim(a,t,k),.054,.036,point(w.at(-np.sin(a),np.cos(a))-w.o,0))
        # Underside of the socket where the dome ribs meet.
        m.add('iron',[[rim(b,*dome[-1]),rim(a,*dome[-1]),point(w.o,dome[-1][1])]])
        finial = [(.125,4.50),(.095,4.57),(.18,4.71),(.13,4.84),(0,4.9)]
        for start,end in zip(finial,finial[1:]):
            band(a,b,'steel',*start,*end)
    if detail:
        for j in range(16):
            a,b = np.arange(j,j+2)*np.pi/8
            band(a,b,'iron',.24,4.34,.24,4.52)
            band(a,b,'iron',.24,4.34,.09,4.31,True)
            band(a,b,'stone',.09,4.31,.09,4.21)
            band(a,b,'lamp',.09,4.21,.13,4.12)
            band(a,b,'lamp',.13,4.12,.01,4.01)


def entrances():
    w = west
    w.box(m,'iron',-1.15,1.15,-1.15,1.15,-1.7,-1.44)
    for sign in (-1,1):
        flight = Axis(w.at(0,3.8*sign),-sign*w.v)
        flight.stairs(m,0,2.65,1.15,0,-1.44,8)
        for y in (-1.15,1.15):
            wall(m,flight.at(0,y),flight.at(2.65,y),-1.44,2.6,inside=-np.sign(y),bond=True)
            if detail:
                flight.box(m,'wood',0,2.65,y*.87,y*.93,.88,.95,1.44)
                flight.box(m,'iron',0,.1,y*.9,y*1.12,0,2.48)
        w.box(m,'stone',-1.46,1.46,sign*3.8,sign*4.12,2.36,2.7)
        w.box(m,'blue',-1.47,1.47,sign*4.12,sign*4.16,2.37,2.59)
    wall(m,w.at(-1.15,-1.15),w.at(-1.15,1.15),-1.44,2.6,inside=-1,bond=True)
    w.stairs(m,1.15,6.15,1.15,-1.44,H,14)
    for sign in (-1,1):
        wall(m,w.at(1.15,sign*1.15),w.at(4.1,sign*1.15),H,2.6,inside=-sign,bond=True)
        wall(m,w.at(4.1,sign*1.15),w.at(6.15,sign*1.15),H,-.45,inside=-sign,bond=True)
        w.box(m,'stone',1.15,4.1,sign*1.24,sign*1.34,0,2.65)
        if detail:
            for a,b in zip(np.linspace(0,np.pi/2,7),np.linspace(0,np.pi/2,7)[1:]):
                def turn(t):
                    return point(w.at(1.15-.15*np.cos(t),sign*(1.15-.15*np.sin(t))),-.52)
                m.beam('wood',turn(a),turn(b),.065,.075,(0,1,0))
            w.box(m,'wood',1.15,6.15,sign*.96,sign*1.03,-.56,-.48,2.52)
            w.box(m,'iron',1.15,4.11,sign*1.34,sign*1.37,2.47,2.55)
    w.box(m,'tile',4.1,6.15,-1.25,1.25,-.45,-.25)
    w.box(m,'stone',4.0,4.2,-1.25,1.25,-.45,2.8)
    w.box(m,'tile',6.05,6.15,-1.15,1.15,H+3.2,-.45)
    pavilion()
    east.stairs(m,0,6.5,1.8,0,H,22)
    for y in (-1.8,1.8):
        wall(m,east.at(0,y),east.at(6.5,y),H,2.55,'stone',False)
        if detail:
            east.box(m,'iron',.2,6.25,y-.12,y+.12,.95,1.04,3.7)
            east.box(m,'blue',.45,5.95,y-.1,y+.1,2.18,2.32)
    if detail:
        east.box(m,'iron',-.56,6.66,-2.03,2.03,2.54,2.62)
        for y in (-1.8,1.8):
            east.box(m,'steel',-.14,.16,y-.16,y+.16,-.25,2.57)
            for x in (.42,2.34,4.26):
                east.box(m,'blue',x,x+1.86,y*1.051,y*1.066,.46,2.15)
                east.box(m,'steel',x+.06,x+1.8,y*1.067,y*1.077,.52,2.01)
        for x in (1,3,5):
            east.box(m,'lamp',x,x+.24,-.56,.56,2.49,2.54)
    east.box(m,'steel',-.55,6.65,-2.02,2.02,2.55,2.82)
    east.box(m,'stone',6.42,6.62,-1.9,1.9,H+3.2,2.55)


def concourse():
    room(m,[east.opening(6.5,1.8)[::-1], [np.array([52,-18])],
          es.opening(0,2.55), [np.array([39,-2.1])], [np.array([34,-2.1])],
          west.opening(6.15,1.15)[::-1], [np.array([35,-14])], [np.array([45,-21])]],H)
    gates(m, es, H)
    length = np.hypot(21.3,13.5)
    escalators(m, es, length, H, L, 75)
    spur = Axis((75.435,3.575),(6.85,-7.13))
    room(m,[es.opening(length,2.55)[::-1], spur.opening(0,1.1), [np.array([79,7])],
          rail.opening(-7,1.15), [np.array([70,10])]],L)
    room(m,[spur.opening(0,1.1)[::-1],[spur.at(9,-1.1)],[spur.at(9,4)],[spur.at(6.8,4)],[spur.at(6.8,1.1)]],L)
    core = Axis((74,8),(.5,1))
    core.box(m,'tile',-1.35,1.35,-.8,.8,L,L+3.2)
    core.box(m,'green',-1.37,1.37,-.82,.82,L+.9,L+1.12)
    last_stairs(m, rail, L, P, 22)


if __name__ == '__main__':
    write_tracks(Path(__file__).with_name('tracks.json'), 'Clapham Common', (529400,175300), 22, rail, P)
    for detail in (True,False):
        m = Tube(PALETTE, detail, P)
        entrances()
        concourse()
        suffix = '.glb' if detail else '-far.glb'
        m.save(Path(__file__).with_name('station'+suffix),asset_extras={'underground':True})
        m = Tube(PLATFORM, detail, P)
        platform(m, rail, P)
        m.save(Path(__file__).with_name('platform'+suffix),asset_extras={'underground':True})
