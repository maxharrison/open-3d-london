"""Middle and Byward gatehouses and the Bell Tower. Origin 533490, 180515.
Gate jambs taken from the clipped building rows. Levels in the script are relative to 3.68 m OD.
The file is relative to the Bell Tower (4.55 m OD), because the ground round the other two is a moat."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front
from masonry import faces, fortress, lancet, loop, parapet, rubble, vault

m = fortress()
deep = -5
middle = [(-38.97, 10.64), (-42.18, 11.86), (-43.23, 10.32), (-44.87, 9.55), (-46.67, 9.68), (-48.16, 10.7),
          (-48.95, 12.32), (-48.81, 14.12), (-47.8, 15.61), (-46.16, 16.39), (-44.36, 16.26), (-43.42, 18.61),
          (-42.62, 20.74), (-44.11, 21.76), (-44.9, 23.39), (-44.76, 25.18), (-43.74, 26.68), (-42.11, 27.46),
          (-40.31, 27.33), (-38.81, 26.31), (-38.03, 24.68), (-38.16, 22.88), (-35.77, 21.97), (-34.74, 21.59),
          (-36.16, 17.91), (-36.91, 16), (-37.73, 13.85)]
south = [(-41.84, 15.43), (-37.73, 13.85), (-38.97, 10.64), (-42.18, 11.86), (-43.08, 12.22)]
north = [(-38.24, 22.91), (-38.16, 22.88), (-35.77, 21.97), (-34.74, 21.59), (-36.16, 17.91), (-39.63, 19.18)]
byward = [(-2.17, 10), (-0.99, 9.02), (0.03, 8.16), (4.4, 6.6), (3.13, 3.1), (1.64, -1.02),
          (1.15, -2.32), (2.69, -2.87), (5.26, -3.76), (4.58, -5.68), (3.46, -8.85), (4.25, -9.14),
          (3.16, -12.44), (-0.95, -14.6), (-2.56, -10.38), (-1.44, -7.14), (-4.7, -5.98), (-5.9, -7.46),
          (-7.7, -8.16), (-9.63, -7.88), (-11.15, -6.67), (-11.86, -4.88), (-11.58, -2.95), (-10.37, -1.44),
          (-8.56, -0.73), (-6.65, -1.01), (-5.78, 1.34), (-5.15, 3.13), (-6.68, 4.33), (-7.39, 6.14),
          (-7.11, 8.06), (-5.9, 9.57), (-4.09, 10.28)]
postern = [(0.34, -2.04), (1.15, -2.32), (2.69, -2.87), (5.26, -3.76), (4.58, -5.68), (3.46, -8.85),
           (4.25, -9.14), (3.16, -12.44), (-0.95, -14.6), (-2.56, -10.38), (-1.44, -7.14), (-0.05, -3.15)]
bell = [(18.98, -4.73), (15.26, -2.74), (14.05, 1.3), (16.06, 5.02), (20.11, 6.22), (21.2, 5.91),
        (24.1, 5.08), (27.14, 4.22), (24.68, -2.25), (23.88, -1.97), (23.25, -3.13), (23.03, -3.52)]
belfry = [(18.98, -4.73), (15.26, -2.74), (14.05, 1.3), (16.06, 5.02), (20.11, 6.22), (23.83, 4.22),
          (25.04, 0.18), (23.25, -3.13), (23.03, -3.52)]

# Paired drums. The pale casing at the Byward stops below a high brick parapet.
def drum(ring, level, pale):
    for i,(a,b) in enumerate(zip(ring,ring[1:])):
        f = Front(m,a,b,np.mean(ring,axis=0))
        w = f.width
        for y in np.arange(-1,level-.9,.48):
            x = (.25 if round(2*y)%2 else .74)*w
            f.box("stone:light",x,x+.018,y,y+.48,0,.012,(0,1,3,4,5))
            f.box("stone:light",0,w,y,y+.016,0,.013,(0,1,3,4,5))
        if pale:
            if i in (1,4,7):
                lancet(f,w/2,level-3.55,1.72,.72,False,"ashlar")
                lancet(f,w/2,.85,1.43,.56,False,"ashlar")
        else:
            f.box("ashlar",0,w,level-4.34,level-1.55,0,.025,(0,1,4))
            rubble(f,-1,level-4.38,2.2,shades=("stone:dark","stone:light"))
            f.box("brick",0,w,level-1.55,level,-.35,.03,(0,4))
            if i in (1,4,7):
                for y in (4.24,level-3.95):
                    f.box("iron",w/2-.51,w/2+.51,y,y+1.39,0,.06)
                    for u in np.linspace(-.44,.44,5):
                        f.box("slate",w/2+u-.02,w/2+u+.02,y,y+1.39,.06,.09)
                    for h in np.arange(y+.2,y+1.36,.25):
                        f.box("slate",w/2-.5,w/2+.5,h,h+.035,.06,.09)
                loop(f,w/2,1.78)
        f.sweep("stone:dark",[(0,level-1.64),(.12,level-1.6),(.12,level-1.48),(0,level-1.43)],0,w)
        f.box("slate",0,w,level-.12,level+.04,-.49,.075)


west = [(-44.42,16.26),(-43.65,21.45)]
east = [(-37.82,13.62),(-35.98,18.37)]
middle = middle[:10]+west+middle[13:24]+east[::-1]
vault(m,middle,west,east,3,1.68,9.12,deep,"ashlar")
parapet(m,middle,9.94,0,"ashlar")
for arc in (middle[1:11],middle[11:21]):
    drum(arc,9.94,True)
for ring in (north,south):
    m.prism("ashlar",ring,9,11.84,"slate")
    parapet(m,ring,12.6,1.42,"ashlar")
    for f in faces(m,ring):
        if f.width>2.5:
            lancet(f,f.width/2,10.02,1.53,.57,False,"ashlar")
            f.box("stone:dark",0,f.width,11.97,12.1,-.03,.095)
f = Front(m,middle[22],middle[0],(-42,17))
for x in (1.8,f.width-1.8):
    f.box("stone",x-1.63,x+1.63,.45,8.88,-.15,.023)
    patch = Front(m,f.a + (x-1.63)*f.along + .024*f.out, f.a + (x+1.63)*f.along + .024*f.out, f.a-f.out)
    rubble(patch,.45,8.86,5.4,[s.box(.9,1.3,2.37,3.5),s.box(.9,5.9,2.37,8.06)])
    lancet(f,x,1.6,1.6,.72,False,"ashlar")
    lancet(f,x,6.1,1.8,.8,False,"ashlar")
for u in (-1.05,1.05):
    lancet(f,f.width/2+u,6.14,1.87,1.02,False,"ashlar")
f.box("ashlar",f.width/2-2.45,f.width/2+2.45,5.1,5.86,-.15,.115)
for h in (8.78,9.81):
    f.box("stone:light",0,f.width,h,h+.11,-.12,.118)
f = Front(m,*west,east[0])
for x in (1.5,3.55):
    lancet(f,x,6.13,1.72,.75,False,"ashlar")
f.box("stone:light",1.9,3.26,4.97,5.92,-.05,.13)

# Byward has a lower polygonal postern at the south and a projecting timber gallery to the east.
west = [(-6.95,-.97),(-6.57,4.27)]
east = [(.75,-3.41),(2.51,1.38)]
body = byward[:4]+east[::-1]+byward[7:11]+byward[15:25]+west+byward[29:]
vault(m,body,west,east,2.57,1.77,12.78,deep)
parapet(m,body,13.54,0)
for arc in (byward[16:25]+[west[0]],[west[1]]+byward[29:]+byward[:3]):
    drum(arc,13.54,False)
for f in faces(m,body):
    if f.width>3:
        rubble(f,5.1,12.54,2.6)
m.prism("stone",postern[5:11],deep,6.45,"slate")
parapet(m,postern[5:11],7.25,0)
for f in faces(m,postern[5:11]):
    if f.width>2.4:
        rubble(f,0,6.4,2)
        loop(f,f.width/2,4.7)
f = Front(m,postern[8],postern[9],(0,-10))
door = f.opening(f.width/2,.85,-1.6,3.45,True)
f.surround("ashlar",door,.28,0,.12,False)
f.relief("oak",door,0,.035,"none")
f = Front(m,*east,west[0])
for i,(a,b) in enumerate(((-2.8,.2),(.2,5.65),(5.65,8.03))):
    d = 1.1 if i!=1 else .54
    f.box("ashlar",a,b,4.9,12.69,-.55,d)
    if i != 1:
        for start in np.arange(a+.18,b-.6,.84):
            f.beam("oak",(start,8.92),(start+.69,12.54),.093,.08,d+.064)
    f.box("slate",a-.08,b+.08,12.69,12.93,-.69,d+.17)
    for h in (4.91,8.65,12.5):
        f.box("oak",a,b,h,h+.21,d,d+.13)
    for x in np.linspace(a+.08,b-.08,round((b-a)/.58)+1):
        f.box("oak",x-.055,x+.055,4.9,12.7,d,d+.08)
    for z in (5.76,9.44):
        f.box("iron",a+.29,b-.29,z,z+2.21,d+.08,d+.14)
        for x in np.arange(a+.34,b-.29,.37):
            f.box("stone:light",x,x+.038,z,z+2.21,d+.14,d+.19)
        for y in np.arange(z,z+2.24,.55):
            f.box("oak",a+.23,b-.23,y,y+.071,d+.14,d+.22)
    for x in np.arange(a+.23,b,.92):
        f.sweep("oak",[(0,4.41),(d,4.87),(d,4.96),(0,4.96)],x,x+.14)
f = Front(m,*west,east[0])
for y in (5.83,10.12):
    for x in (1.47,3.64):
        lancet(f,x,y,1.73,.73,False,"ashlar")

# Bell Tower: octagonal shaft with a weathered brick crown, low roof and an open timber lantern.
m.prism("stone",bell,deep,10.37,"slate")
m.prism("stone",belfry,10.3,14.56)
m.prism("brick",belfry,14.56,16.9,"slate")
for f in faces(m,bell):
    rubble(f,0,10.2,2.4)
    if f.width>3:
        loop(f,f.width/2,3.03)
        lancet(f,f.width/2,6.44,2.03,.54)
for f in faces(m,belfry):
    f.box("stone:light",0,f.width,14.27,14.59,-.03,.145)
    if f.width>2.6:
        for u in (-.41,.41):
            lancet(f,f.width/2+u,11.34,1.96,.5)
        f.box("slate",0,f.width,16.72,16.95,-.2,.16)
f = Front(m,(19.52,.72),(20.52,.72),(19,2))
f.lathe("slate",0,0,[(5.27,16.9),(1.15,18.15),(1.15,18.42)],8)
for a in np.arange(8)*np.pi/4:
    f.lathe("oak",.91*np.cos(a),.91*np.sin(a),[(.09,18.36),(.09,20.01)],5)
f.lathe("iron",0,0,[(.64,18.55),(.38,18.91),(.26,19.5),(.1,19.96)],10)
f.lathe("slate",0,0,[(1.3,19.94),(.62,20.44),(.25,21.09),(.05,21.7),(0,21.9)],8)
for tris in m.tris.values():
    for part in tris:
        part[..., 1] -= 4.55 - 3.68
m.save(Path(__file__).with_suffix(".glb"))
