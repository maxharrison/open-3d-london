"""The inner north and west curtains. The OSM houses against the wall stay separate.
Origin 533585, 180625. Zero follows the long west curtain at 6.1 m OD.
The north walk is at 17 to 18 m OD, above the western walk at 12 to 15 m."""
from pathlib import Path

from kit import Front
from masonry import bartizan, curtain, fortress, lancet, lights, loop, tower

m = fortress()
deep = -5
brick = [(75.67, -6.46), (74.98, -6.27), (74.89, -6.53), (66.1, -4.02), (66.17, -3.8), (65.45, -3.51),
         (66.26, -0.47), (67.08, 2.9), (67.92, 4.93), (69.09, 6.27), (70.25, 7.17), (71.9, 7.67),
         (73.67, 7.63), (75.46, 6.96), (76.57, 5.82), (77.25, 4.87), (77.62, 3.48), (77.84, 1.52),
         (77.66, -0.11), (76.79, -3.12)]
bowyer = [(45.25, 9.81), (45.65, 8.49), (45.73, 7.05), (45.81, 5.1), (46.01, 1.86), (46.1, 0.56),
          (42.44, 0.28), (42.29, 2.03), (35.97, 1.44), (35.65, 5.4), (35.46, 7.32), (35.67, 8.77),
          (36.14, 9.98), (37, 11.11), (38.02, 11.99), (39.33, 12.49), (40.81, 12.68), (42.01, 12.52),
          (43.11, 12.14), (44.24, 11.38), (44.85, 10.66)]
flint = [(7.04, 3.53), (7.42, 2.18), (8, -2.54), (-4.17, -3.92), (-4.72, 0.71), (-4.78, 1.86),
         (-4.58, 3.43), (-3.96, 4.92), (-2.72, 6.45), (-0.95, 7.48), (0.96, 7.88), (2.54, 7.72),
         (4.29, 7.09), (5.69, 5.96), (6.51, 4.68)]
devereux = [(-34.53, -2.26), (-31.82, -1.94), (-31.31, -5.97), (-36.3, -6.61), (-40.11, -6.97), (-42.39, -6.72),
            (-44.39, -5.62), (-45.83, -3.84), (-46.46, -1.64), (-46.21, 0.63), (-45.11, 2.63), (-43.32, 4.06),
            (-41.11, 4.7), (-38.84, 4.44), (-36.84, 3.34), (-35.4, 1.55), (-34.77, -0.63)]
beauchamp = [(-58.06, -48.74), (-56.6, -44.28), (-52.54, -45.62), (-54.67, -52.51), (-54.93, -53.35), (-56.84, -59.58),
             (-58.26, -64.2), (-62.01, -63.05), (-61.09, -60.05), (-63.28, -58.85), (-64.72, -57.06), (-65.35, -54.86),
             (-65.1, -52.6), (-64, -50.59), (-62.21, -49.16), (-60.01, -48.52)]
martin_brick = [(93.8, -11.6), (75.67, -6.46), (76.79, -3.12), (94.79, -8.13)]
brick_bowyer = [(65.45, -3.51), (46.01, 1.86), (45.81, 5.1), (66.26, -0.47)]
bowyer_flint = [(7.48, 2.07), (35.65, 5.4), (35.97, 1.44), (7.95, -1.77)]
flint_devereux = [(-4.32, -2.82), (-24.17, -5.04), (-31.31, -5.84), (-31.76, -2.3), (-4.72, 0.71)]
chapel_wall = [(-49.62, -22.89), (-43.78, -6), (-42.39, -6.72), (-41.37, -6.85), (-46.99, -22.89)]
green = [(-60.47, -70.25), (-61.25, -70.02), (-62.44, -73.9), (-61.64, -74.15), (-62.31, -76.33), (-63.84, -81.37),
     (-69.97, -101.83), (-70.9, -104.92), (-73.8, -104.09), (-62.01, -63.05), (-58.66, -64.1), (-59.47, -66.92)]
palace = [(-71.12, -111.97), (-70.32, -112.25), (-60.53, -115.93), (-56.12, -117.56), (-51.73, -119.24), (-27.83, -128.21),
     (-28.25, -129.24), (-71.75, -113.13)]
