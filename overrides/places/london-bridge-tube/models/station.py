"""London Bridge Underground. All plan coordinates are east and north in metres."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import (Axis, PLATFORM, Tube, escalator_cut, escalators, gates, lift_front, lining, panel,
                  passage, platform_shell, point, side_platform)

ROOT = Path(__file__).parent
ORIGIN = (532700,180200)
LEVEL = 4.45
K, W, H, N = .85,-5.6,-18.6,-19.6-LEVEL
grid = Axis((0,0),(1,0))
old = Axis((35,71),(.57,.822))
at = old.at
links = [-44,-27,-4,26,46,61]
rails = [Axis(at(-67,-23),old.u),Axis(at(67,23),-old.u)]
J = -24.0-LEVEL  # Allow 4.40 m rail separation west of the station.
M = -14.6
rails.extend([Axis((51,-23.5),(1,0)),Axis((178,-4.5),(-1,0))])
levels = [N,N,J,J]
jubilee_links = (50,81,95,107,131,162)
screen_paint = dict(tile=0x213557,steel=0x969799,iron=0x25272A,black=0x040507,
                    glass=0x75989F,yellow=0xEACA33,lamp=0xFBFEFF,stone=0xBFBBAD)
names = ['ticket','borough','west','inbound','outbound','concourse','northbound','southbound']
paint = dict(tile=0xEEE8DB,steel=0x93999C,blue=0x1C2F55,iron=0x27252B,green=0x408D92,
             wood=0x604733,stone=0xA8957F,lamp=0xFFFFF7)


names.extend(['jubilee-hall','interchange','westbound','eastbound'])
jubilee_top = Axis((168.62,26.98),(0,-1))
jubilee_lower = Axis((148,-14),(-1,0))
direct = Axis((-9,-14),(1,0))
transfer = Axis((60,-14),(1,0))


def span(frame,x,w):
    return [frame.at(x,y) for y in (-w,w)]


def strip(points,w):
    return s.LineString(points).buffer(w,cap_style='flat',join_style='mitre')


def stair(m,frame,length,top,bottom,w=2.55,triple=False):
    drop = top-bottom
    steps = int(np.ceil(drop/.179))
    if triple:
        frame.stairs(m,0,length,2.38,top,bottom,steps)
        for y in (-2.34,-.78,.78,2.34):
            frame.box(m,'steel',0,length,y-.12,y+.12,top-.26,top+.91,drop)
            frame.box(m,'iron',0,length,y-.09,y+.09,top+.91,top+.98,drop)
        for y in (-w,w):
            frame.box(m,'iron',0,length,y-.07,y+.07,top-.27,top+3.2,drop)
            frame.box(m,'steel',0,length,y-.18,y+.18,top-.3,top+.82,drop)
        frame.box(m,'iron',0,length,-w,w,top+3.2,top+3.36,drop)
    elif w==2.55:
        escalators(m,frame,length,top,bottom,steps)
    else:
        frame.stairs(m,0,length,w,top,bottom,steps)
        for y in (-w,w):
            frame.box(m,'tile',0,length,y-.075,y+.075,top-.3,top+3.26,drop)
        frame.box(m,'tile',0,length,-w,w,top+3.2,top+3.36,drop)
        if m.detail:
            frame.box(m,'lamp',0,length,-.125,.125,top+3.07,top+3.18,drop)
    for x,h in [(0,top),(length,bottom)]:
        frame.box(m,'iron',x-.085,x+.085,-w,w,h-.27,h)
        frame.box(m,'tile',x-.09,x+.09,-w,w,h+3.2,h+3.36)
    if m.detail and w==2.55:
        # Dark ribbed vault and two rows of recessed strip lights.
        arc = [(-2.45*np.cos(t),1.85+1.3*np.sin(t)) for t in np.linspace(0,np.pi,21)]
        for i,((y,h),(v,k)) in enumerate(zip(arc,arc[1:])):
            a,b,c,d = [point(frame.at(x,q),top+z-drop*x/length) for x,q,z in
                       [(0,y,h),(0,v,k),(length,v,k),(length,y,h)]]
            m.add('iron' if i%4 else 'steel',[[a,b,c],[a,c,d]])
        for y in (-1.28,1.28):
            for x in np.arange(.15,length-1.45,1.6):
                z = top+2.77-drop*x/length
                frame.box(m,'lamp',x,x+1.42,y-.1,y+.1,z,z+.09,1.42*drop/length)
        for x in np.arange(.1,length-.1,1.55):
            z = top-drop*x/length
            for y in (-2.45,2.45):
                frame.box(m,'blue',x,x+.055,y-.02,y+.02,z+.44,z+2.6)
                frame.box(m,'steel',x,min(length,x+1.35),y-.02,y+.02,z+1.07,z+1.88,drop*1.35/length)


def light(m,frame,a,b,y,h):
    if m.detail:
        frame.box(m,'lamp',a,b,y-.13,y+.13,h+3.07,h+3.18)


def trim(m,frame,w,h):
    frame.box(m,'steel',-.18,.18,-w,w,h-.2,h)
    for y in (-w,w):
        frame.box(m,'steel',-.15,.15,y-.08,y+.08,h,h+3.2)
    frame.box(m,'blue',-.18,.18,-w,w,h+2.87,h+3.2)
    light(m,frame,-.13,.14,0,h-.33)


# Entries face inwards. The last point is a closed handoff to the railway.
entries = [(Axis((163.14,80.82),(0,-1)),2,1.48),
           (Axis((188.84,49.73),(-1,0)),2.15,0),
           (Axis((188.73,37.38),(-1,0)),2,0),
           (Axis((185.46,30.08),(0,1)),1.8,0),
           (Axis((159.81,35.83),(0,1)),2,0),
           (Axis((-10.64,-19.36),(6.71,-5.84)),1.94,K)]
gate = Axis((173.56,3.54),(0,1))
base = s.union_all([s.box(143,35.83,186,54),s.box(181,40,188.84,53),
                    s.box(176,30.08,188.73,41),s.box(155,50,168,69),
                    s.box(161.14,68,165.14,80.82)])
# The Tooley Street stair occupies the last 11.82 m of the arm.
base = base.difference(s.box(150,69,170,82))
main_runs = [Axis((143,y),(-1,0)) for y in (40,48)]
joiner = [(180,30.08),(180,20),(173.56,8),(173.56,3.54)]


def entrance_front(m,face,h,arch):
    # A thin reveal against the existing host. No roof or shop interior.
    def box(mat,a,b,lo,hi,depth=.18):
        face.box(m,mat,-depth,.015,a,b,h+lo,h+hi)
    if arch:
        for sign in (-1,1):
            box('wood',sign*2.05,sign*3.36,0,5.95)
            box('stone',sign*2,sign*2.23,0,3.26,.25)
        if not m.detail:
            box('glass',-2.05,2.05,3.2,5.4)
            return
        for j in range(44):
            a,b = np.pi*np.arange(j,j+2)/44
            l,r = -2.16*np.cos(a),-2.16*np.cos(b)
            z = 3.25+2.18*np.sin((a+b)/2)
            box('glass',l,r,3.2,z,.14)
            box('wood',l,r,z,5.95,.19)
            box('iron',l,r,z,z+.08,.22)
            box('wood',l,r,z+.085,z+.32,.245)
        for y in (-1.5,-.75,0,.75,1.5):
            box('iron',y-.024,y+.024,3.22,3.24+np.sqrt(2.16**2-y*y),.235)
        box('steel',-2.1,2.1,3.76,3.81,.24)
        for side in (-1,1):
            for j in range(46):
                z = j*.13
                box('iron',side*2.24,side*3.36,z,z+.008,.193)
                for y in np.arange(2.28+(j%2)*.17,3.34,.34):
                    box('iron',side*y,side*(y+.009),z,z+.13,.194)
    else:
        box('tile',-6.45,6.45,3.2,4.29)
        box('iron',-6.45,6.45,4.29,4.81)
        box('steel',-6.49,6.49,4.81,4.92,.21)
        for side in (-1,1):
            box('tile',side*1.95,side*2.82,0,3.2,.23)
            box('tile',side*5.9,side*6.45,0,3.2,.23)
            box('glass',side*2.82,side*5.9,.16,3.2,.14)
            box('iron',side*2.82,side*5.9,0,.19,.22)
            if m.detail:
                for y in (2.84,4.35,5.87):
                    box('iron',side*y,side*(y+.057),.16,3.2,.205)
                box('iron',side*2.82,side*5.9,2.16,2.23,.22)
                for z in np.arange(.55,3.2,.55):
                    box('steel',side*1.96,side*2.82,z,z+.014,.239)
                    box('steel',side*5.9,side*6.45,z,z+.014,.239)


def bright_hall(m,shape,holes,h):
    passage(m,grid,shape,holes,h,height=4.15)
    if not m.detail:
        return
    for a,b in zip(shape.exterior.coords,list(shape.exterior.coords)[1:]):
        edge = Axis(a,np.subtract(b,a))
        size = np.linalg.norm(edge.o-b)
        for side in (-1,1):
            panel(m,edge,'stone',0,size,side*.105,h+3.22,h+3.86)
    for x in np.arange(shape.bounds[0]+1,shape.bounds[2],2.35):
        for y in np.arange(shape.bounds[1]+1,shape.bounds[3],2.35):
            if shape.contains(s.box(x-.44,y-.44,x+.44,y+.44)):
                grid.box(m,'steel',x-.4,x+.4,y-.4,y+.4,h+3.98,h+4.14)
                grid.box(m,'lamp',x-.31,x+.31,y-.31,y+.31,h+3.95,h+3.99)


def ticket(m):
    route = strip(joiner,2)
    shape = base.union(route).union(s.box(164,26.98,173.2,37))
    holes = [span(f,0,w) for f,w,h in entries[1:5]]+[span(f,0,2.55) for f in main_runs]
    holes.append(span(entries[0][0],11.82,2))
    holes.append(span(jubilee_top,0,2.55))
    bright_hall(m,shape,holes,0)
    entrance_front(m,entries[0][0],1.48,True)
    gates(m,Axis((168.62,27),(0,-1)),0,.13)
    stair(m,entries[0][0],11.82,1.48,0,2)
    for face,w,h in entries[:5]:
        trim(m,face,w,h)
    gates(m,Axis((149,44),(-1,0)),0,.13)
    if m.detail:
        for x in np.arange(145,153,2.15):
            grid.box(m,'glass',x,x+2.04,53.68,53.78,.32,2.89)
            grid.box(m,'stone',x,x+.105,53.58,53.79,0,3.83)
    for y in (39,49,52):
        light(m,grid,145,185,y,.65)
    for x in (157,163):
        light(m,Axis((x,53),(0,1)),0,15,0,.65)
    if m.detail:
        grid.box(m,'stone',143.1,185,35.9,53.9,.001,.004)
        for x in np.arange(143.3,185,.84):
            grid.box(m,'iron',x,x+.012,35.84,53.91,0,.006)
        for y in np.arange(36,54,.84):
            grid.box(m,'iron',143.1,185,y,y+.012,0,.006)
        for x in np.arange(146,185,3.25):
            grid.box(m,'steel',x,x+.18,35.85,53.9,3.81,4.14)
    for x in (156,166,176):
        for y in (40,48):
            grid.box(m,'steel',x-.36,x+.36,y-.36,y+.36,0,4.15)
            if m.detail:
                grid.box(m,'blue',x-.4,x+.4,y-.4,y+.4,2.41,2.75)
    if m.detail:
        for x in (156,166,176):
            for y in (40,48):
                for z in np.arange(.1,3,.38):
                    grid.box(m,'iron',x-.37,x+.37,y-.37,y+.37,z,z+.019)
    for y in (-1.65,-.55,.55,1.65):
        gate.box(m,'steel',0,.22,y-.28,y+.28,0,2.4)
    gate.box(m,'blue',0,.2,-2,2,2.4,2.74)


lower = Axis((-4.92,-32.96),(-13.14,9.45))
west = Axis((-50.24,-25.91),(10.03,5.52))
length = np.hypot(13.14,9.45)
west_rise = 5.25-LEVEL
run = np.hypot(10.03,5.52)+west_rise
entry = entries[5][0]
high = s.Polygon([*span(entry,0,1.94),entry.at(11,1.94),(1.1,-30.5),
                  lower.at(-3.6,-2.55),lower.at(-3.6,2.55),lower.at(0,2.55),
                  lower.at(0,-2.55),entry.at(6,-1.94)])
west_path = [west.at(run,0),west.at(run+4-west_rise,0),(-23,-18),(-15,-11),at(-94,0),at(-90,0)]
bottom = s.union_all([strip(west_path[:-1],1.8),strip([lower.at(length,0),lower.at(length+4,0)],2.55),
                      s.box(-25,-21,-9,-9),strip([at(-99,0),at(-90,0)],2.55)])


def borough(m):
    # The street is higher than the landing. Keep the soffit level.
    inner = s.Polygon([*span(entry,5.1,1.94),*list(high.exterior.coords)[2:-1]])
    passage(m,grid,inner,[span(entry,5.1,1.94),span(lower,0,2.55)],0,4.05)
    entry.box(m,'steel',0,5.1,-1.94,1.94,K-.24,K,K)
    entry.box(m,'tile',0,5.1,-1.94,1.94,4.05,4.18)
    for y in (-1.94,1.94):
        entry.box(m,'tile',0,5.1,y-.09,y+.09,-.24,4.06)
        entry.box(m,'blue',0,5.1,y-.1,y+.1,K+.82,K+.96,K)
    trim(m,entry,1.94,K)
    entrance_front(m,entry,K,False)
    stair(m,lower,length,0,W)
    light(m,entry,1,8,0,K)
    passage(m,grid,bottom,[span(west,run,1.8),span(lower,length,2.55),span(old,-90,2.55),span(direct,0,2.55)],W)
    gates(m,Axis(at(-91,0),old.u),W,.13)
    light(m,grid,-23,-11,-16,W)


def cut(f,d,w):
    return [*span(f,0,w),*span(f,d,w)[::-1]]


# The undercroft remains part of the railway. Cut only inside the walkable floor.
apron = s.union_all([base,strip(joiner,2),s.box(164,26.98,173.2,37)])
cuts = {'ticket':[list(apron.buffer(-.14,join_style='mitre').exterior.coords)[:-1]]+
                 [escalator_cut(main_runs[0],8,2.3,half=2.35),escalator_cut(main_runs[1],8,2.3)],
        'jubilee-hall':[escalator_cut(jubilee_top,8,2.3,half=2.35)],
        'west':[cut(west,6.9,1.76)],'borough':[list(high.union(s.Polygon(escalator_cut(lower,10,4.3,start=-.1)))
                        .buffer(-.035,join_style='mitre').exterior.coords)[:-1]]}


def open_steps(m):
    # Open pavement stair. The soffit starts only below the ground cut.
    top = west_rise
    drop = top-W
    west.stairs(m,0,run,1.8,top,W,38)
    for y in (-1.8,1.8):
        west.box(m,'tile',0,run,y-.09,y+.09,W-.3,top)
        west.box(m,'steel',0,6.9,y-.06,y+.06,top,top+.97)
    west.box(m,'tile',6.89,6.99,-1.8,1.8,top+3.2-drop*6.9/run,top+.01)
    west.box(m,'tile',6.9,run,-1.8,1.8,top+3.2-drop*6.9/run,
             top+3.38-drop*6.9/run,drop*(run-6.9)/run)
    west.box(m,'iron',-.2,.02,-1.8,1.8,top-.2,top)
    west.box(m,'iron',run-.1,run+.1,-1.8,1.8,W-.18,W)
    light(m,west,run-.91,run-.12,0,W)
    stair(m,Axis(at(-90,0),old.u),24,W,H)
    passage(m,old,s.box(-66,-2.55,-63,2.55),[[(-66,-2.55),(-66,2.55)],[(-63,-1.6),(-63,1.6)]],H)
    stair(m,Axis(at(-63,0),old.u),10,H,N,1.6)


def approach(m,i):
    f = main_runs[i]
    stair(m,f,37,0,H,triple=i==0)
    x = (-15,14)[i]
    g = Axis(at(x,-14),old.v)
    path = [f.at(37,0),f.at(47,0),g.at(-6,0),g.o]
    shape = strip(path,2.55)
    doors = [span(f,37,2.55),span(g,0,1.6)]
    if i==0:
        shape = shape.union(strip([(59,45),(59,23),(55,-14),(60,-14)],1.8))
        doors.append(span(transfer,0,1.6))
        light(m,grid,55.2,59.6,-14,H)
        light(m,Axis((59,43),(0,-1)),0,19,0,H)
    passage(m,grid,shape,doors,H)
    stair(m,g,10.3,H,N,1.6)
    for a,b in zip(path,path[1:]):
        light(m,Axis(a,b-a),0,np.linalg.norm(b-a),0,H)


def concourse(m):
    shape = s.union_all([s.box(-53,-3.7,68,3.7)]+[s.box(x-1.4,-17.7,x+1.4,17.7) for x in links])
    holes = [[(-53,-1.6),(-53,1.6)]]+[[(x-1.6,-3.7),(x+1.6,-3.7)] for x in (-15,14)]
    for x in links:
        holes.extend([[(x-1.4,y),(x+1.4,y)] for y in (-17.7,17.7)])
    passage(m,old,shape,holes,N)
    if m.detail:
        for y in (-2.1,2.1):
            light(m,old,-52,67,y,N)
        for x in links:
            for y in (-17.55,3.78):
                light(m,Axis(at(x,y),old.v),0,13.73,0,N)
        arch = [(-3.65*np.cos(t),2.59+.59*np.sin(t)) for t in np.linspace(0,np.pi,21)]
        lining(m,old,N,-53,68,arch,'tile')
        for x in np.arange(-52,67,2.5):
            lining(m,old,N,x,x+.048,[(y,h-.018) for y,h in arch],'steel')


def platform(m,i):
    xs = sorted(67+x*(1 if i==0 else -1) for x in links)
    side_platform(m,rails[i],N,[(x-1.4,x+1.4) for x in xs])


def jubilee_hall(m):
    stair(m,jubilee_top,31.42,0,M,triple=True)
    landing = s.Polygon([(148,-18),(171.65,-18),(171.65,-4.44),(164,-4.44),
                         (155,-9),(148,-9)])
    bright_hall(m,landing,[span(jubilee_top,31.42,2.55),span(jubilee_lower,0,2.55)],M)
    lift_front(m,Axis((167.41,-17.8),(-1,0)),M)
    light(m,grid,149,170,-13,M+.56)
    if m.detail:
        # Cream segmented lining at the turn between the two escalator banks.
        arc = [(-4.34*np.cos(t),2.16+1.89*np.sin(t)) for t in np.linspace(0,np.pi,25)]
        local = Axis((148,-13.5),(1,0))
        lining(m,local,M,0,7,arc,'tile')
        for x in np.arange(.1,6.98,.81):
            lining(m,local,M,x,x+.024,[(y,h-.01) for y,h in arc],'steel')
        for y in (-1.56,1.56):
            local.box(m,'steel',0,7,y-.24,y+.24,M+3.57,M+3.93)
            light(m,local,0,7,y,M+.37)
        for x in np.arange(155.2,166,1.6):
            grid.box(m,'glass',x,x+1.5,-17.87,-17.81,M+.2,M+3.11)
            grid.box(m,'stone',x,x+.085,-17.78,-17.7,M,M+3.79)
        for x in (156,159,162):
            grid.box(m,'iron',x,x+1.75,-17.92,-17.84,M+.54,M+2.59)
            grid.box(m,'stone',x+.07,x+1.68,-17.84,-17.8,M+.61,M+2.52)
        for x in np.arange(157,171,2.4):
            grid.box(m,'steel',x,x+.16,-17.9,-8.9,M+3.66,M+4.12)
            grid.box(m,'lamp',x,x+.16,-16,-10,M+3.6,M+3.66)
    stair(m,jubilee_lower,36,M,J)


def interchange(m):
    # Keep sign faces black without a ninth material on the screened platforms.
    if m.detail:
        for rail in rails[2:]:
            for x in range(3,134,22):
                rail.box(m,'black',x-.01,x+.14,2.16,4.64,J+2.6,J+3.13)
    stair(m,direct,42,W,J)
    stair(m,transfer,17.6,H,J,1.6)
    for left,right,holes in [(33,53,[span(direct,42,2.55)]),
                             (77.6,112,[span(transfer,17.6,1.6),span(jubilee_lower,36,2.55)]),
                             (129.6,132.4,[]),(160.6,163.4,[])]:
        shape = s.box(left,-18.2,right,-9.8)
        for x in jubilee_links:
            if left<x<right:
                holes.extend([[(x-1.4,y),(x+1.4,y)] for y in (-18.2,-9.8)])
        passage(m,grid,shape,holes,J)
        for y in (-15.7,-12.3):
            light(m,grid,left+.12,right-.12,y,J)
    lift_front(m,Axis((160.83,-14),(0,-1)),J)


def screens(m,i):
    """Waterloo door bays with the blue wall panels and curved metal soffit here."""
    rail = rails[i]
    platform_shell(m,rail,J)
    def box(mat,a,b,c,d,lo,hi):
        rail.box(m,mat,a,b,c,d,J+lo,J+hi)
    xs = sorted((x-rail.o[0])*rail.u[0] for x in jubilee_links)
    for a,b in zip([-7]+[x+1.4 for x in xs],[x-1.4 for x in xs]+[134]):
        box('tile',a,b,5.3,5.42,0,3.2)
        if m.detail:
            box('steel',a,b,5.19,5.31,2.14,3.2)
            box('lamp',a,b,5.16,5.2,2.18,2.4)
            for z in (.12,1.04,2.08):
                box('steel',a,b,5.19,5.31,z,z+.05)
            for x in np.arange(a+.12,b-.08,1.11):
                box('steel',x,x+.024,5.18,5.31,.12,2.17)
                for z in (.58,1.57):
                    box('steel',x+.045,x+.077,5.17,5.3,z,z+.032)
            for x in np.arange(a+1,b-4,12):
                box('iron',x,x+3,4.72,5.21,.38,.48)
                for k in range(5):
                    u = x+.72*k
                    box('yellow',u,u+.028,4.75,5.18,.64,.68)
                    box('yellow',u,u+.028,4.75,4.79,.47,.65)
    # The solid includes the closed screen. The two leaves are visual only.
    box('glass',-7,134,1.64,1.69,.13,2.32)
    box('iron',-7,134,1.57,1.75,0,.16)
    box('steel',-7,134,1.56,1.79,2.3,4.58)
    if not m.detail:
        return
    box('stone',-7,134,1.77,5.29,0,.012)
    box('yellow',-7,134,1.69,1.71,.94,1.005)
    box('iron',-7,134,1.77,1.84,2.31,2.43)
    vault = [(1.78,3.08),(2.2,3.38),(2.7,3.53),(3.3,3.6),
             (3.9,3.53),(4.45,3.32),(4.92,2.94),(5.2,2.44)]
    lining(m,rail,J,-7,134,vault,'steel')
    box('iron',-7,134,3.03,3.56,3.12,3.63)
    # Linear slots continue round the soffit above the blue wall panels.
    for (y,z),(v,h) in zip(vault[4:],vault[5:]):
        for f in np.arange(.08,.98,.15):
            l = y+(v-y)*f-.012
            k = z+(h-z)*f-.012
            box('iron',-7,134,l,l+.014,k,k+.014)
    for x in range(-7,133,2):
        box('lamp',x+.09,x+1.91,3.16,3.43,3.08,3.13)
        box('steel',x,x+.015,1.8,5.28,.012,.016)
        lining(m,rail,J,x,x+.035,[(y,h-.012) for y,h in vault],'iron')
    for x in np.linspace(-7,134,36)[:-1]:
        for v,w,mat in [(0,.16,'steel'),(.95,.06,'iron'),(1.95,.035,'iron'),(2.95,.06,'iron')]:
            box(mat,x+v,x+v+w,1.6,1.82 if v else 1.94,.03,2.33)
        box('steel',x+.95,x+3.01,1.65,1.83,2.16,2.3)
        box('lamp',x+.98,x+2.98,1.8,1.84,2.34,2.38)
    for x in range(3,134,22):
        box('iron',x,x+.13,2.1,4.7,2.55,3.18)
    for y in (0,1.18):
        box('iron',-32,159,y-.06,y+.06,-1.04,-.91)
        box('steel',-32,159,y-.05,y+.05,-.91,-.9)
        for x in np.arange(-31,159,3.04):
            box('stone',x,x+.14,y-.075,y+.075,-1.18,-1.04)
    for x in np.arange(-32,159,.76):
        box('iron',x,x+.18,-1.32,1.32,-1.35,-1.17)


def tracks():
    rows = []
    for i,rail in enumerate(rails):
        def xyz(x):
            return [*np.round(rail.at(x,0)+ORIGIN,3),round(LEVEL+levels[i]-.98,2)]
        if i>=2:
            rows.append(dict(station='London Bridge',line='Jubilee',platform=i+1,
                             direction='westbound' if i==2 else 'eastbound',doors='right',
                             points=[xyz(x) for x in (159,134,67,-7,-32)],stop=xyz(67)))
            continue
        rows.append(dict(station='London Bridge',line='Northern',branch='Bank',platform=i+1,
                         direction='southbound' if i else 'northbound',doors='left',
                         points=[xyz(x) for x in (-32,-7,67,134,159)],stop=xyz(67)))
    return rows


if __name__ == '__main__':
    (ROOT/'tracks.json').write_text(json.dumps(tracks(),indent=2)+'\n')
    builders = [ticket,borough,open_steps,lambda m: approach(m,0),lambda m: approach(m,1),
                concourse,lambda m: platform(m,0),lambda m: platform(m,1),
                jubilee_hall,interchange,lambda m: screens(m,2),lambda m: screens(m,3)]
    for detail in (True,False):
        for name,build in zip(names,builders):
            colours = dict(paint,black=screen_paint['black']) if name=='interchange' else paint
            if name in ('ticket','borough','jubilee-hall'):
                colours = dict(paint,glass=0x86AFBB,wood=0x82503C,stone=0xEBC462,tile=0xFFF7DD)
                if name=='jubilee-hall':
                    colours.update(steel=0xD4C5A5,blue=0xE7AD28)
            if name in ('northbound','southbound'):
                colours = PLATFORM
            if name in ('westbound','eastbound'):
                colours = screen_paint
            m = Tube(colours,detail,N)
            build(m)
            if name=='west':
                # The western cut uses its own pavement datum.
                for pieces in m.tris.values():
                    for tri in pieces:
                        tri[:,:,1] -= west_rise
            if name=='jubilee-hall':
                m.tris['iron'].extend(m.tris.pop('wood'))
                del m.materials['wood']
            m.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
