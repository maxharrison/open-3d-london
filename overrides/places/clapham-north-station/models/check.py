"""Sample both escalators, stair lanes and platform edges from the street."""
from pathlib import Path

from station import es, front, rail, run, length, L, P
from tube_check import check_walk


def routes():
    for side in (-1,1):
        yield [(*front.o,0),(*front.at(0,-2),0),(*es.at(6,-4.25),0),(*es.at(-2,-3.55),0),(*es.at(-5.45,-3.26),0),
               (*es.at(-6,0),0),(*es.at(-2,0),0),(*es.at(-1,side*.82),0),(*es.at(0,side*.82),0),
               (*es.at(run,side*.82),L),(*es.at(length,side*.82),L),(*es.at(length+.7,side*.82),L),
               (11,-8,L) if side>0 else (15,-6,L),
               (*rail.at(-8.3,side*.68),L),(*rail.at(-7,side*.68),L),(*rail.at(0,side*.68),P),
               (*rail.at(4,side*.68),P),(*rail.at(4,side*1.69),P)]


if __name__ == '__main__':
    check_walk(Path(__file__).parent,routes())
