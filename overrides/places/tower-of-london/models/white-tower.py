"""The White Tower and its timber forebuilding. Origin 533614, 180548.
The LiDAR roof ridges are at 34 m OD, merlons at 35.4, cupolas near 45.
The build sets zero at 10.98 m OD. The west lawn is nearly 4 m lower."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model
from masonry import faces, merlons, rubble

m = Model({"stone": (0xa69e90, 0, .88), "stone:light": (0xcfc4ae, 0, .8), "stone:dark": (0x837a69, 0, .9),
           "caen": (0xe1d9c6, 0, .75), "lead": (0x69727c, .26, .62), "iron": (0x28292c, .18, .6),
           "oak": (0x523928, 0, .8), "gold": (0xe9b44b, .45, .36)})
deep = -5.2
sw = [(-18.1,-16.86),(-17.64,-11.88),(-12.66,-12.33),(-13.11,-17.31)]
nw = [(-15.53,14.92),(-15.11,19.98),(-10.08,19.57),(-10.5,14.51)]
se = [(9.9,-18.39),(10.22,-14.02),(14.7,-14.31),(14.38,-18.66)]
ne = (14.61,16.23)
apse = [(14.45,-17.82),(17.29,-16.46),(19.21,-13.71),(19.49,-12.15),(19.21,-9.71),
        (18,-7.56),(16.07,-6.02),(14.23,-5.48)]
south = [(-17.1,-16.28),(12.59,-18.23)]
east = [apse[-1], (15.75,17.1)]
north = [(15.5,17.06),(-14.5,19.045)]
west = [(-14.85,14.85),(-17.05,-11.92)]


def light(f, c, half, sill, top, holes, door=False, bars=3, arch=True):
    shape = f.opening(c, half, sill, top, arch, 6)
    holes.append(shape)
    f.reveal("stone:dark", shape, -.32)
    f.relief("oak" if door else "iron", shape, -.31, -.31, "none")
    f.surround("caen", shape, .21 if half > .4 else .14, 0, .052, not door)
    if bars:
        for x in np.linspace(c - half, c + half, bars + 1)[1:-1]:
            f.box("lead", x-.021, x+.021, sill, top - half*.55, -.31, -.25, (0, 1, 3, 4, 5))
        for h in np.arange(sill+.58, top-.28, .61):
            f.box("lead", c-half, c+half, h, h+.04, -.31, -.24, (0, 1, 3, 4, 5))
    if half > .5:
        f.box("stone:light", c-half-.34, c+half+.34, sill-.19, sill-.09, -.04, .14)
        for sign in (-1, 1):
            x = c + sign*(half+.11)
            f.box("stone:light", x-.18, x+.18, top-half-.08, top-half+.08, 0, .115)


def pier(f, x, w):
    f.box("stone:light", x-w, x+w, .02, 21.9, -.12, .37)
    f.sweep("caen", [(.35,12.7),(.48,12.78),(.48,13.02),(.36,13.13)], x-w-.06, x+w+.06)
    f.box("caen", x-w-.05, x+w+.05, .05, .4, 0, .46)
    for j in range(34):
        y = .46 + .62*j
        edge = x + (-1)**j * w
        f.relief("caen", s.box(min(edge,x), y, max(edge,x), y+.29), .37, .382, "none")


def facade(edge, start, end, count, side):
    f = Front(m, *edge, (0,0))
    holes = []
    pitch = (end - start) / count
    for j in range(count):
        c = start + (j+.5)*pitch
        r = pitch/2-.38
        band = f.opening(c, r+.24, 12.78, 13.08+r+.24, True)
        f.relief("caen", band.difference(f.opening(c, r, 12.65, 13.08+r, True)), 0, .19)
        f.box("stone:light", c-r, c+r, 9.28, 9.46, -.02, .105)
        if side == "south" and j == 0:
            light(f,c,1.13,3.36,8.12,holes,True,0)
        elif side == "north":
            if j in (1,3):
                light(f,c,.83,1.45,5.02,holes,True,0)
            elif j == 0:
                light(f,c,.39,4.7,6.73,holes)
        elif side != "apse" or j == 0:
            light(f,c,.82 if side in ("west","east") else .6, 3.9 if side in ("south","apse") else 2.68, 8.03, holes)
        if side != "north" or j != 2:
            light(f,c,.68 if side in ("south","apse") else .83,10.05,13.65,holes)
        if side == "south" and j <= 1:
            for offset in (-.48,.48):
                light(f,c+offset,.32,17.25,18.84,holes,bars=1)
        else:
            light(f,c,.58 if side in ("south","apse") else .7,16.84,19.43,holes)
        if side == "west" and j in (1,3):
            light(f,c,.13,.81,2,holes,bars=0,arch=False)
    for x in np.linspace(start,end,count+1)[1:-1]:
        pier(f,x,.53)
    if side == "apse":
        pier(f,0,.39)
    f.relief("stone", s.box(0,deep,f.width,22).difference(s.union_all(holes)), 0, 0, "none")
    rubble(f,.25,21.8,1.15,holes)
    f.sweep("stone:dark", [(-.01,deep),(.12,deep),(.12,-1.2),(0,.12)], 0,f.width)
    f.sweep("caen", [(0,21.4),(.18,21.51),(.18,21.7),(0,21.73)], 0,f.width)
    f.box("stone",0,f.width,21.95,23.28,-.72,.01)
    merlons(f,23.28,2.9,1.12,.72)


facade(south,4.1,27,5,"south")
facade(west,0,26.86,5,"west")
facade(north,4.25,25.6,4,"north")
facade(east,0,17.16,3,"east")
for i,j in ((0,1),(1,3),(3,5),(5,7)):
    facade([apse[i],apse[j]],0,np.linalg.norm(np.subtract(apse[i],apse[j])),1,"apse")

# Close the corners inside the turrets. Two shallow lead roofs run north-south.
deck = [south[0],south[1],apse[0],apse[1],apse[3],apse[5],apse[-1],east[1],*north,*west]
m.prism("stone",deck,21.93,22.02,"lead")
for a,b in ((-14.8,-.8),(-.41,11.95)):
    roof = Front(m,(a,-15.2-.07*a),(a+2.16,15.61-.07*a),(-30,0))
    w = b-a
    roof.sweep("lead",[(0,21.98),(.5*w,23.14),(w,21.98)],0,roof.width)
    roof.box("lead",-.1,roof.width+.1,23.1,23.23,w/2-.11,w/2+.11)
    for i in range(1,31,2):
        for u,v in ((0,w/2),(w,w/2)):
            m.beam("lead",roof.at(i,22,u),roof.at(i,23.15,v),.042,.055,[0,1,0])


def cupola(centre, radius, level):
    x,y = centre
    f = Front(m,(x,y),(x+1,y),(x,y+1))
    profile = [(1.03,0),(1.03,.07),(.94,.08),(.98,.19),(.91,.39),(.78,.56),(.46,.79),
               (.26,.98),(.16,1.16),(.12,1.34),(.2,1.4),(.22,1.53),(.16,1.64),(0,1.69)]
    f.lathe("lead",0,0,[(r*radius,level+h*2.52) for r,h in profile],24)
    for angle in np.arange(8)*np.pi/4:
        rib = [(x+(r*radius+.015)*np.cos(angle),level+h*2.52,-y+(r*radius+.015)*np.sin(angle)) for r,h in profile[2:10]]
        for a,b in zip(rib,rib[1:]):
            m.beam("lead",a,b,.047,.05,[-np.sin(angle),0,np.cos(angle)])
    h = level+4
    f.lathe("iron",0,0,[(.06,h),(.045,h+2.8),(0,h+2.88)],8)
    for z in (h+.39,h+1.88,h+2.52):
        f.lathe("gold",0,0,[(0,z-.14),(.13,z-.07),(.13,z+.07),(0,z+.14)],8)
    for z,w in ((h+.87,.69),(h+1.92,1.13)):
        f.box("gold",-w,w,z-.034,z+.034,-.04,.04)
    vane = s.Polygon([(-1.13,h+1.58),(-.25,h+1.69),(-.25,h+2.26),(-1.13,h+2.35),(-.92,h+1.95)])
    f.relief("gold",vane,-.03,.03)
    back = f.map(list(vane.exterior.coords)[:-1], -.03)
    m.add("gold",back[[[0,1,4],[1,2,4],[2,3,4]]])


for ring in (sw,nw,se):
    for f in faces(m,ring):
        holes = []
        w = f.width
        if np.dot(f.out, f.a) > 0:
            for y in (12.3,18.23,25.14,28.1):
                for x in ([w/2] if y<24 else [w*.31,w*.69]):
                    light(f,x,.21 if y<24 else .3,y,y+1.39,holes,bars=0,arch=y>24)
        f.relief("stone",s.box(0,deep,w,30).difference(s.union_all(holes)),0,0,"none")
        rubble(f,0,29.9,.86,holes)
        for a,b in ((0,.43),(w-.43,w)):
            f.box("caen",a,b,deep,29.97,-.08,.044,(0,1,4))
            for j in range(37):
                x = a+.43 if a==0 else a
                f.relief("stone:light",s.box(x-.23,.8*j,x+.23,.8*j+.39),0,.057,"none")
        f.box("caen",0,w,27.61,27.78,-.1,.13)
        f.box("lead",-.21,w+.21,29.85,30.15,-w/2-.1,.24)
    cupola(np.mean(ring,axis=0),2.44 if ring!=se else 2.17,30.15)

# The projecting round stair turret has staggered lower lights.
ring = s.Point(ne).buffer(3.4,quad_segs=6)
for j,f in enumerate(faces(m,ring.exterior.coords)):
    holes = []
    if j%3==0:
        for h in (24.8,28):
            light(f,f.width/2,.27,h,h+1.45,holes,bars=0)
        if np.dot(f.out,ne)>0:
            for h in (3,8,13,18):
                light(f,f.width/2,.18,h+j*.12,h+j*.12+1.4,holes,bars=0,arch=False)
    f.relief("stone",s.box(0,deep,f.width,30).difference(s.union_all(holes)),0,0,"none")
    rubble(f,0,29.9,.86,holes)
m.prism("caen",ring.buffer(.09, quad_segs=1).exterior.coords,27.56,27.76)
m.prism("lead",ring.exterior.coords,29.94,30.06)
cupola(ne,3.44,30)

# Three flights and three oak landings, following the six mapped parts.
stair = Front(m,(-12.69,-16.64),(3.99,-17.82),(0,0))
for a,b,h,k,d,w in ((0,3,3.4,3.4,0,2.68),(3,6.2,3.4,1.4,.59,2.1),(6.2,8.08,1.4,1.4,0,2.69),
                    (8.08,11.43,1.4,-.6,.54,2.15),(11.43,13.6,-.6,-.6,.54,4.35),(13.6,16.9,-.6,-2.75,2.69,2.2)):
    n = 1 if h==k else 12
    for i in range(n):
        z = h+(k-h)*i/n
        stair.box("oak",a+(b-a)*i/n,a+(b-a)*(i+1)/n,z-.24,z,d,d+w)
    for q in (d+.1,d+w-.1):
        stair.beam("iron",(a,h-.18),(b,k-.18),.35,.19,q)
        for z in (.18,1.04):
            stair.beam("oak",(a,h+z),(b,k+z),.13,.16,q)
        for t in np.linspace(0,1,round((b-a)*4)+1):
            x,z = a+(b-a)*t,h+(k-h)*t
            stair.box("oak",x-.036,x+.036,z,z+1.06,q-.04,q+.04,(0,1,3,5))
        if h==k:
            for x in (a+.1,b-.1):
                stair.box("oak",x-.1,x+.1,deep,h+1.08,q-.1,q+.1)
            for z in np.arange(h,-2.6,-2.6):
                for x,y in ((a,b),(b,a)):
                    stair.beam("oak",(x,z-.23),(y,z-2.85),.18,.16,q)
m.save(Path(__file__).with_suffix(".glb"))
