"""Walk the routes from all three Clapham Common entrances."""
from pathlib import Path

import numpy as np

from station import west, east, es, rail, H, L, P
from tube_check import check_walk


if __name__ == '__main__':
    length = np.hypot(21.3,13.5)
    gates = es.at(-6,0), es.at(0,0)
    start = west.at(6.15,0)
    paths = [[(*west.at(0,i),0),(*west.at(0,np.sign(i)*1.15),-1.44),
              (*west.o,-1.44),(*west.at(1.15,0),-1.44),(*start,H),(*west.at(8,0),H),(*es.at(-10,0),H)] for i in (-3.78,3.78)]
    paths.append([(*east.o,0),(*east.at(6.5,0),H),(*east.at(8,0),H)])
    for path in paths:
        path.extend([(*gates[0],H),(*es.at(-2,0),H),(*es.at(-1,.82),H),(*es.at(0,.82),H),
                     (*es.at(length,.82),L),(*es.at(length+1.2,.82),L),(71.5,8.5,L), (74,11,L), (*rail.at(-8.2,0),L),(*rail.at(-7,0),L),(*rail.o,P),(*rail.at(4,0),P)])
    for side in (-1,1):
        paths.append([(*rail.at(4,0),P),(*rail.at(4,side*1.69),P)])
    check_walk(Path(__file__).parent, paths)
