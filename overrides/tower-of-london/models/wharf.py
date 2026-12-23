"""The low river curtain, Cradle, Well and Develin. Origin 533610, 180470.
Zero is 4.30 m OD on the gallery. The parapet and gallery share a service arch.
The OSM outline at Cradle is solid, so its water gate has closed doors."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front
from masonry import bartizan, faces, fortress, lancet, loop, parapet, rubble, tower, vault

m = fortress()
deep = -5
byward = [(-101.93, 30.87), (-115.75, 35.86), (-116.54, 36.15), (-115.42, 39.32), (-100.78, 34.03), (-100.98, 33.48)]
causeway = [(-100.98, 33.48), (-72.83, 22.96), (-73.56, 21.06), (-101.75, 31.38)]
rim = [(-64.49, 17.74), (-64.68, 17.26), (-101.93, 30.87), (-101.75, 31.38)]
wharf = [(31.1, -17.82), (-39.61, 7.14), (-39.44, 7.64), (13.61, -11.08), (31.29, -17.31), (34.19, -17.42),
         (34.75, -17.45), (34.74, -17.95)]
lawn = [(14.26, -9.34), (13.61, -11.08), (-39.44, 7.64), (-38.75, 9.53)]
landing = [(13.61, -11.08), (14.26, -9.34), (14.83, -7.77), (20.57, -9.83), (20.77, -9.26), (32.62, -13.67),
           (31.82, -15.82), (33.65, -15.92), (33.6, -16.75), (34.19, -17.42), (31.29, -17.31)]
cradle = [(42.59, -18.25), (42.44, -20.78), (37.11, -20.56), (37.25, -18.04), (34.74, -17.95), (34.75, -17.45),
          (34.83, -15.3), (34.86, -14.18), (34.88, -13.56), (35.32, -13.57), (43.71, -13.89), (44.2, -13.91),
          (44.19, -14.37), (44.07, -17.79), (44.05, -18.31)]
stair = [(35.11, -17.47), (34.75, -17.45), (34.19, -17.42), (33.6, -16.75), (33.65, -15.92), (33.66, -15.86),
         (34.33, -15.27), (34.83, -15.3), (35.23, -15.33), (35.82, -15.99), (35.77, -16.88)]
gallery = [(47.37, -13.18), (49.92, -13.26), (50.02, -10.03), (55.6, -10.16), (76.8, -10.84), (76.64, -16.21),
           (78.01, -16.25), (77.93, -18.94), (47.23, -18)]
parapet_front = [(44.07, -17.79), (47.23, -18), (77.93, -18.94), (77.98, -19.51), (56.32, -18.78), (55.81, -18.76),
                 (53.98, -18.68), (44.05, -18.31)]
well = [(82.75, -16.25), (82.66, -19.65), (82.59, -22.21), (77.94, -21.7), (77.98, -19.51), (77.93, -18.94),
        (78.01, -16.25), (79.88, -16.2)]
well_stair = [(85.69, -16.3), (85.6, -19.72), (82.66, -19.65), (82.75, -16.25)]
ruin = [(77.98, -8.55), (79.73, -8.51), (79.88, -16.2), (78.01, -16.25)]
end = [(95.32, -19.55), (95.31, -20.06), (85.6, -19.72), (85.62, -19.23)]
corner = [(88.9, -11.49), (95.6, -11.6), (95.47, -15.3), (95.32, -19.55), (85.62, -19.23), (85.67, -17.33),
          (88.72, -17.42)]
develin = [(95.32, -19.55), (95.47, -15.3), (96.22, -15.32), (104.99, -15.56), (104.85, -20.27), (95.31, -20.06)]
link = [(95.47, -15.3), (95.6, -11.6), (95.79, -5.93), (96.57, -5.95), (96.22, -15.32)]


def wall(ring, h, rim=False):
    m.prism("stone",ring,deep,h,"stone:light")
    for f in faces(m,ring):
        if f.width<2:
            continue
        rubble(f,-2.37,h-.25,1.7)
        if rim:
            f.sweep("stone:light",[(0,h-.28),(.09,h-.2),(.09,h-.06),(.04,h),(-.2,h)],0,f.width)
            if f.out[1]<-.7:
                for x in np.arange(2,f.width-1,4.38):
                    loop(f,x,h-1.6,1.17)
                    for y in (h-2.96,h-.57):
                        f.box("stone:dark",x-.15,x+.15,y,y+.18,.012,.043,(0,1,3,4,5))


# The low wall and the walk behind it are separate OSM outlines.
wall(byward,5.05)
parapet(m,byward,5.95,2.56)
wall(causeway,3.26)
wall(rim,4.42,True)
wall(wharf,4.29,True)
wall(lawn,3.26)
wall(landing,3.4)
wall(ruin,3.23)
wall(corner,3.52)
wall(end,4.68,True)
wall(link,5.47,True)

# Cradle Tower: rectangular projection in the river wall, octagonal stair, paired lancets.
tower(m,cradle,deep,8.26,2.38,density=3.14)
bartizan(m,stair,deep,12.06)
f = Front(m,cradle[2],cradle[1],cradle[7])
c = f.width/2
portal = s.Polygon([(c-1.63,-2.66),(c+1.63,-2.66),(c+1.63,1.03),(c+1.47,1.71),
                    (c+.95,2.32),(c,2.95),(c-.95,2.32),(c-1.47,1.71),(c-1.63,1.03)])
f.relief("oak",portal,0,.027,"none")
for w,d,colour in ((.41,.067,"stone:light"),(.19,.14,"ashlar")):
    f.surround(colour,portal,w,0,d,False)
for x in np.arange(c-1.5,c+1.61,.24):
    f.relief("iron",s.box(x-.018,-2.7,x+.018,3).intersection(portal),.028,.054,"none")
for y in (-1.33,-.45,.58,1.28):
    f.box("iron",c-1.56,c+1.56,y,y+.16,.032,.112)
    for x in np.arange(c-1.44,c+1.55,.32):
        f.bump("slate",x,y+.08,.048,.11)
for dx in (-.53,.53):
    lancet(f,c+dx,4.93,2.49,.68,True,"ashlar")
f.surround("stone:light",f.opening(c,1.07,4.85,7.91,True),.19,0,.125,False)
for f in faces(m,cradle):
    if f.width>6:
        for x in (1.36,f.width-1.36):
            lancet(f,x,4.83,2.26)
        f.box("stone:light",0,f.width,4.49,4.65,-.09,.114)
        door = f.opening(f.width/2,1.04,-1.66,3.02,True)
        f.relief("oak",door,0,.032,"none")
        f.surround("ashlar",door,.28,0,.131,False)

# The same vaulted opening cuts the raised front wall and the gallery behind it.
body = gallery[:8]+parapet_front[3:]+[parapet_front[0],gallery[-1]]
vault(m,body,[(53.25,-18.64),(58.36,-18.82)],[(53.04,-10.12),(58.15,-10.28)],2.66,1.84,4.89,deep,trim=.074)
for a,b,inside in ((parapet_front[7],parapet_front[3],gallery[4]),(gallery[2],gallery[4],gallery[7])):
    f = Front(m,a,b,inside)
    h = 6.05 if f.out[1]<0 else 5.45
    f.box("stone",0,f.width,4.86,h,-.53,.012)
    f.box("stone:light",0,f.width,h-.11,h+.08,-.63,.08)
    clear = sorted(np.dot(p-f.a,f.along) for p in ((52.31,-18.68),(59.08,-18.8)))
    rubble(f,-1.7,h-.13,2.53,[s.box(clear[0],-3,clear[1],5.18)])
    for x in np.arange(1.82,f.width-1,3.64):
        if x<clear[0]-.68 or x>clear[1]+.68:
            loop(f,x,3.29,1.54)
            if f.out[1]<0:
                f.box("stone:dark",x-.22,x+.22,.37,.65,0,.053)
    if f.out[1]<0:
        for x in (clear[0]-.52,clear[1]+.52):
            f.box("stone:light",x-.29,x+.29,deep,5.95,-.05,.072)
            f.box("ashlar",x-.34,x+.34,5.47,5.63,0,.093)
for a,b in ((gallery[0],gallery[1]),(gallery[1],gallery[2])):
    f = Front(m,a,b,gallery[7])
    f.box("stone",0,f.width,4.86,5.46,-.52,0)

tower(m,well,deep,7.27,2.46,density=3.76)
bartizan(m,well_stair,deep,10.96)
for f in faces(m,well):
    if f.width>2.4:
        loop(f,f.width/2,1.81,1.69,False)
        lancet(f,f.width/2,4.36,1.84,.56)
        f.box("stone:light",0,f.width,3.72,3.86,-.04,.11)
for f in faces(m,well_stair):
    loop(f,f.width/2,3.38,1.93)

# Develin projects beyond the south-east return. Its little tower has a second
# roof walk and square crenels, an arched blind light and a crosslet.
tower(m,develin,deep,7.41,2.36,density=3.2)
keep = [(100.66,-20.15),develin[4],develin[3],(100.79,-15.45)]
bartizan(m,keep,7.36,9.71)
for f in faces(m,develin):
    if f.width>4:
        for x in np.arange(1.42,f.width-1,2.99):
            loop(f,x,2.27)
            opening = f.opening(x,.43,4.82,6.26,True)
            f.relief("stone:dark",opening,0,.026,"none")
            f.surround("stone:light",opening,.13,0,.055)
        f.box("stone:light",0,f.width,6.77,6.93,-.18,.124)
        for x in np.arange(.29,f.width-.16,.72):
            f.sweep("stone:light",[(0,6.31),(.16,6.6),(.16,6.8),(0,6.8)],x-.12,x+.12)
m.save(Path(__file__).with_suffix(".glb"))