north_stair = [(-56.6, -44.28), (-52.54, -45.62), (-54.39, -51.63), (-54.67, -52.51), (-58.85, -51.19)]
south_stair = [(-62.01, -63.05), (-60.68, -58.74), (-56.93, -59.88), (-58.26, -64.2)]
bowyer_stair = [(42.44, 0.28), (42.15, 4.17), (45.81, 4.45), (46.1, 0.56)]
west_stair = [(-31.31, -5.97), (-36.3, -6.61), (-36.81, -2.57), (-31.82, -1.94)]

for ring,level in ((martin_brick,11.61),(brick_bowyer,11.27),(bowyer_flint,11.13),(flint_devereux,10.98)):
    curtain(m,ring,level,deep,(0,1),pitch=3.12)
curtain(m,chapel_wall,8.11,deep,(-1,0))
curtain(m,green,7.27,deep,(-1,0))
curtain(m,palace,5.12,deep,(-.35,-.94),pitch=0)

# Brick Tower and Bowyer stand proud of the wall to the north.
tower(m,brick,deep,15.41,3.21,density=1.1)
lights(m,brick,(6,8,11,14,17),(5.54,11.89))
lights(m,brick,(7,10,13,16),(9.23,),True)
bartizan(m,[brick[0],brick[2],(71.57,-5.58),(72.64,-1.94),brick[-1]],14.73,18.22)
f = Front(m,brick[2],brick[3],brick[12])
for x in (2.32,6.78):
    for dx in (-.42,.42):
        lancet(f,x+dx,11.43,2.27,.63)
    f.box("stone:light",x-1.09,x+1.09,13.93,14.12,0,.13)

tower(m,bowyer,deep,16.84,2.72)
bartizan(m,bowyer_stair,16.25,20.48)
lights(m,bowyer,(1,3,8,11,14,17,19),(5.12,12.56),True)
lights(m,bowyer,(10,13,16,18),(9.08,))
f = Front(m,bowyer[7],bowyer[8],bowyer[14])
for x in (1.72,3.13,4.54):
    lancet(f,x,12.72,2.83,.91,True,"ashlar")

# Flint has a corbel course beneath a crenellated parapet, with a narrow stair
# turret at the west end of the flat south wall.
tower(m,flint,deep,15.88,2.68)
bartizan(m,[flint[3],(-1.02,-3.56),(-1.43,.05),(-4.61,-.25)],14.62,19.44)
lights(m,flint,(1,3,5,7,9,11,13),(5.93,11.87))
for i in range(4,len(flint)):
    f = Front(m,flint[i],flint[(i+1)%len(flint)],(1,2))
    f.sweep("stone:light",[(0,14.44),(.1,14.47),(.23,15.22),(.23,15.48),(0,15.48)],.25,.55)
    f.box("stone:light",0,f.width,15.47,15.62,-.12,.24)
f = Front(m,flint[3],flint[2],flint[9])
for x in (4.12,6.02,7.92,9.82):
    lancet(f,x,11.91,2.36,.75,False)

# Devereux marks the bend with a broad near-circular drum.
tower(m,devereux,deep,15.45,3.12)
bartizan(m,west_stair,13.04,18.64)
lights(m,devereux,(5,7,9,11,13,15),(5.95,11.61))
lights(m,devereux,(6,10,14),(9.46,),True)
for i in range(5,16):
    f = Front(m,devereux[i],devereux[i+1],(-40,-1))
    f.box("stone:light",0,f.width,9.89,10.03,-.1,.12)

# The flat face of Beauchamp looks onto Tower Green. Two square projections
# flank the projecting semicircle on the moat side.
tower(m,beauchamp,deep,16.82,2.95,density=1.83)
bartizan(m,north_stair,15.83,19.83)
bartizan(m,south_stair,15.66,18.94)
lights(m,beauchamp,(8,10,12,14),(4.61,10.81))
lights(m,beauchamp,(9,11,13),(8.66,14.08),True)
f = Front(m,beauchamp[2],beauchamp[6],beauchamp[12])
for y in (6.34,11.88):
    for x in (3.21,8.28,13.82):
        for dx in (-.39,.39):
            lancet(f,x+dx,y,2.48,.59)
        f.box("stone:light",x-.98,x+.98,y-.19,y,-.1,.134)
for h in (5.68,10.82,15.95):
    f.box("stone:light",0,f.width,h,h+.16,-.09,.121)
for x in (5.66,10.99):
    f.box("stone:light",x-.29,x+.29,0,16.12,-.14,.1)
    loop(f,x,9.05,1.87,False)
m.save(Path(__file__).with_suffix(".glb"))
