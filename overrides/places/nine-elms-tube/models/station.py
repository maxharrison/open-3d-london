"""Nine Elms. East along the station box, with the island centred at y=0."""
from pathlib import Path
import numpy as np
import shapely as s
from tube import Axis, passage, lift_front, point
from tube_extension import Island, GRID, bank, barrier, bench

ROOT = Path(__file__).parent
L,P = 3.1,-16.2
site = Island(ROOT,'Nine Elms',(529986,177346),(.96,-.278),L,P,70.5,10,5.6)
host = {'way/972608250':8}
photos = [110293467,110293477,110293481,110293490,110293476]
W = 3.32
hall = s.box(55,-14.8,76.1,15.3)
# Four pale columns divide the front into three bays, each with a wide doorway.
columns = np.linspace(-14.8,15.3,4)
bays = [(a+.34,b-.34) for a,b in zip(columns,columns[1:])]
site.exits = [[(76.1,(a+b)/2-3.5),(76.1,(a+b)/2+3.5)] for a,b in bays]
site.wells = [s.box(19,-W,55,W)]
site.cuts = [hall.union(site.wells[0]).buffer(-.045,join_style='mitre')]
es = Axis((55,0),(-1,0))


def colours(name):
    if name=='hall':
        return dict(tile=0xDDD2BE,steel=0xA7A5A0,blue=0x374554,wood=0xC6AF78,green=0x2B3F9A,concrete=0x86888A)
    return dict(tile=0xD4D4CE,steel=0x898986,blue=0x393D43)


def street(m):
    box = lambda mat,a,b,c,d,z,h: GRID.box(m,mat,a,b,c,d,L+z,L+h)
    passage(m,GRID,hall,site.exits+[es.opening(0,W)],L,8.58)
    box('concrete',1.4,18.96,-14.8,15.3,0,9.88)
    box('concrete',18.96,55,-14.8,-W,0,9.88)
    box('concrete',18.96,55,W,15.3,0,9.88)
    box('concrete',1.35,76.44,-15.05,15.55,8.9,10.32)
    for y,d in ((-14.8,-1),(15.3,1)):
        box('concrete',55,65,*sorted((y,y+d*.14)),0,8.9)
        # Black louvres between the concrete frames.
        for x in np.arange(3,55,10.3):
            for lo,hi in [(.42,4.27),(5.09,8.6)]:
                box('iron',x,x+8.53,*sorted((y,y+d*.2)),lo,hi)
                if m.detail:
                    for z in np.arange(lo+.1,hi,.21):
                        box('blue',x,x+8.53,*sorted((y+d*.2,y+d*.23)),z,z+.034)
    # The south corner bay repeats the front: glass above, a plain blue band and dark metal below. No photo shows the north.
    box('blue',65,75.7,-14.92,-14.8,4.9,8.9)
    box('iron',65,75.7,-14.92,-14.8,0,4.9)
    box('green',65.4,75.6,-14.98,-14.92,3.4,4.1)
    box('concrete',65,75.7,15.3,15.44,0,8.9)
    if m.detail:
        for x in np.arange(65,75.8,1.19):
            box('iron',x,x+.09,-14.97,-14.92,4.9,8.9)
    # The canopy runs round the corner.
    box('wood',76.1,80.2,-18.6,17.4,4.35,4.72)
    box('wood',63.5,76.1,-18.6,-14.8,4.35,4.72)
    box('iron',76.12,76.3,-14.8,15.3,3.2,4.9)
    for y in columns:
        box('tile',75.7,76.7,y-.5,y+.5,0,8.9)
    for (a,b),((_,c),(_,d)) in zip(bays,site.exits):
        box('green',76.3,76.38,a,b,3.4,4.1)
        box('iron',76.12,76.3,a,c,0,3.2)
        box('iron',76.12,76.3,d,b,0,3.2)
        box('blue',76.22,76.3,a,b,4.9,8.9)
        box('blue',75.92,75.98,a,b,4.9,8.48)
        if m.detail:
            for y in np.linspace(a,b,9):
                box('iron',76.29,76.37,y-.04,y+.04,4.9,8.9)
                box('iron',75.88,75.93,y-.04,y+.04,4.9,8.48)
    for y in (-8.8,8.8):
        lift_front(m,Axis((55.15,y),(0,1)),L)
    barrier(m,Axis((65,0),(0,1)),L,np.arange(-12.8,13,1.6))
    if m.detail:
        for y in np.arange(-14.55,15,.28):
            box('wood',55.1,75.94,y,y+.062,8.4,8.55)
        for x in np.arange(57,76,3.4):
            box('lamp',x,x+.12,-14,14,8.25,8.36)
        for y in np.arange(-14,15,1.72):
            box('steel',79,79.18,y,y+.18,0,.98)
        for x in np.arange(56,75,1.4):
            box('steel',x,x+.012,-14.7,15.18,0,.004)


