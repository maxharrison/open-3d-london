"""Walk each street entrance, spiral, bridge and platform approach."""
import numpy as np

from station import ROOT, H, B, bank, second, doors, levels, names, shaft
from tube_check import check_walk


def helix(frame):
    path = [(*frame.at(1.95,3.4),0)]
    for i in range(141):
        t = -i*np.pi/20
        path.append((*frame.at(1.95*np.cos(t),1.95*np.sin(t)),H*i/140))
    return path+[(*frame.at(-1.95,3.4),H)]


def routes():
    yield [(*doors[0][0].o,0),(-30,-88,0),(-30,-94,0),(-23.65,-96,0),(-23.65,-99.1,0)]
    yield [(*doors[1][0].o,0),(-35.5,-107.98,0),(-35.5,-95,0),(-30,-94,0)]
    yield helix(shaft)+[(-27.55,-95,H),(-33.8,-95,H),(-33.8,-98.24,H),(-36,-98.24,H),(-36,-99,H),(-59,-99,H)]
    for i,(x,edge) in enumerate([(-59,-52.56),(-36,-42.44)]):
        z = levels[i]
        for y,sign in [(-99,1),(8,-1)]:
            v = y+12.8*sign
            yield [(x,y,H),(x,y+1.4*sign,H),(x,v-1.4*sign,z),(x,v,z),(edge,v,z)]
        yield [(edge+(-1.7 if not i else 1.7),y,z) for y in (-86.2,-4.8)]
    yield [(-59,8,H),(-36,8,H)]

    for i in (2,3,4):
        face = doors[i][0]
        path = [(*face.at(0,d),0) for d in (0,1.45)]
        if i==4:
            path += [(-62.1,36.05,0),(-62,38,0),(-62,51,0)]
        else:
            path += [(-71.3,51,0)]
        yield path+[(-64.75,51,0),(-64.75,44.1,0)]
    yield helix(second)+[(-68.65,45.8,H),(-74,45.8,H),(-74,32.5,H),
                         (*bank.at(-18,0),H),(*bank.at(-14,0),H)]
    yield [(-59,8,H),(-62,8,H),(*bank.at(-42,0),H),(*bank.at(-39,0),H)]
    for x in (-20,5):
        yield [(*bank.at(x-19,0),H),(*bank.at(x-1.4,0),B),(*bank.at(x,0),B)]
        yield [(*bank.at(x,y),B) for y in (-6.44,6.44)]
    for y in (-4.6,4.6):
        yield [(*bank.at(x,y),B) for x in (-20,5)]


if __name__ == '__main__':
    check_walk(ROOT,routes(),names)
