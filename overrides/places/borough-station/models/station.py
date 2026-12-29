"""Borough. The local x axis follows the tracks towards London Bridge."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import (Axis, Tube, PLATFORM, gates, lift_front, panel, passage,
                  side_platform, spiral_shaft, surface, wall)

ROOT = Path(__file__).parent
ORIGIN = (532500,179700)
LEVEL = 4.43
N, S = -12.1-LEVEL, -14.8-LEVEL
H = N+3.2
grid = Axis((-68.6,40),(.65,.76))
at = grid.at
shaft = Axis(at(0,24.8),-grid.u)
outline = np.array([(-80,44.12),(-93.85,53.24),(-89.17,63.9),(-79.36,60.05),
                    (-77.47,58.37),(-76.44,56.15),(-75.46,53.71),(-75.64,50.87)])
hall = s.Polygon(outline)
cut = np.array(hall.buffer(-.2,join_style='mitre').exterior.coords)[:-1]
front = Axis((outline[0]+outline[-1])/2,outline[-1]-outline[0])
paint = dict(tile=0xE8DDC9,stone=0x8D493E,iron=0x29272B,green=0xF6C429,
             steel=0x969B9E,blue=0x1B2450,wood=0xF6C429,lamp=0xFFFFFB)


class Track(Axis):
    """Ease out of the straight section beneath the hall along the mapped bends."""
    def __init__(self,north):
        self.north = north
        super().__init__(at(-134,3.85) if north else at(26,-3.85),grid.u)
        self.joints = (0,*range(10,131,10))

    def at(self,x,y):
        start,radius = (134,800) if self.north else (0,300)
        if (x-start)*(1 if self.north else -1)>=0:
            return super().at(x,y)
        d = np.clip(x,0,134)
        t = (d-start)/radius
        along = start+(radius-y)*np.sin(t)+(x-d)*np.cos(t)
        across = y+(radius-y)*(1-np.cos(t))+(x-d)*np.sin(t)
        return super().at(along,across)

    def box(self,m,mat,a,b,c,d,lo,hi,drop=0):
        for x in (*self.joints,134):
            if a+.0001<x<b-.0001:
                super().box(m,mat,a,x,c,d,lo,hi)
                a = x
        super().box(m,mat,a,b,c,d,lo,hi,drop)


rails = (Track(True),Track(False))


def building(m):
    well = s.Polygon([shaft.at(x,y) for x,y in [(-3.4,-3.4),(3.4,-3.4),(3.4,3.4),(-3.4,3.4)]])
    surface(m,hall.difference(well),0,'steel')
    surface(m,hall,3.95,'tile',True)
    m.prism('tile',outline,3.95,5.18,'iron')
    for i,(a,b) in enumerate(zip(outline,outline[1:])):
        wall(m,a,b,0,3.95,'tile',False)
        edge = Axis(a,b-a)
        size = np.linalg.norm(b-a)
        if m.detail:
            for lo,hi,mat in [(0,.16,'iron'),(.16,1.25,'stone'),(2.37,3.34,'stone'),
                              (4.74,4.85,'steel'),(5.07,5.24,'iron')]:
                edge.box(m,mat,-.04,size+.04,.07,.16,lo,hi)
            for x in np.arange(.32,size,.32):
                panel(m,edge,'iron',x,x+.008,.17,.16,5.05)
            for z in np.arange(.24,5.1,.24):
                panel(m,edge,'iron',0,size,.169,z,z+.007)
            for z in np.arange(.24,3.95,.24):
                panel(m,edge,'steel',0,size,-.1,z,z+.011)
            for x in np.arange(.13,size,.13):
                panel(m,edge,'steel',x,x+.008,-.101,0,3.94)
            panel(m,edge,'iron',0,size,-.11,0,.32)
            if i in (2,3,5):
                edge.box(m,'iron',.22,size-.22,.15,.21,1.56,2.34)
                for x in np.arange(.25,size-.4,.32):
                    edge.box(m,'steel',x,x+.29,.21,.23,1.59,2.31)
    for side in (-1,1):
        front.box(m,'stone',side*2.13,side*4.1,-.16,.14,0,3.95)
    front.box(m,'tile',-2.13,2.13,-.16,.14,3.15,3.95)
    front.box(m,'stone',-4.04,4.04,-.18,.1,3.37,3.85)
    front.box(m,'steel',-2.2,2.2,-.23,.23,-.16,0)
    front.box(m,'blue',-3.95,3.95,-1.11,.17,3.12,3.44)
    gates(m,Axis(at(0,19.4),grid.v),0,.13)
    # Plant enclosure above the curved frontage and the smaller cylindrical bay.
    roof = np.array(hall.buffer(-1.75,join_style='round').exterior.coords)[:-1]
    m.prism('steel',roof,5.18,8.32,'iron')
    centre = at(3.25,17.8)
    def drum(r,lo,hi,mat):
        m.prism(mat,[centre+r*(np.cos(t)*grid.u+np.sin(t)*grid.v)
                     for t in np.arange(32)*np.pi/16],lo,hi)
    drum(3.15,5.17,8.98,'tile')
    drum(3.22,8.98,9.19,'iron')
    if not m.detail:
        return
    for lo in (5.54,7.12):
        drum(3.18,lo,lo+.62,'stone')
    for a,b in zip(roof,np.roll(roof,-1,axis=0)):
        edge = Axis(a,b-a)
        size = np.linalg.norm(b-a)
        for z in np.arange(5.25,8.28,.13):
            edge.box(m,'iron',0,size,-.03,.03,z,z+.038)
        for x in np.arange(0,size,1.2):
            edge.box(m,'tile',x,x+.064,-.065,.065,5.18,8.35)
    for x in (-1.82,1.82):
        front.box(m,'lamp',x-.12,x+.12,-.85,-.64,3.06,3.12)
    for x in (-2,2):
        grid.box(m,'lamp',x-.12,x+.12,12.9,21,3.79,3.91)
    for x in np.arange(-3.5,4,.72):
        grid.box(m,'iron',x,x+.009,12.6,21.2,0,.004)


def spiral(m):
    spiral_shaft(m,shaft,H)
    for h in (0,H):
        for x in (4.83,-3.84):
            lift_front(m,Axis(at(x,20.87),grid.u),h)
            grid.box(m,'tile',x-1.15,x+1.15,20.92,21.4,h,h+3.2)
            if m.detail:
                for d in (-.33,.33):
                    grid.box(m,'iron',x+d-.09,x+d+.09,20.64,20.66,h+1.31,h+1.71)
                grid.box(m,'steel',x-1.15,x+1.15,20.9,20.92,h+2.66,h+2.75)
        if m.detail:
            frame = Axis(at(0,21.4),grid.u)
            a,b = (-.95,3.4) if h==0 else (-3.4,.95)
            for x in np.arange(a,b,.14):
                panel(m,frame,'steel',x,x+.009,-.09,h,h+3.18)
            for z in np.arange(.2,3.18,.2):
                panel(m,frame,'steel',a,b,-.09,h+z,h+z+.009)
            panel(m,frame,'iron',a,b,-.1,h,h+.31)
            panel(m,frame,'iron',a,b,-.1,h+2.58,h+2.67)
    if m.detail:
        for i in range(70):
            angle = -(i+1)*np.pi/10
            u = np.cos(angle)*shaft.u+np.sin(angle)*shaft.v
            Axis(shaft.o,u).box(m,'green',1,2.86,-.027,.027,H*(i+1)/70+.01,H*(i+1)/70+.018)
        # Segmented metal lining with horizontal flanges and bolt heads.
        for i in range(20):
            a,b = np.arange(i,i+2)*np.pi/10
            def rim(t):
                return shaft.at(3.12*np.cos(t),3.12*np.sin(t))
            edge = Axis(rim(a),rim(b)-rim(a))
            lo = H+3.22 if 5<=i<10 else H
            hi = -.22 if 0<=i<5 else 3.9
            edge.box(m,'steel',0,.98,-.035,0,lo,hi)
            edge.box(m,'iron',0,.026,0,.033,lo,hi)
            for z in np.arange(H+.35,3.8,.85):
                if lo<z<hi-.1:
                    edge.box(m,'iron',0,.98,0,.052,z,z+.045)
                    for x in (.11,.44,.77):
                        edge.box(m,'steel',x,x+.06,.05,.08,z-.015,z+.06)


def landing(m):
    shape = s.union_all([s.box(-5,16,6.5,21.4),s.box(2,11,6,17),s.box(2,10,9,13),
                         s.box(6,-2.1,9,12)])
    holes = [[(.95,21.4),(2.95,21.4)],[(6,5.95),(6,8.75)],[(9,-1.75),(9,1.05)]]
    passage(m,grid,shape,holes,H)
    for x,y,sign,run,bottom,n in [(6,7.35,-1,6,N,18),(9,-.35,1,10,S,33)]:
        stair = Axis(at(x,y),grid.u*sign)
        stair.stairs(m,0,run,1.4,H,bottom,n)
        stair.box(m,'iron',-.06,.01,-1.4,1.4,H-.24,H)
        for side in (-1.4,1.4):
            stair.box(m,'tile',0,run,side-.065,side+.065,H-.24,H+3.2,H-bottom)
        stair.box(m,'tile',0,run,-1.4,1.4,H+3.2,H+3.37,H-bottom)
        for d,z in [(0,H),(run,bottom)]:
            stair.box(m,'tile',d-.07,d+.07,-1.4,1.4,z+3.202,z+3.35)
            stair.box(m,'iron',d-.07,d+.07,-1.4,1.4,z-.18,z-.002)
        if m.detail:
            stair.box(m,'lamp',0,run,-.12,.12,H+3.06,H+3.19,H-bottom)
    if m.detail:
        grid.box(m,'lamp',7.38,7.64,-1.6,11.9,H+3.08,H+3.19)


def write_tracks():
    rows = []
    for i,rail in enumerate(rails):
        def xyz(x):
            e,n = rail.at(x,0)+ORIGIN
            return [round(e,3),round(n,3),-15.78 if i else -13.08]
        path = [xyz(x) for x in sorted((-32,-7,*rail.joints,67,134,159))]
        rows.append(dict(station='Borough',line='Northern',branch='Bank',platform=i+1,
                         direction='southbound' if i else 'northbound',points=path[::-1] if i else path,
                         stop=xyz(67),doors='right' if i else 'left'))
    (ROOT/'tracks.json').write_text(json.dumps(rows,indent=2)+'\n')


if __name__ == '__main__':
    write_tracks()
    for detail in (True,False):
        suffix = '.glb' if detail else '-far.glb'
        for name,build in [('station',building),('spiral',spiral),('passage',landing)]:
            m = Tube(paint,detail,H)
            build(m)
            m.save(ROOT/(name+suffix),asset_extras={'underground':True})
        for i,name in enumerate(('northbound','southbound')):
            m = Tube(dict(PLATFORM,blue=0x423441),detail,S if i else N)
            rail = Track(i==0)
            if detail:
                rail.joints = tuple(sorted((*range(0,134,5),67)))
            side_platform(m,rail,m.platform_level,[],end_stair=i==0,start_stair=i==1)
            # Back the rounded float32 seam between the bed and the cap.
            for x in (-32,159):
                rail.box(m,'iron',x-.05,x+.05,-2,2,m.platform_level-1.59,m.platform_level-1.36)
            m.save(ROOT/(name+suffix),asset_extras={'underground':True})
