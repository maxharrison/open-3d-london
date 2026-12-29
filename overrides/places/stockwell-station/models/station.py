"""Stockwell. Local x follows the Northern line northeast, y points northwest."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, Tube, PLATFORM, cross_passage, escalator_well, gates, surface, passage, panel, point, side_platform, wall

ROOT = Path(__file__).parent
ORIGIN = (530500,176500)
LEVEL = 6.93
N, S = -7.8-LEVEL, -7.6-LEVEL
MID = S+3.8
grid = Axis((-35,-70),(.55,np.sqrt(1-.55**2)))
at = grid.at
outline = np.array([(-54.12,16.77),(-17.54,-1.85),(-24.17,-14.36),(-27.09,-19.57),
                    (-29.15,-23.28),(-31.67,-21.87),(-33.91,-20.63),(-41.3,-16.54),
                    (-43.47,-15.83),(-45.31,-19.18),(-47.51,-18.65),(-47.02,-21.91),
                    (-52.92,-23.51),(-55.3,-15.47),(-57.34,-20.53),(-71.05,-13.7),(-66.21,-1.63)])
front = Axis(outline[4],outline[1]-outline[4])
doors = [(3.2,8.55),(10.1,16.1)]
outline = np.delete(outline,[2,3],axis=0)
hall = s.Polygon(outline)
cut = np.array(hall.buffer(-.22,join_style='mitre').exterior.coords)[:-1]
paint = dict(tile=0xEBE7DF,stone=0x754C41,iron=0x23232B,green=0xC38A41,
             steel=0x969999,blue=0x182C57,wood=0x55362F,lamp=0xFFFFFA)
# Track y, southwest platform end and side of the back wall in plan.
tracks = {1:(21.5,-125,-1),2:(2.25,-81,1),3:(-2.25,-81,-1),4:(-21.5,-81,1)}
links = {1:[-41,-25,-13,-7,0],2:[-41,-25,-10,-4,2.6],
         3:[-46,-24,0,28.5,34.3,40.5],4:[-46,-24,0,28.5,34.3,40.5]}
# Each bank ends in a different concourse.
banks = [(48,37,34,12,N),(56,37,65,20,MID)]
shafts = [(Axis(at(x,y),at(a,b)-at(x,y)),np.hypot(a-x,b-y),h) for x,y,a,b,h in banks]
stairs = (-13.35,-9.85)


def building(m):
    floor = hall
    for axis,length,h in shafts:
        floor = escalator_well(m,floor,axis,length,h)
    surface(m,floor,0,'steel')
    surface(m,hall,4.4,'tile',True)
    m.prism('stone',outline,4.4,8.9,'iron')
    for i,a in enumerate(outline):
        if i != 1:
            wall(m,a,outline[(i+1)%len(outline)],0,4.4,'stone',False)
    width = np.linalg.norm(outline[1]-front.o)
    front.box(m,'steel',0,width,-.23,.46,-.18,0)
    for a,b in [(0,3.2),(8.55,10.1),(16.1,width)]:
        front.box(m,'tile',a,b,-.12,.12,0,4.4)
    front.box(m,'tile',0,width,-.12,.12,3.15,4.4)
    front.box(m,'blue',-.35,18,-1.28,.12,3.12,3.59)
    front.box(m,'stone',17.45,width,-.25,.14,0,9.65)
    if not m.detail:
        return
    # The taller corner block turns onto the long brick elevation.
    flank = Axis(outline[1],outline[0]-outline[1])
    flank.box(m,'stone',0,7,-.14,.2,0,9.65)
    flank.box(m,'iron',7,40.8,-.2,.1,4.32,4.55)
    flank.box(m,'tile',7,40.8,-.16,.11,3.2,4.32)
    for x in (8,9.5,11,16,17.5,27,28.5,30,35,36.5):
        flank.box(m,'iron',x,x+1,-.2,0,6,7.6)
        flank.box(m,'blue',x+.08,x+.92,-.22,-.2,6.08,7.52)
        flank.box(m,'steel',x,x+1,-.24,-.21,6.75,6.84)
    for x in (8,14,20,26,32):
        flank.box(m,'iron',x,x+4.65,-.17,.1,.14,3.1)
        flank.box(m,'steel',x+.13,x+4.52,-.19,-.17,.24,2.97)
        flank.box(m,'blue',x-.2,x+4.85,-.7,.1,3.05,3.27)
    front.box(m,'iron',0,17.45,-.16,.1,4.37,4.55)
    front.box(m,'tile',0,17.45,-.16,.1,8.77,8.9)
    for z in np.arange(4.62,8.74,.14):
        front.box(m,'wood',0,17.45,-.012,.01,z,z+.012)
    for x in np.arange(.18,17.4,.32):
        front.box(m,'wood',x,x+.009,-.013,.01,4.56,8.75)
    for x in np.arange(.1,17.45,.3):
        front.box(m,'steel',x,x+.012,-.13,-.12,3.62,4.35)
    front.box(m,'steel',0,17.45,-.15,-.12,4.03,4.045)
    front.box(m,'steel',-.35,18,-1.3,-1.28,3.47,3.54)
    front.box(m,'iron',0,17.45,-.12,.1,8.88,8.96)
    for x in (4.9,6.35,10.2,11.5,12.8,14.1):
        lo = 6 if x<9 else 6.51
        front.box(m,'iron',x,x+1,-.09,0,lo,7.43)
        front.box(m,'steel',x+.07,x+.93,-.1,-.09,lo+.07,7.36)
        front.box(m,'steel',x-.04,x+1.04,-.15,0,lo-.07,lo)
        if x<9:
            front.box(m,'iron',x,x+1,-.13,0,6.72,6.79)
    for a,b in doors:
        for x in (a,b):
            front.box(m,'green',x-.055,x+.055,-.18,.2,0,3.13)
        front.box(m,'lamp',a,b,-.95,-.77,3.07,3.12)
    for x in (1,8.67,16.2):
        front.box(m,'iron',x,x+1.14,-.16,-.11,.6,2.47)
        front.box(m,'steel',x+.06,x+1.08,-.18,-.16,.66,2.41)
    for x in range(44,62,4):
        grid.box(m,'lamp',x,x+.21,25,56,4.23,4.38)
    for y in np.arange(23.2,30,.8):
        grid.box(m,'iron',43,59,y,y+.009,0,.004)
    for x in np.arange(43,59,.8):
        grid.box(m,'iron',x,x+.009,23.2,30,0,.004)
    for axis,length,h in shafts:
        for v in (-2.66,2.66):
            for z in np.arange(.18,3.3,.22):
                panel(m,axis,'steel',0,3.2*length/-h,v,z,z+.012)
            panel(m,axis,'blue',0,3.2*length/-h,v,1.02,1.16)
    for x in (59,60.4,61.8):
        grid.box(m,'blue',x,x+1.23,26,26.75,0,2.23)
        grid.box(m,'steel',x+.09,x+1.14,26.74,26.79,.18,2.1)
        grid.box(m,'iron',x+.24,x+.96,26.78,26.83,1.14,1.78)


def portal(axis,d):
    return [((p-grid.o)@grid.u,(p-grid.o)@grid.v) for p in axis.opening(d,2.55)]


def access(m):
    building(m)
    gates(m,Axis(at(52,34),grid.v),0,.13)
    for a,b in ((42.3,49.6),(54.4,62)):
        grid.box(m,'steel',a,b,29.6,29.75,0,1.1)
    es,d,h = shafts[0]
    right,left = portal(es,d)
    # The long landing narrows into a spine between the two northbound platforms.
    head = s.Polygon([(6,10.1),(30,8.5),(35.1,8.5),left,right,(31,14.6),(6,13.1)])
    head = head.union(s.box(-14.5,10.1,7,13.1))
    holes = [[left,right]]
    for p,y in [(1,16.2),(2,7.55)]:
        for x in links[p][2:]:
            head = head.union(s.box(x-1.4,min(y,11),x+1.4,max(y,12)))
            holes.append([(x-1.4,y),(x+1.4,y)])
    passage(m,grid,head,holes,N)
    es,d,h = shafts[1]
    a,b = portal(es,d)
    mid = s.Polygon([(60,-15.4),(68,-15.4),(68,18),b,a,(62,17),(62,-7.8),(60,-7.8)])
    mid = mid.union(s.box(60,4.35,63,7.15))
    holes = [[a,b]]
    low = s.box(27.1,-15.4,53,-7.8)
    exits = []
    for y in (*stairs,5.75):
        bottom = N if y>0 else S
        holes.append([(60,y-1.4),(60,y+1.4)])
        if y<0:
            exits.append([(53,y-1.4),(53,y+1.4)])
        flight = Axis(at(60,y),-grid.u)
        flight.box(m,'iron',-.06,.01,-1.4,1.4,MID-.3,MID)
        flight.stairs(m,0,7,1.4,MID,bottom,22 if y>0 else 21)
        for v in (-1.4,1.4):
            flight.box(m,'tile',0,7,v-.07,v+.07,MID-.3,MID+3.2,MID-bottom)
        flight.box(m,'tile',0,7,-1.4,1.4,MID+3.2,MID+3.35,MID-bottom)
        flight.box(m,'tile',-.08,.08,-1.4,1.4,MID+3.202,MID+3.32)
        flight.box(m,'tile',6.92,7.08,-1.4,1.4,bottom+3.202,bottom+3.32)
        if m.detail:
            flight.box(m,'lamp',0,7,-.1,.1,MID+3.08,MID+3.19,MID-bottom)
    passage(m,grid,mid,holes,MID)
    for y in (-16.2,-7.55):
        for x in links[3][3:]:
            low = low.union(s.box(x-1.4,min(y,-11),x+1.4,max(y,-10)))
            exits.append([(x-1.4,y),(x+1.4,y)])
    passage(m,grid,low,exits,S)
    if m.detail:
        for a,b,y,h in [(-14,30,11.6,N),(28,52,-11.6,S)]:
            grid.box(m,'lamp',a,b,y-.12,y+.12,h+3.1,h+3.18)
        grid.box(m,'lamp',64.8,65.1,-14,17,MID+3.1,MID+3.18)


def platforms(m, north):
    h = N if north else S
    for p in ((1,2) if north else (3,4)):
        y,x,sign = tracks[p]
        start = x if sign>0 else x+134
        rail = Axis(at(start,y),sign*grid.u)
        openings = [((a-start)*sign-1.4,(a-start)*sign+1.4) for a in links[p]]
        side_platform(m,rail,h,openings,end_stair=p==2)
    for x in (links[1][:2] if north else links[3][:3]):
        cross_passage(m,Axis(at(x,7.55 if north else -16.2),grid.v),8.65,h)


def write_tracks():
    rows = []
    for p,(y,x,sign) in tracks.items():
        def xyz(d):
            e,n = at(d,y)+ORIGIN
            return [round(e,3),round(n,3),-8.78 if p<=2 else -8.58]
        # The extra seven metres under the vault precede the local axis origin.
        ends = [x-32,x,x+134,x+159] if sign>0 else [x-25,x,x+134,x+166]
        rows.append(dict(station='Stockwell',line='Northern' if p in (2,3) else 'Victoria',
                         platform=p,direction='northbound' if p<=2 else 'southbound',
                         points=[xyz(d) for d in (ends if p<=2 else ends[::-1])],
                         stop=xyz(x+67),doors='left' if p in (2,3) else 'right'))
    (ROOT/'tracks.json').write_text(json.dumps(rows,indent=2)+'\n')


if __name__ == '__main__':
    write_tracks()
    for detail in (True,False):
        for name,h in [('station',S),('northbound',N),('southbound',S)]:
            model = Tube(paint if name=='station' else PLATFORM,detail,h)
            if name=='station':
                access(model)
            else:
                platforms(model,name=='northbound')
            model.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
