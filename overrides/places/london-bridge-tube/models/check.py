"""Follow the exported solids from each public entrance to the platform edges."""
import numpy as np

from station import (ROOT, names, entries, grid, old, K, H, W, N, west, west_rise, run, lower,
                     length, entry, main_runs, at, links, Axis, joiner, jubilee_top,
                     jubilee_lower, direct, transfer, J, M, jubilee_links)
from tube_check import check_walk


def flat(points,h):
    return [(*p,h) for p in points]


def descent(f,d,a,b,offset=.83):
    return [(*f.at(0,offset),a),(*f.at(d,offset),b)]


def routes():
    yield descent(entries[0][0],11.82,1.48,0,0)+[(163.14,44,0)]
    yield flat([(188.84,49.73),(183,49.73),(183,44),(163.14,44)],0)
    yield flat([(188.73,37.38),(183,37.38),(183,44)],0)
    yield flat([(185.46,30.08),(185.46,34),(183,37.38)],0)
    yield flat([(159.81,35.83),(159.81,44),(163.14,44)],0)
    yield flat([(173.56,4.7),*joiner[1:3][::-1],joiner[0],(180,44)],0)
    for i,x in enumerate((-15,14)):
        f = main_runs[i]
        g = Axis(at(x,-14),old.v)
        offset = 0 if i==0 else .83
        yield flat([(163.14,44),(147,44),f.at(-3,offset)],0)+descent(f,37,0,H,offset)+flat(
            [f.at(47,0),g.at(-6,0)],H)+descent(g,10.3,H,N,0)+[(*at(x,0),N)]
    yield [(*entry.o,K)]+flat([entry.at(5.1,0),entry.at(8,0),(-1.5,-29),lower.at(-2,.83)],0)+descent(lower,length,0,W)+flat(
        [lower.at(length+2.6,0),(-19.3,-19),(-21,-15)],W)
    yield descent(west,run,west_rise,W,0)+flat([west.at(run+4-west_rise,0),(-25,-18),(-21,-15),at(-100,0),
                                           at(-93.25,0),at(-92,.83),at(-90,.83)],W)
    yield descent(Axis(at(-90,0),old.u),24,W,H)+[(*at(-63,0),H),(*at(-53,0),N)]
    yield flat([at(-53,0),at(65,0)],N)
    for x in links:
        yield flat([at(x,-21.44),at(x,21.44)],N)

    yield flat([(168.62,44),(168.62,29)],0)+descent(jubilee_top,31.42,0,M,0)+flat(
        [(168.62,-10),(158,-13.17)],M)+descent(jubilee_lower,36,M,J)+[(107,-14,J)]
    yield flat([(-21,-15),(-12,-13.17)],W)+descent(direct,42,W,J)+[(50,-14,J)]
    yield flat([(96,40),(59,45),(59,23),(55,-14)],H)+descent(transfer,17.6,H,J,0)+[(81,-14,J)]
    # Stop short of the closed screen and its projecting equipment jamb.
    for x in jubilee_links:
        yield flat([(x,-21.42),(x,-6.58)],J)
    for y in (-20.2,-7.8):
        yield flat([(50,y),(162,y)],J)


if __name__ == '__main__':
    check_walk(ROOT,routes(),names,{'west':west_rise})
