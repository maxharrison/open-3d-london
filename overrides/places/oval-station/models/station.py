"""Oval. The plan frame follows the northbound track, with y to its left."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, Tube, PLATFORM, escalator_well, gates, panel, passage, point, side_platform, surface, wall

ROOT = Path(__file__).parent
ORIGIN = (531200,177500)
LEVEL = 4.5
N, S = -14.6, -17.8
LOW = S-1.1
grid = Axis((-33,63),(21.96,41.84))
at = grid.at
tracks = {1:(5.5,-110),2:(-5.5,-54)}
links = (0,44)
outline = np.array([(-74.43,91.01),(-70.38,93.35),(-72.2,95.47),(-64,104.21),
                    (-45,78.77),(-44.58,73.18),(-48.7,63.87),(-56.13,69.05),
                    (-57.81,70.26),(-61.14,72.6),(-62.55,74.48),(-68.97,83.33)])
hall = s.Polygon(outline)
cut = np.array(hall.buffer(-.2,join_style='mitre').exterior.coords)[:-1]
front = Axis(outline[4],outline[3]-outline[4])
doors = [(.36,4.26),(23,27.4)]
es = Axis(at(7,36),at(24,16)-at(7,36))
length = np.hypot(17,20)
paint = dict(tile=0xE7E5DD,stone=0xB9BABB,iron=0x292B31,green=0xE9B629,
             steel=0x8A9295,blue=0x152353,wood=0x634432,lamp=0xFFFCEB)


def building(m):
    floor = escalator_well(m,hall,es,length,N)
    surface(m,floor,0,'steel')
    surface(m,hall,4.15,'tile',True)
    m.prism('stone',outline,4.15,5.12,'iron')
    for roof in [[(-63.23,84.26),(-59.56,87.02),(-55.95,82.23),(-59.61,79.48)],
                 [(-69.23,91.78),(-62.28,96.93),(-58.83,92.32),(-65.79,87.16)]]:
        m.prism('steel',roof,5.12,5.82,'stone')
    width = np.linalg.norm(outline[3]-outline[4])
    for i,a in enumerate(outline):
        if i==3:
            continue
        b = outline[(i+1)%len(outline)]
        wall(m,a,b,0,4.15,'stone',False)
        if m.detail:
            edge = Axis(a,b-a)
            size = np.linalg.norm(b-a)
            for z in np.arange(.86,5.11,.86):
                panel(m,edge,'iron',0,size,.104,z,z+.014)
            for x in np.arange(.84,size,.84):
                panel(m,edge,'iron',x,x+.013,.105,0,5.11)
    front.box(m,'steel',0,width,-.23,.34,-.15,0)
    for a,b in [(0,.36),(4.26,23),(27.4,width)]:
        front.box(m,'stone',a,b,-.1,.1,0,4.15)
    front.box(m,'stone',0,width,-.1,.1,3.15,4.15)
    # Canopy over the two doorways, with a return around the corner.
    for i in (3,4,5):
        a,b = outline[i],outline[i+1]
        edge = Axis(a,b-a)
        size = np.linalg.norm(b-a)
        edge.box(m,'tile',-.35,size+.35,2.4,2.54,4.02,4.22)
        edge.box(m,'iron',0,size,0,.14,5.11,5.2)
        if m.detail:
            for x in np.arange(.1,size,1.47):
                edge.box(m,'tile',x,x+.082,0,2.51,3.96,4.09)
                edge.box(m,'steel',x,x+.06,.08,.32,3.57,4.04)
                m.beam('tile',point(edge.at(x,.19),3.55),point(edge.at(x,1.74),4.01),
                       .064,.068,point(edge.u,0))
            edge.box(m,'tile',0,size,.28,.39,3.56,3.67)
            edge.box(m,'steel',0,size,.08,2.42,4.1,4.14)
    # A raised parapet wraps the corner above the main doorway.
    crown = [front.at(8.2,0),outline[4],outline[5],outline[5]+[-1.5,.4],front.at(8.2,1.3)]
    m.prism('stone',crown,5.12,6.65,'iron')
    gates(m,Axis(at(3,33),grid.v),0,.13)
    if not m.detail:
        return
    for i,a in enumerate(outline):
        if i==3:
            continue
        b = outline[(i+1)%len(outline)]
        edge = Axis(a,b-a)
        size = np.linalg.norm(b-a)
        for h in np.arange(.15,4,.24):
            panel(m,edge,'steel',0,size,-.097,h,h+.012)
        for t in np.arange(.48,size,.48):
            panel(m,edge,'steel',t,t+.01,-.098,0,4.1)
        panel(m,edge,'blue',0,size,-.101,.9,1.02)
        panel(m,edge,'iron',0,size,-.102,0,.18)
    for a,b in zip(crown[:2],crown[1:3]):
        edge = Axis(a,b-a)
        size = np.linalg.norm(b-a)
        for h in (5.2,5.92,6.6):
            panel(m,edge,'iron',0,size,.02,h,h+.018)
        for x in np.arange(.84,size,.84):
            panel(m,edge,'iron',x,x+.015,.021,5.12,6.65)
    side = Axis(outline[5],outline[6]-outline[5])
    for x in (.6,4.85):
        side.box(m,'iron',x,x+3.95,.1,.18,.06,3.42)
        for d in (.1,1.39,2.68):
            side.box(m,'steel',x+d,x+d+1.17,.18,.21,.27,2.77)
        side.box(m,'tile',x+.12,x+3.83,.18,.23,2.91,3.32)
    for a,b in doors:
        front.box(m,'blue',a,b,-.25,.12,3.15,3.52)
        for x in (a,b):
            front.box(m,'green',x-.078,x+.078,-.14,.21,0,3.16)
        front.box(m,'lamp',a,b,-1.45,-1.29,3.94,4)
    for a,b in [(0,.36),(4.26,23),(27.4,width),(0,width)]:
        lo,hi = (3.54,5.11) if b-a>30 else (0,3.15)
        for z in np.arange(lo+.85,hi,.85):
            panel(m,front,'iron',a,b,-.12,z,z+.012)
        for x in np.arange(a+.87,b,.87):
            panel(m,front,'iron',x,x+.014,-.122,lo,hi)
    for x in (5,7,10,12,14,18,20,28):
        front.box(m,'iron',x,x+1.27,-.17,-.11,.58,2.52)
        front.box(m,'tile',x+.05,x+1.22,-.19,-.17,.64,2.46)
    for x in (1.4,4.6):
        grid.box(m,'lamp',x,x+.16,21,35,4,4.12)
    for x in (0,1.32,2.64):
        grid.box(m,'blue',x,x+1.16,18,18.72,0,2.1)
        grid.box(m,'tile',x+.07,x+1.09,18.72,18.78,.15,2)
        grid.box(m,'iron',x+.22,x+.94,18.78,18.84,1.15,1.79)
    for x in np.arange(-3,6,.75):
        grid.box(m,'iron',x,x+.009,21,32,0,.003)
    for y in np.arange(21,32,.75):
        grid.box(m,'iron',-3,6,y,y+.009,0,.003)
    for v in (-2.66,2.66):
        for z in np.arange(.2,3.4,.22):
            panel(m,es,'steel',0,5.75,v,z,z+.01)
        panel(m,es,'blue',0,5.75,v,.84,.98)
    # Bowl lamps along the wide central divide.
    for d in np.arange(2,length-1,3):
        z = N*d/length
        es.box(m,'steel',d,d+.07,-.035,.035,z+.86,z+2.38)
        for radius,height in ((.1,2.26),(.15,2.31),(.21,2.36)):
            es.box(m,'iron',d-radius,d+radius,-radius,radius,z+height,z+height+.08)
        es.box(m,'lamp',d-.22,d+.29,-.26,.26,z+2.44,z+2.49)


def underpass(m,x,sign):
    # A low link runs beneath the northbound track, then rises to platform 2.
    stair = Axis(at(x-10*sign,13.4),sign*grid.u)
    stair.box(m,'iron',-.08,.01,-1.4,1.4,N-.3,N)
    stair.stairs(m,0,8,1.4,N,LOW,24)
    for y in (-1.4,1.4):
        stair.box(m,'tile',0,8,y-.08,y+.08,N-.32,N+3.2,N-LOW)
    stair.box(m,'tile',0,8,-1.4,1.4,N+3.2,N+3.35,N-LOW)
    stair.box(m,'tile',-.08,.08,-1.4,1.4,N+3.202,N+3.32)
    stair.box(m,'tile',7.92,8.08,-1.4,1.4,LOW+3.202,LOW+3.32)
    if m.detail:
        stair.box(m,'lamp',0,8,-.1,.1,N+3.08,N+3.19,N-LOW)
    end = x-2*sign
    landing = s.box(min(x+1.4*sign,end),10.9,max(x+1.4*sign,end),15.2)
    passage(m,grid,landing,[[(end,12),(end,14.8)],[(x-1.4,10.9),(x+1.4,10.9)]],LOW)
    axis = Axis(at(x,10.9),-grid.v)
    axis.box(m,'steel',0,7.6,-1.4,1.4,LOW-.2,LOW)
    axis.box(m,'tile',0,7.6,-1.4,1.4,LOW+2.5,LOW+2.62)
    axis.box(m,'tile',0,.12,-1.4,1.4,LOW+2.5,LOW+3.22)
    for y in (-1.4,1.4):
        axis.box(m,'tile',0,7.6,y-.07,y+.07,LOW,LOW+2.5)
        axis.box(m,'tile',7.6,11.1,y-.07,y+.07,LOW-.22,S+3.2)
        if m.detail:
            axis.box(m,'blue',0,7.6,y-.08,y+.08,LOW+.86,LOW+1)
    axis.box(m,'steel',7.6,8.35,-1.4,1.4,LOW-.2,LOW)
    axis.box(m,'steel',10.55,11.1,-1.4,1.4,S-.23,S)
    rise = Axis(at(x,.35),grid.v)
    rise.stairs(m,0,2.2,1.4,S,LOW,6)
    axis.box(m,'tile',7.6,11.1,-1.4,1.4,S+3.2,S+3.35)
    axis.box(m,'tile',7.5,7.6,-1.4,1.4,LOW+2.5,S+3.2)
    if m.detail:
        axis.box(m,'lamp',.2,7.45,-.1,.1,LOW+2.41,LOW+2.49)


def access(m):
    building(m)
    a,b = [((q-grid.o)@grid.u,(q-grid.o)@grid.v) for q in es.opening(length,2.55)]
    shape = s.Polygon([(10,10.8),(24,10.8),(24,7.6),(34,7.6),(34,19),b,a,(20,15.3),(10,15.3)])
    holes = [[a,b],[(12.6,10.8),(15.4,10.8)],[(24,7.6),(24,10.4)],
             [(10,12),(10,14.8)],[(34,12),(34,14.8)]]
    passage(m,grid,shape,holes,N)
    underpass(m,0,-1)
    underpass(m,44,1)
    if m.detail:
        grid.box(m,'lamp',10,33,12.6,12.83,N+3.08,N+3.19)


def platform_tiles(m, rail, h, openings):
    # Pale tiled dado opposite the platform and green bands around the cases.
    panel(m,rail,'tile',-7,134,-1.915,h-1.22,h-.15)
    for z in np.arange(-1.19,-.15,.13):
        panel(m,rail,'steel',-7,134,-1.909,h+z,h+z+.012)
    for t in np.arange(-7,134,.27):
        panel(m,rail,'steel',t,t+.009,-1.908,h-1.22,h-.15)
    start = -7
    for a,b in openings+[(134,134)]:
        for z in (.22,2.33):
            panel(m,rail,'blue',start,a,5.16,h+z,h+z+.075)
        panel(m,rail,'wood',start,a,5.17,h+.01,h+.21)
        start = b


def write_tracks():
    rows = []
    for p,(y,x) in tracks.items():
        def xyz(d):
            e,n = at(d,y)+ORIGIN
            return [round(e,3),round(n,3),-11.08 if p==1 else -14.28]
        ends = [x-32,x,x+134,x+159]
        rows.append(dict(station='Oval',line='Northern',platform=p,
                         direction='northbound' if p==1 else 'southbound',
                         points=[xyz(d) for d in (ends if p==1 else ends[::-1])],
                         stop=xyz(x+67),doors='left' if p==1 else 'right'))
    (ROOT/'tracks.json').write_text(json.dumps(rows,indent=2)+'\n')


if __name__ == '__main__':
    write_tracks()
    for detail in (True,False):
        suffix = '.glb' if detail else '-far.glb'
        m = Tube(paint,detail,N)
        access(m)
        m.save(ROOT/('station'+suffix),asset_extras={'underground':True})
        m = Tube(dict(PLATFORM,blue=0x215D49,tile=0xE7E1D4),detail,N)
        for p,(y,x) in tracks.items():
            openings = [(a-x-1.4,a-x+1.4) for a in ((14,) if p==1 else links)]
            rail = Axis(at(x,y),grid.u)
            h = N if p==1 else S
            side_platform(m,rail,h,openings,end_stair=p==1)
            if detail:
                platform_tiles(m,rail,h,openings)
        m.save(ROOT/('platform'+suffix),asset_extras={'underground':True})
