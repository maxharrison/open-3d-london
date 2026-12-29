from station import ROOT,site,rails,L,H,v,np
from tube_check import check_walk


def routes():
    def path(points):
        return [[*(site.grid.at(x,y)-site.grid.o),z-L] for x,y,z in points]
    yield path([(13.3,10.15,L),(13.3,16.9,L),(10,16.9,L),(10,20.25,L),(10,65,H),(10,67,H)])
    yield path([(.65,21.7,L),(6,21.7,L),(6,16.9,L),(10,16.9,L)])
    yield path([(10,67,H),(-7.5,66,H),(-7.5,-19,H)])
    for r,(_,e,t,w,z,h,_) in zip(rails,site.runs[1:]):
        x,y = e.o
        pts = [(-7.5,y,H)] if r.line=='Northern' else [(10,67,H),(*e.at(-2,0),H)]
        yield path(pts+[(x,y,H),(*e.at(t,0),h),(*e.at(t+3 if r.line=='Northern' else t+4,0),h),(*r.at(r.door,2.32),h)])
        yield path([(*r.at(t,3),h) for t in [-6,*r.joints[1:-1],133]])


if __name__=='__main__':
    check_walk(ROOT,routes(),site.names)
