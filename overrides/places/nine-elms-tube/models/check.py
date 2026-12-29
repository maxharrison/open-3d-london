from station import ROOT,site,parts,L,P
from tube_check import check_walk


def routes():
    def path(points):
        return [[*(site.grid.at(x,y)-site.grid.o),h-L] for x,y,h in points]
    for d in (1,-1):
        for y in {.25,10*d}:
            yield path([(76.05,y,L),(70,y,L),(70,.8*d,L),(55,.8*d,L),
                        (19,.8*d,P),(15,.8*d,P),(15,6.7*d,P),(15,8.1*d,P)])
        yield path([(-69,d*6.7,P),(69,d*6.7,P)])


if __name__=='__main__':
    check_walk(ROOT,routes(),list(parts))
