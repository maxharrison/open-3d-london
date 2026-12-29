"""Walk both glass entrances, the ticket gates and the paid hall."""
from station import ROOT, heights, grid, entries, names, H, N, bank, spine, cross, rails
from station import central, crails, cbank, C, links
from station import dean, east, west, erails, cuts, E
from tube_check import check_walk


def routes():
    for (a,length,w),street in zip(entries,heights):
        for y in (-2.375,-.725,1.78):
            yield [(*a.at(x,y),z) for x,z in [(.3,street),(3,street),(length,H),(24,H)]]
    yield [(*grid.at(x,y),H) for x,y in [(19,0),(25.75,0),(25.75,-37)]]


    yield [(*grid.at(25.75,-22+.825),H),(*bank.at(0,.825),H),(*bank.at(38,.825),N),(*spine.at(10,.825),N)]
    yield [(*spine.at(x,0),N) for x in (6,47)]
    for x in cross:
        yield [(*spine.at(x,y),N) for y in (-5,5)]
    for a in rails:
        yield [(*a.at(x,3.5),N) for x in (-6,133)]


    yield [(*grid.at(25.75,-32),H),(*grid.at(18,-32),H),(*central.at(97,-.825),H),
           (*cbank.at(0,.825),H),(*cbank.at(36,.825),C),(*central.at(52,-.825),C)]
    for x in links:
        yield [(*central.at(x,y),C) for y in (-5,5)]
    for a in crails:
        yield [(*a.at(x,3.5),C) for x in (-6,133)]


    yield [(*dean.at(x,y),.5) for x,y in [(.4,0),(18.5,0),(18.5,6)]]
    yield [(*grid.at(25.75,-14.85),H),(*grid.at(32,-14.85),H),(*east.at(-3,.825),H)]
    for a,h,l,b in [(west,.5,45.5,-220),(east,H,34,4)]:
        yield [(*a.at(-3,.825),h),(*a.at(0,.825),h),(*a.at(l,.825),E),(*a.at(l+3,0),E),(b,-150,E)]
    yield [(-220,-150,E),(4,-150,E)]
    for a,doors in zip(erails,cuts):
        yield [(*a.at(x,4),E) for x in (1,215)]
        for x in doors:
            yield [(*a.at(x,4),E),(*a.at(x,8),E),(a.at(x,8)[0],-150,E)]


if __name__ == '__main__':
    check_walk(ROOT,routes(),names)
