"""Elephant & Castle. Local plan coordinates are east and north in metres."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import (Axis, PLATFORM, Tube, gates, lift_front, panel, passage, side_platform,
                  spiral_shaft, surface, wall)

ROOT = Path(__file__).parent
ORIGIN = (532000,179100)
LEVEL = 3.45
H = -13.5
grid = Axis((0,0),(1,0))
paint = dict(tile=0xEEE6D3,stone=0x823C37,iron=0x23242B,green=0xA8C5D0,
             steel=0x94989A,blue=0x192444,wood=0xE1AA34,lamp=0xFFFFF8)
north = s.Polygon([(-37.25,-110.4),(-31.6,-110.17),(-31.55,-109.34),(-21.59,-108.72),
                   (-21.51,-79.32),(-23.05,-79.13),(-25.28,-79.36),(-27.14,-79.79),
                   (-28.85,-80.35),(-30.64,-81.27),(-32.19,-82.42),(-35.67,-86.28),
                   (-36.48,-87.79),(-37.04,-89.38),(-37.25,-91.53)])
shaft = Axis((-25.6,-102.5),(1,0))
doors = [(Axis((-33.93,-84.35),(-3.48,-3.86)),1.85),(Axis((-37.25,-107.98),(0,-1)),1.72)]
rails = [Axis((-51,-121),(0,1)),Axis((-44,6),(0,-1))]
levels = [-15.4-LEVEL,-15.3-LEVEL]
names = ['station','spiral','south-link','north-link','northbound','southbound']


baker = s.Polygon([(-75.57,49.96),(-72.71,44.87),(-74.2,39.57),(-65.82,30.82),
                   (-58.44,37.86),(-55.75,37.12),(-53.91,38.28),(-52.13,45.29),
                   (-53.21,45.58),(-51.21,52.37),(-55.46,53.5),(-55.07,55.03),
                   (-62.87,57.21),(-63.28,55.79),(-69.43,57.4),(-69.35,55.72),
                   (-74,53.57),(-75.02,53.1)])
second = Axis((-66.7,40.7),(1,0))
for index,distance,width in [(15,2.43,1.55),(0,1.54,1.28),(2,9.69,1.49)]:
    a,b = np.array(baker.exterior.coords[index:index+2])
    edge = Axis(a,b-a)
    doors.append((Axis(edge.at(distance,0),edge.u),width))

# Along the Bakerloo tracks x increases towards Lambeth North.
bank = Axis((-93,42),(-.64,.768))
B = -19.8-LEVEL
rails.extend([Axis(bank.at(89,8),-bank.u),Axis(bank.at(-38,-8),bank.u)])
levels.extend([B,B])
names.extend(['bakerloo','bakerloo-spiral','interchange','bakerloo-link','west','east'])


def well(frame):
    return s.Polygon([frame.at(x,y) for x,y in [(-3.4,-3.4),(3.4,-3.4),(3.4,3.4),(-3.4,3.4)]])


def shell(m,shape,frame,entries):
    surface(m,shape.difference(well(frame)),0,'steel')
    surface(m,shape,3.95,'tile',True)
    cuts = []
    for face,w in entries:
        cuts.append(s.LineString([face.at(d,0) for d in (-w,w)]).buffer(.001,cap_style='flat'))
        face.box(m,'iron',-w-.04,w+.04,-.13,.13,3.15,3.95)
        face.box(m,'steel',-w-.04,w+.04,-.26,.26,-.18,0)
        for x in (-w,w):
            face.box(m,'iron',x-.055,x+.055,-.15,.15,0,3.2)
    for part in s.get_parts(shape.boundary.difference(s.union_all(cuts))):
        for a,b in zip(part.coords,list(part.coords)[1:]):
            wall(m,np.array(a),np.array(b),0,3.95,trim=False)
            if m.detail:
                edge = Axis(a,np.subtract(b,a))
                length = np.linalg.norm(edge.o-b)
                for z in np.arange(.22,3.94,.22):
                    panel(m,edge,'steel',0,length,.105,z,z+.009)
                for x in np.arange(.22,length,.22):
                    panel(m,edge,'steel',x,x+.009,.105,0,3.95)
                panel(m,edge,'iron',0,length,.11,0,.22)


def northern(m):
    shell(m,north,shaft,doors[:2])
    m.prism('green',list(north.exterior.coords)[:-1],3.95,6.48,'iron')
    grid.box(m,'green',-37.25,-21.8,-103.4,-90.5,6.48,11.45)
    grid.box(m,'iron',-37.6,-21.6,-103.75,-90.15,11.45,11.67)
    gates(m,Axis((-30,-95),(0,-1)),0,.13)
    if not m.detail:
        return
    for a,b in zip(north.exterior.coords,list(north.exterior.coords)[1:]):
        edge = Axis(a,np.subtract(b,a))
        size = np.linalg.norm(edge.o-b)
        edge.box(m,'blue',-.04,size+.04,-.78,.12,3.16,3.69)
        for z in (3.94,5.19,6.42):
            edge.box(m,'iron',-.03,size+.03,-.13,0,z,z+.09)
        for x in np.arange(0,size,3.6):
            edge.box(m,'iron',x,x+.105,-.14,0,3.95,6.47)
    for x,y,u,length in [(-37.25,-90.5,(0,-1),12.9),(-37.25,-103.4,(1,0),15.45),
                         (-21.8,-90.5,(-1,0),15.45)]:
        edge = Axis((x,y),u)
        for z in np.arange(6.48,11.5,1.24):
            edge.box(m,'iron',0,length,-.08,.04,z,z+.095)
        for d in np.linspace(0,length,4):
            edge.box(m,'iron',d-.075,d+.075,-.115,.02,6.48,11.45)
    for a,b in [(-106.2,-91.6),(-91.6,-87.9)]:
        grid.box(m,'green',-37.39,-37.35,a,b,.16,3.16)
        for y in np.linspace(a,b,5):
            grid.box(m,'iron',-37.43,-37.38,y-.06,y+.06,.12,3.16)
    for x in (-35,-31,-27):
        grid.box(m,'lamp',x,x+.18,-108,-87,3.76,3.9)


def lifts(m):
    spiral_shaft(m,shaft,H)
    for h in (0,H):
        for x in (-32.95,-30.4):
            lift_front(m,Axis((x,-98.95),(-1,0)),h)
            grid.box(m,'tile',x-1.17,x+1.17,-99.3,-99,h,h+3.2)


def flight(m,axis,length,top,bottom):
    axis.stairs(m,0,length,1.4,top,bottom,int(np.ceil((top-bottom)/.185)))
    for y in (-1.4,1.4):
        axis.box(m,'tile',0,length,y-.07,y+.07,top-.25,top+3.27,top-bottom)
    axis.box(m,'tile',0,length,-1.4,1.4,top+3.2,top+3.38,top-bottom)
    for x,h in [(0,top),(length,bottom)]:
        axis.box(m,'iron',x-.07,x+.07,-1.4,1.4,h-.24,h)
        axis.box(m,'tile',x-.07,x+.07,-1.4,1.4,h+3.2,h+3.35)
    if m.detail:
        axis.box(m,'lamp',0,length,-.11,.11,top+3.08,top+3.18,top-bottom)


def bridge(m,south):
    y,sign = (-99,1) if south else (8,-1)
    lip = y+sign*1.4
    shape = s.box(-60.4,y-1.4,-34.6,y+1.4)
    holes = []
    if south:
        shape = shape.union(s.box(-34.6,-99.1,-22,-92))
        holes.append([(-28.55,-99.1),(-26.55,-99.1)])
    else:
        holes.append([(-60.4,6.6),(-60.4,9.4)])
    for x in (-59,-36):
        holes.append([(x-1.4,lip),(x+1.4,lip)])
    passage(m,grid,shape,holes,H)
    for i,(x,end) in enumerate([(-59,-56.3),(-36,-38.7)]):
        flight(m,Axis((x,lip),(0,sign)),10,H,levels[i])
        a,b = sorted((x+(-1.4 if i==0 else 1.4),end))
        v = lip+11.4*sign
        passage(m,grid,s.box(a,v-1.4,b,v+1.4),
                [[(x-1.4,lip+10*sign),(x+1.4,lip+10*sign)],[(end,v-1.4),(end,v+1.4)]],levels[i])
    if m.detail:
        grid.box(m,'lamp',-59,-35.5,y-.14,y+.14,H+3.08,H+3.18)


def platform(m,i):
    rail = rails[i]
    openings = []
    for y in (-86.2,-4.8):
        x = (y-rail.o[1])*rail.u[1]
        openings.append((x-1.4,x+1.4))
    openings.sort()
    side_platform(m,rail,levels[i],openings)
    if m.detail:
        for a,b in [(-7,openings[0][0]),(openings[0][1],openings[1][0]),(openings[1][1],134)]:
            for z in (.21,2.67):
                rail.box(m,'blue',a,b,5.21,5.25,levels[i]+z,levels[i]+z+.09)


def frontage(m):
    shell(m,baker,second,doors[2:])
    outline = list(baker.exterior.coords)[:-1]
    m.prism('stone',outline,3.95,16.55,'iron')
    gates(m,Axis((-66.7,44.75),(0,-1)),0,.13)
    if not m.detail:
        return
    for i,(a,b) in enumerate(zip(outline,outline[1:]+outline[:1])):
        edge = Axis(a,np.subtract(b,a))
        size = np.linalg.norm(edge.o-b)
        edge.box(m,'stone',0,size,-.15,-.1,3.94,7.2)
        for z in (7.16,7.48,10.2,13.25,16.42):
            edge.box(m,'tile',-.04,size+.04,-.32,0,z,z+.19)
        if size<2:
            continue
        bays = max(1,round(size/2.6))
        pitch = size/bays
        for j in range(bays):
            x = (j+.5)*pitch
            for z in (7.85,10.86,13.92):
                edge.box(m,'tile',x-.78,x+.78,-.26,-.12,z,z+2.12)
                for k in (-.32,.32):
                    edge.box(m,'blue',x+k-.285,x+k+.285,-.29,-.26,z+.16,z+1.97)
                edge.box(m,'tile',x-.71,x+.71,-.32,-.28,z+1.36,z+1.43)
            for z in np.arange(7.92,16.1,.82):
                edge.box(m,'tile',j*pitch,j*pitch+.29,-.12,0,z,z+.28)
        if i in (0,2,15):
            count = 2 if i==2 else 1
            for j in range(count):
                x = (j+.5)*size/count
                r = min(2.21,size/count*.44)
                for k in range(24):
                    a,b = np.arange(k,k+2)*np.pi/24
                    l,u = x-r*np.cos(a),x-r*np.cos(b)
                    edge.box(m,'blue',l,u,-.22,-.15,3.97,4.04+r*np.sin((a+b)/2))
                    edge.box(m,'stone',l,u,-.34,-.14,4.04+r*np.sin((a+b)/2),4.28+r*np.sin((a+b)/2))
                for d in np.linspace(-.92,.92,9):
                    edge.box(m,'tile',x+r*d-.04,x+r*d+.04,-.25,-.22,3.96,4.04+r*np.sqrt(1-d*d))
                edge.box(m,'tile',x-r,x+r,-.27,-.22,4,4.12)
    # Glazed ground storey, shuttered shop and twin stone pediments.
    face = Axis(baker.exterior.coords[2],np.subtract(baker.exterior.coords[3],baker.exterior.coords[2]))
    face.box(m,'stone',0,8.21,-.18,-.09,0,3.95)
    face.box(m,'stone',11.18,12.09,-.18,-.09,0,3.95)
    face.box(m,'iron',.81,5.35,-.23,-.18,0,3.75)
    face.box(m,'blue',.72,5.44,-.44,-.18,3.11,3.63)
    face.box(m,'iron',5.76,7.36,-.28,-.18,0,3.91)
    for z in np.arange(.1,3.1,.14):
        face.box(m,'steel',.94,5.22,-.25,-.23,z,z+.11)
    for x in (2.9,9.24):
        for j in range(32):
            a,b = np.arange(j,j+2)*np.pi/32
            z = 16.62+1.55*np.sin((a+b)/2)
            l,r = x-2.29*np.cos(a),x-2.29*np.cos(b)
            face.box(m,'tile',l,r,-.32,.27,16.48,z)
            face.box(m,'steel',l,r,-.43,.3,z,z+.13)
        for z in (7.7,10.71,13.77):
            face.box(m,'tile',x-1.73,x+1.73,-.55,-.24,z,z+2.51)
            for d in (-.99,0,.99):
                face.box(m,'blue',x+d-.42,x+d+.42,-.59,-.55,z+.2,z+2.31)
                face.box(m,'tile',x+d-.43,x+d+.43,-.62,-.59,z+1.47,z+1.56)
                face.box(m,'tile',x+d-.03,x+d+.03,-.62,-.59,z+.2,z+2.31)
    for face,w in doors[2:]:
        face.box(m,'blue',-w-.29,w+.29,-1.53,.1,3.14,3.62)
        for x in (-w-.22,w+.22):
            face.box(m,'stone',x-.19,x+.19,-.32,.01,0,3.94)
    for x in (-71,-61,-57):
        grid.box(m,'lamp',x,x+.19,41.2,50.1,3.78,3.94)


def baker_lifts(m):
    spiral_shaft(m,second,H)
    for h in (0,H):
        for y in (46.5,49.1,51.7):
            lift_front(m,Axis((-59,y),(0,-1)),h)
            grid.box(m,'tile',-58.95,-58.6,y-1.18,y+1.18,h,h+3.2)


def transfer(m,street):
    # Two flights descend between the tubes, each to a transverse landing.
    d = -14 if street else -39
    start = bank.at(d,0)
    ends = [bank.at(d,v) for v in (-1.4,1.4)]
    if street:
        # Keep the entrance to the lift hall continuous past the shaft.
        shape = s.union_all([s.box(-78,31,-71,47),s.box(-75,44.1,-58.6,53.6),
                             s.LineString([(-74,32.5),bank.at(d-4,0)]).buffer(1.65,quad_segs=3),
                             s.Polygon([*ends,bank.at(d-5,1.4),bank.at(d-5,-1.4)])])
        holes = [ends,[(-69.65,44.1),(-67.65,44.1)]]
    else:
        shape = s.Polygon([*ends,bank.at(d-4,1.4),(-62,6.6),(-60.4,6.6),(-60.4,9.4),
                           (-62,9.4),bank.at(d-4,-1.4)])
        holes = [ends,[(-60.4,6.6),(-60.4,9.4)]]
    passage(m,grid,shape,holes,H)
    flight(m,Axis(start,bank.u),17.6,H,B)
    x = d+19
    passage(m,bank,s.box(x-1.4,-2.7,x+1.4,2.7),
            [[(x-1.4,-1.4),(x-1.4,1.4)]]+
            [[(x-1.4,y),(x+1.4,y)] for y in (-2.7,2.7)],B)
    if m.detail:
        bank.box(m,'lamp',x-.13,x+.13,-2.55,2.55,B+3.08,B+3.18)


def terminus(m,i):
    rail = rails[i]
    openings = []
    for x in (-20,5):
        d = 89-x if i==2 else x+38
        openings.append((d-1.4,d+1.4))
    side_platform(m,rail,B,openings,posters=False)
    if m.detail:
        rail.box(m,'blue',-7,134,-2,-1.94,B-.18,B+.58)
        rail.box(m,'iron',-7,134,-2,-1.91,B+.58,B+.65)
        for a,b in openings:
            for x in (a-.09,b+.09):
                rail.box(m,'blue',x-.09,x+.09,5.1,5.31,B,B+3.18)


def tracks():
    rows = []
    for i,rail in enumerate(rails):
        def xyz(x):
            return [*np.round(rail.at(x,0)+ORIGIN,3),round(LEVEL+levels[i]-.98,2)]
        points = [xyz(x) for x in (-32,-7,67,134,159)]
        row = dict(station='Elephant & Castle',line='Northern' if i<2 else 'Bakerloo',
                   platform=i+1,direction='southbound' if i==1 else 'northbound',
                   doors='right' if i==2 else 'left',points=points[::-1] if i==2 else points,stop=xyz(67))
        if i<2:
            row['branch'] = 'Bank'
        else:
            row['terminus'] = True
        rows.append(row)
    return rows


if __name__ == '__main__':
    (ROOT/'tracks.json').write_text(json.dumps(tracks(),indent=2)+'\n')
    builders = [northern,lifts,lambda m: bridge(m,True),lambda m: bridge(m,False),
                lambda m: platform(m,0),lambda m: platform(m,1),frontage,baker_lifts,
                lambda m: transfer(m,False),lambda m: transfer(m,True),
                lambda m: terminus(m,2),lambda m: terminus(m,3)]
    for detail in (True,False):
        for i,(name,build) in enumerate(zip(names,builders)):
            colours = paint
            if name in ('northbound','southbound'):
                colours = dict(PLATFORM,blue=0x345D51)
            elif name in ('east','west'):
                colours = dict(PLATFORM,blue=0x913735)
            m = Tube(colours,detail,H)
            build(m)
            m.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