def escalators(m):
    bank(m,es,36,W,L,P,4)
    # The escalators rise through an open well in the platform ceiling.
    roof = P+site.height
    GRID.box(m,'tile',18.86,19,-W,W,roof,L+8.65)
    GRID.box(m,'tile',55,55.12,-W,W,roof,L)
    GRID.box(m,'tile',55,55.12,-W,W,L+3.2,L+8.65)
    GRID.box(m,'tile',19,55,-W,W,L+8.55,L+8.65)
    for y in (-W,W):
        GRID.box(m,'tile',19,55,y-.07,y+.07,roof,L+8.6)
        if m.detail:
            for x in np.arange(20,55,1.3):
                GRID.box(m,'steel',x,x+.018,y-.08,y+.08,roof,L+8.5)
    m.hexa('steel',[point((x,y),z) for z0,z1 in [(P-.2,P-.2),(P-.05,L-.1)]
                    for x,y,z in [(19,-W,z0),(55,-W,z1),(55,W,z1),(19,W,z0)]])

    if m.detail:
        for y in (-2.4,0,2.4):
            GRID.box(m,'lamp',19,55,y-.067,y+.067,L+8.41,L+8.5)
        for x in np.arange(22,54,4):
            GRID.box(m,'steel',x,x+.16,-W,W,L+7.35,L+8.5)
        GRID.box(m,'blue',18.98,19.12,-2,2,L-1.2,L+1.73)


def island(m):
    site.platform(m)
    for x in np.arange(-64,68,9):
        for y in (-4.67,4.67):
            GRID.box(m,'tile',x-.74,x+.74,y-.62,y+.62,P,P+5.59)
            GRID.box(m,'iron',x-.8,x+.8,y-.68,y+.68,P,P+.22)
        if m.detail:
            for y in (-5.37,5.37):
                GRID.box(m,'steel',x-.4,x+.4,y-.05,y+.05,P+4.73,P+5.6)
            if not 18<x<56:
                GRID.box(m,'steel',x-.41,x+.41,-4.95,4.95,P+4.64,P+5.6)
                GRID.box(m,'lamp',x-.13,x+.13,-3.9,3.9,P+4.53,P+4.62)
    if m.detail:
        for x in (-58,-32,-7,8,60):
            bench(m,x,0,P)
        for y in (-4,4):
            GRID.box(m,'steel',-70,70,y-.23,y+.23,P+4.68,P+5.6)


parts = dict(hall=street,escalators=escalators,island=island,tracks=site.bores)
views = [('street',(106,-38,L+1.65),(62,-1,L+4.7),.67),
         ('hall',(64,.8,L+1.58),(54,0,L+1.4),.68),
         ('platform',(-48,6.65,P+1.61),(-21,7.25,P+1.5),.63),
         ('island',(-47,.7,P+1.58),(-14,0,P+1.6),.57),
         ('stairs',(54,.8,L+1.58),(21,.8,P+1.55),.55)]

if __name__=='__main__':
    site.build(parts,colours)
floors = [(hall,L)]
