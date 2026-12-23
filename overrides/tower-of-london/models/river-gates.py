"""Bloody Tower, Wakefield, St Thomas and the high link over Water Lane.
Origin 533560, 180490. Ground set by St Thomas at 3.7 m OD."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front
from masonry import faces, fortress, lancet, loop, parapet, rubble, vault

m = fortress()
deep = -5
bloody = [(9.12, 13.47), (4.71, 2.56), (-3.25, 5.76), (1.16, 16.67)]
stair = [(4.84, 4.72), (4.03, 5.02), (3.68, 5.8), (3.97, 6.61), (4.76, 6.97), (5.57, 6.67),
         (5.93, 5.89), (5.62, 5.08)]
wakefield = [(9.96, 8.51), (11.72, 8.95), (13.54, 8.97), (15.03, 8.62), (16.3, 8.01), (17.46, 7.2),
             (18.27, 6.48), (19.29, 4.96), (19.91, 3.23), (19.97, 2.64), (22.23, 1.91), (21.12, -1.04),
             (19.8, -0.52), (19.07, -2.09), (17.9, -3.6), (16.99, -4.3), (16.38, -4.77), (15.45, -5.15),
             (14.6, -5.49), (12.71, -5.75), (11.74, -5.64), (10.81, -5.51), (9.64, -5.04), (9.03, -4.79),
             (7.5, -3.64), (6.31, -2.14), (5.56, -0.39), (5.28, 1.39), (5.36, 2.29), (5.44, 3.2),
             (6.05, 4.91), (7.04, 6.42), (8.37, 7.64)]
thomas = [(-17.45, -15.78), (-17.81, -16.18), (-18.26, -16.48), (-18.76, -16.66), (-19.29, -16.72), (-19.83, -16.65),
          (-20.32, -16.44), (-20.76, -16.13), (-21.11, -15.71), (-21.34, -15.23), (-21.45, -14.68), (-21.42, -14.11),
          (-21.24, -13.57), (-20.93, -13.09), (-20.51, -12.71), (-20, -12.46), (-19.45, -12.33), (-18.88, -12.36),
          (-18.34, -12.52), (-14.68, -2.74), (-14.49, -2.26), (-12.95, -2.81), (-11.82, -3.22), (-12.99, -6.47),
          (5.56, -13.22), (7.08, -8.97), (8.05, -9.32), (10.18, -10.07), (11.25, -10.47), (10.56, -12.36),
          (10.39, -12.86), (9.71, -14.72), (8.99, -14.46), (6.4, -21.59), (6.83, -21.98), (7.14, -22.46),
          (7.32, -23.01), (7.35, -23.59), (7.24, -24.15), (6.99, -24.67), (6.61, -25.11), (6.14, -25.43),
          (5.61, -25.64), (5.04, -25.7), (4.48, -25.61), (3.95, -25.39), (3.5, -25.05), (3.15, -24.6),
          (2.91, -24.08), (2.82, -23.52), (2.87, -22.96), (-7.17, -19.42)]
hall = [(-14.84, -5.81), (5.56, -13.22), (8.11, -14.14), (5.08, -22.71), (-17.87, -14.38)]
turret = [(11.25, -10.47), (10.56, -12.36), (10.39, -12.86), (9.71, -14.72), (8.99, -14.46), (8.11, -14.14),
          (5.56, -13.22), (7.08, -8.97), (8.05, -9.32), (10.18, -10.07)]
bridge = [(10.18, -10.07), (8.05, -9.32), (8.93, -6.96), (9.64, -5.04), (10.81, -5.51), (11.74, -5.64),
          (11.01, -7.72)]

# The through route climbs under the Bloody Tower. Its north end comes out on high ground.
vault(m,bloody,[(-2.48,5.45),(3.64,2.99)],[(2.02,16.32),(8.14,13.86)],5.77,1.94,12.66,deep)
parapet(m,bloody,13.55,2.74)
for f in faces(m,bloody):
    rubble(f,8.36,12.54,3.15)
    if f.width>10:
        rubble(f,1,8.3,2.12)
        for x in (2.51,7.45):
            loop(f,x,5.6)
            lancet(f,x,9.41,1.69)
    else:
        loop(f,f.width/2,10.52,2.1,False)
        f.box("stone:light",0,f.width,12.39,12.57,-.05,.11)
m.prism("stone",stair,12.56,15.88,"slate")
parapet(m,stair,16.67,1.03,depth=.34)
for f in faces(m,stair):
    if f.width>.81:
        loop(f,f.width/2,14.46,1.1,False)

# The southern lancets on Wakefield share a single moulded surround and transom.
m.prism("stone",wakefield,deep,12.11,"slate")
parapet(m,wakefield,12.95,2.85)
for f in faces(m,wakefield):
    rubble(f,1.98,12.72,3.38)
    f.box("stone:light",0,f.width,deep,1.94,-.07,.048,(0,4))
    f.sweep("stone:dark",[(0,12.76),(.075,12.86),(.075,12.97),(-.14,12.97)],0,f.width)
    if f.width>1.7 and f.a[1]>0:
        loop(f,f.width/2,6.15,2.35,False)
        lancet(f,f.width/2,9.12,1.71)
f = Front(m,wakefield[25],wakefield[23],(12,2))
# Dress the curved face back to the chord with a projecting stone window bay.
f.box("stone:light",.07,f.width-.07,2.25,8.66,-.15,.35)
g = Front(m,f.a+f.out*.35,f.b+f.out*.35,(12,2))
for x in (g.width/2-.92,g.width/2,g.width/2+.92):
    lancet(g,x,2.64,5.35 if x==g.width/2 else 5.02,.77,True,"ashlar")
    for y in (3.23,4.38,5.86,6.98):
        g.box("iron",x-.37,x+.37,y,y+.043,.034,.067)
g.box("ashlar",0,g.width,4.96,5.18,0,.145)
g.box("stone:light",-.12,g.width+.12,2.31,2.64,-.33,.145)
g = Front(m,wakefield[10],wakefield[11],(12,2))
m.prism("stone",wakefield[9:13],11.8,15.13,"slate")
parapet(m,wakefield[9:13],15.94,1.51)
loop(g,g.width/2,14.15,1.7,False)

# The bridge is an elevated building part. Keep Water Lane clear all the way across.
m.prism("stone",bridge,4.95,9.35,"slate")
parapet(m,bridge,10.17,2.14)
for a,b,c in ((bridge[0],bridge[5],bridge[1]),(bridge[1],bridge[3],bridge[0])):
    f = Front(m,a,b,c)
    curve = [(x,3.54+1.37*np.sqrt(1-(2*x/f.width-1)**2)) for x in np.linspace(0,f.width,13)]
    panel = s.Polygon(curve+[(f.width,5.02),(0,5.02)])
    f.relief("stone",panel,-1.32,0)
    f.relief("stone:light",panel.intersection(s.LineString(curve).buffer(.19)),0,.07)
    loop(f,f.width/2,7.36)

# The hall spans the water. Only the thin outer shell and two round ends meet the ground.
front = Front(m,thomas[0],thomas[50],(-4,-8))
rear = Front(m,thomas[23],thomas[24],(-4,-18))
for ring in (thomas[:24]+[hall[0],hall[-1]],thomas[33:51]+[hall[3],hall[2],thomas[32]]):
    m.prism("stone",ring,deep,8.9,"slate")
    parapet(m,ring,9.75,2.1,depth=.45)
    for f in faces(m,ring):
        rubble(f,-1,8.81,2.7)
        if f.width>3:
            for x in np.linspace(1,f.width-1,round(f.width/3.32)):
                lancet(f,x,4.33,1.9,.52)
for centre in ((-19.26,-14.54),(5.09,-23.44)):
    r = s.Point(centre).buffer(2.17,quad_segs=6)
    m.prism("stone",r.exterior.coords,8.85,10.43,"slate")
    parapet(m,r.exterior.coords,11.19,0,depth=.38)
    for i,f in enumerate(faces(m,r.exterior.coords)):
        if i%4==0:
            loop(f,f.width/2,6.16,1.48,False)
m.prism("stone",turret,deep,12.26,"slate")
parapet(m,turret,13.07,1.69)
for f in faces(m,turret):
    rubble(f,0,12.05,3.3)
    if f.width>2:
        for y in (3.4,9.4):
            loop(f,f.width/2,y,1.86,False)

# A low pitched lead roof, raised above the rear timber gallery.
f = Front(m,hall[-1],hall[3],hall[0])
f.box("stone",0,f.width,4.99,8.94,-9.07,0)
f.sweep("slate",[(.06,8.91),(-4.53,10.56),(-9.14,8.91)],0,f.width)
for x in np.arange(.25,f.width,.7):
    for d in (0,-9.08):
        m.beam("slate",f.at(x,8.97,d),f.at(x,10.59,-4.53),.052,.053,[0,1,0])

# Traitors' Gate is closed by grilles towards the river. A broad segmental arch
# on the opposite side faces the basin and the gallery's red infill panels.
for f in (front,rear):
    w = f.width
    r = 3.35 if f is front else w*.48
    rise = 2.5 if f is front else 3.55
    spring = .29 if f is front else .93
    t = np.linspace(0,np.pi,25)
    gate = s.Polygon([(w/2-r,deep),(w/2+r,deep),*zip(w/2+r*np.cos(t),spring+rise*np.sin(t))])
    f.relief("stone",s.box(0,deep,w,5.05)-gate,-.41,0)
    f.surround("stone:light",gate,.37,-.02,.105,False)
    f.surround("ashlar",gate,.16,.105,.14,False)
    if f is front:
        f.relief("iron",gate,-.39,-.39,"none")
        for sign in (-1,1):
            for y in np.arange(-5,6,.48):
                bar = s.LineString([(w/2-r,y-sign*r),(w/2+r,y+sign*r)]).buffer(.055)
                f.relief("oak",gate.intersection(bar),-.365,-.314,"none")
        for y in (-1.62,-.49,.28):
            f.box("iron",w/2-r,w/2+r,y,y+.21,-.38,-.14)
        f.box("oak",w/2-.09,w/2+.09,-2.66,2.71,-.33,-.21)
        f.box("stone",0,w,5,9.2,-1.72,0)
        rubble(f,3.32,9,3.6)
        for c in np.linspace(2,w-2,4):
            for dx in (-.37,.37):
                lancet(f,c+dx,4.85,2.02,.49,True,"ashlar")
        f.box("stone:light",0,w,9,9.27,-.69,.085)
        parapet(m,[f.a,f.b,f.b-f.out*.84,f.a-f.out*.84],10.09,2.49,depth=.35)
    else:
        f.box("brick",0,w,5,9.03,-.43,.025)
        for x in np.linspace(0,w,28):
            f.box("oak",x-.075,x+.075,5,9.06,0,.1)
        for y in (5,6.7,8.88):
            f.box("oak",0,w,y,y+.155,0,.12)
        for c in np.linspace(1.83,w-1.83,4):
            f.box("iron",c-1.06,c+1.06,5.52,8.58,0,.12)
            for x in np.arange(c-.98,c+1,.28):
                f.box("slate",x,x+.045,5.52,8.58,.12,.14)
            for y in np.arange(5.6,8.58,.42):
                f.box("slate",c-1,c+1,y,y+.048,.12,.14)
m.save(Path(__file__).with_suffix(".glb"))
