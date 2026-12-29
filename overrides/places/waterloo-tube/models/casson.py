"""Four Casson Square. Coordinates in the entrance frame, from OSM way 535308535."""
import numpy as np
import shapely as s

from station import ROOT, york
from tube import Axis, Tube

outline = s.Polygon([(1.44,-6.2),(1.46,17.32),(39.83,24.53),(44.58,2.13)])
colours = dict(stone=0xD6CBB7,glass=0x344049,iron=0x323537,concrete=0xA79E90)


def tower(m):
    def slab(plan,z,h,mat):
        m.prism(mat,[york.at(x,y) for x,y in plan.exterior.coords[:-1]],z,h)

    # Keep the entire turn to the escalators clear, including the sloping south wall.
    ground = outline.difference(s.box(-1,-5.12,17.12,15.12))
    for part in s.get_parts(ground):
        slab(part,-2,3.48,'stone')
    slab(outline,3.48,4.32,'stone')
    slab(outline,4.32,104.5,'glass')
    slab(outline,104.5,105,'concrete')
    if not m.detail:
        return
    for a,b in zip(outline.exterior.coords,list(outline.exterior.coords)[1:]):
        p,q = york.at(*a),york.at(*b)
        side = Axis(p,q-p)
        length = np.linalg.norm(q-p)
        bays = round(length/3.5)
        for i,x in enumerate(np.linspace(0,length,bays+1)):
            width = .24 if i%3==0 else .13
            side.box(m,'stone',x-width,x+width,-.05,.36,4.28,104.6)
            if i<bays:
                side.box(m,'iron',x+.29,x+.38,0,.14,4.32,104.5)
                side.box(m,'iron',x+length/bays*.58,x+length/bays*.58+.08,0,.1,4.32,104.5)
        for j,z in enumerate(np.linspace(4.32,104.5,32)):
            side.box(m,'stone' if j%2==0 else 'iron',0,length,-.04,.26,z-.34,z)
            side.box(m,'iron',0,length,0,.12,z,z+.11)
        side.box(m,'stone',0,length,-.04,.37,104.45,105)
    for y in [-5.1,15.1]:
        york.box(m,'stone',0,1.55,y-.1,y+.1,-1.7,3.5)
    york.box(m,'stone',0,1.52,-5,15,3.24,4.32)


if __name__ == '__main__':
    for detail in [True,False]:
        m = Tube(colours,detail,0)
        tower(m)
        m.save(ROOT/('casson.glb' if detail else 'casson-far.glb'))
