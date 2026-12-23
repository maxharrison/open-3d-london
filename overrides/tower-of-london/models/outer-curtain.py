"""Moat walls from Byward to the south-east return. Origin 533633, 180651.
Use the western curtain's 4.18 m OD datum: the northern outline is on the
bank, just below the walk. The east and north walks are near 11 m OD."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front
from masonry import faces, fortress, loop, merlons, parapet, rubble

m = fortress()
deep = -5
west = [(-143.99, -126.98), (-140.83, -117.96), (-135.91, -103.86), (-124.18, -70.23), (-105.92, -17.87), (-97.48, -20.8),
        (-126.99, -106.92), (-131.83, -121.06), (-135.11, -130.63), (-137.07, -129.94), (-138.6, -129.4), (-142.97, -127.84)]
legges = [(-90.08, -2.76), (-89.66, -4.93), (-88.57, -10.54), (-94.34, -14.14), (-97.48, -20.8), (-105.92, -17.87),
          (-106.19, -15.9), (-106.42, -13.71), (-106.44, -11.7), (-105.97, -9.37), (-105.05, -7.49), (-103.7, -5.43),
          (-102.01, -4.02), (-100.1, -3.02), (-98.14, -2.42), (-96.1, -1.97), (-94.11, -1.96), (-92.18, -2.24)]
north = [(-88.26, -12.16), (-88.57, -10.54), (-89.66, -4.93), (-90.08, -2.76), (-2.78, 11.7), (4.38, 12.89),
         (10.96, 10.26), (65, -11.31), (67.47, -13.33), (63.49, -23.1), (52.93, -18.51), (7.18, 1.36),
         (3.1, 3.13), (-1.43, 2.38)]
bastion = [(7.18, 1.36), (3.1, 3.13), (-1.43, 2.38), (-2.46, 9.45), (-2.78, 11.7), (4.38, 12.89),
           (10.96, 10.26), (10.09, 8.22)]
brass = [(63.49, -23.1), (67.47, -13.33), (70.26, -12.31), (72.64, -11.6), (75.22, -11.47), (78.05, -12.1),
         (80.42, -13.26), (82.73, -14.91), (84.65, -17.17), (85.93, -19.51), (87.13, -23.86), (87.34, -25.93),
         (87.13, -28.4), (86.51, -30.46), (85.51, -32.45), (84.55, -33.78), (83.08, -35.09), (81.47, -36.2),
         (79.37, -37.17), (77.25, -37.09), (69.2, -36.78), (69.42, -28.97)]
east = [(79.37, -37.17), (78.16, -67.17), (82.01, -67.19), (81.99, -70.88), (78, -70.87), (73.57, -186.95),
        (72.79, -186.93), (72.6, -192.6), (64.77, -192.46), (65.94, -152.3), (66.34, -138.54), (67.4, -102.14),
        (67.72, -90.99), (69.2, -36.78), (77.25, -37.09)]
west_rise = [(-140.83, -117.96), (-135.91, -103.86), (-126.99, -106.92), (-131.83, -121.06)]
NE = [(56.53, -10.31), (57.35, -8.27), (65, -11.31), (67.47, -13.33), (63.49, -23.1), (52.93, -18.51)]


def loopholes(f, level, spacing, triples):
    """Groups of three crosslets at the parapet, single slits lower down."""
    w = f.width
    n = max(1,round(w/spacing))
    for i in range(n):
        x = (i+.5)*w/n
        for dx in ((-1.28,0,1.28) if triples else (0,)):
            loop(f,x+dx,level-1.57,1.21)
        if i%2==0:
            loop(f,x-.47,level-4.42,1.36)
        if i%2 and w>10:
            f.box("stone:light",x-1.88,x-1.76,-1.61,level-.28,0,.102,(0,1,4))
            f.box("ashlar",x-2.02,x-1.62,level-.42,level-.16,0,.121)


def moat_face(a, b, inside, deck, height, pitch=0, triples=False):
    f = Front(m,a,b,inside)
    w = f.width
    f.box("stone",0,w,deck-.046,height,-1.28,.007,(0,))
    f.box("stone:dark",0,w,height-.09,height+.07,-1.35,.07,(0,))
    f.box("stone:dark",0,w,deep,1.13,-.09,.028,(0,1,4))
    rubble(f,1.16,height-.18,1.48)
    loopholes(f,height,7.7 if triples else 5.56,triples)
    if pitch:
        merlons(f,height+.07,pitch,1.04,1.16)


def casemates(a,b,inside,level):
    f = Front(m,a,b,inside)
    n = round(f.width/5.7)
    for x in (np.arange(n)+.5)*f.width/n:
        opening = f.opening(x,1.22,level-4.68,level-1.1,True,6)
        f.relief("stone:dark",opening,0,.018,"none")
        f.surround("stone:light",opening,.19,0,.068,False)
        f.box("oak",x-.69,x+.69,level-4.65,level-2.07,.018,.049,(0,1,3,4,5))
        f.box("iron",x-.024,x+.024,level-4.65,level-2.07,.049,.072,(0,1,3,4,5))
    f.box("stone",0,f.width,level-.02,level+.48,-.52,.02)
    f.box("stone:light",0,f.width,level+.48,level+.61,-.58,.08)


# The western curtain has an embattled upper walk and a raised battery by Byward.
for ring,h in ((west,7.68),(north,6.93),(east,6.9)):
    m.prism("stone",ring,deep,h,"stone:light")
m.prism("stone",west_rise,7.66,8.8,"stone:dark")
for i,h in enumerate((8.71,9.76,8.72,8.88)):
    moat_face(west[i],west[i+1],west[7],7.68,h,3.28,i==1)
casemates(west[5],west[8],west[3],7.68)

# Plain coping on the north and the long east run. The two changes of height
# at the bastions are braced by triangular returns.
for ring in (bastion,NE):
    m.prism("stone",ring,6.91,8.91,"stone:dark")
    parapet(m,ring,9.8,2.89)
moat_face(north[3],north[4],north[0],6.93,9.19)
moat_face(north[6],NE[1],north[9],6.93,9.42)
for a,b in ((north[0],north[-1]),(north[11],north[9])):
    casemates(a,b,north[5],6.93)
for a,b in ((0,1),(4,5)):
    moat_face(east[a],east[b],east[12],6.9,9.39,triples=True)
casemates(east[8],east[13],east[4],6.9)
m.prism("stone",east[1:5],6.88,9.21,"slate")
parapet(m,east[1:5],10.07,1.86)
for f in faces(m,east[1:5]):
    loop(f,f.width/2,6.66,1.52)
    loop(f,f.width/2,3.71,1.37)
    rubble(f,.2,8.73,2.1)
for a,b,c in ((north[3],north[4],north[0]),(NE[1],north[6],north[9]),(east[0],east[1],east[12]),(west[4],west[3],west[7])):
    f = Front(m,a,b,c)
    f.relief("stone",s.Polygon([(0,8.69),(0,10.99),(7,8.69)]),-1.34,.017)
    f.beam("stone:dark",(0,11.04),(7,8.74),.13,1.38,-.63)


def battery(ring, edges, level, guns):
    """Legge's broad gun ports differ from the finer loops of Brass Mount."""
    m.prism("stone",ring,deep,level,"stone:dark")
    parapet(m,ring,level+1.02,0,depth=1.45)
    for j in edges:
        f = Front(m,ring[j],ring[(j+1)%len(ring)],np.mean(ring,axis=0))
        w = f.width
        rubble(f,-1.45,level,3.8)
        if j%2==0:
            merlons(f,level+1.02,4.4,1.22,1.29,cap="stone:dark")
        f.box("stone:dark",0,w,level+.87,level+1.04,-1.49,.086)
        f.box("stone:dark",0,w,deep,.68,-.1,.031,(0,1,4))
        if guns:
            f.box("stone:light",0,.42,deep,level-.28,-.08,.062,(0,1,4))
            if j%2:
                loop(f,w/2,6.31,1.21,False)
                hole = f.opening(w/2,.83,8.28,9.51,True,8)
                f.surround("brick",hole,.17,0,.109)
                f.relief("stone:light",hole,0,.042,"none")
                f.box("iron",w/2-.37,w/2+.37,8.29,9.04,.04,.067)
                for x in (-.21,0,.21):
                    f.box("slate",w/2+x-.03,w/2+x+.03,8.3,9.03,.06,.11)
        else:
            if j%2:
                loop(f,w/2,8.01,1.57,False)
            if j%4==0:
                f.box("ashlar",.09,.22,-1.6,level+.73,-.1,.134,(0,1,4))
                f.box("ashlar",-.03,.34,level+.56,level+.83,0,.137)


battery(legges,range(5,18),10.72,True)
battery(brass,range(1,18),10.78,False)
m.save(Path(__file__).with_suffix(".glb"))
