from station import site, rails, ROOT, np
from tube_check import check_walk


def routes():
    def path(points):
        return [[*(site.grid.at(x,y)-site.grid.o),z-site.level] for x,y,z in points]
    yield path([(-13.3,0,5),(13.3,0,5)])
    for x,r in zip((8.8,-12),rails):
        yield path([(x,0,5),(x,10,5),(x,20,-.4),(x,22.5,-.4),(*r.at(r.door,2.4),-.4)])
    yield path([(10.45,0,5),(10.45,-10,5),(10.45,-31,-5.9),(10.45,-35,-5.9)])
    turns = [[],[(-20,-35),(-20,62),(-29.5,62)],[(-12,-35),(-12,-120),(9.5,-120)],[]]
    for r,via,(_,e,t,w,z,h,_) in zip(rails[2:],turns,site.runs[3:]):
        start,end = e.at(0,0),e.at(t,0)
        yield path([(*p,z) for p in [(10.45,-35),*via,*([] if via else [(start[0],-35)]),start]]+
                   [(*end,h),(*r.at(r.door,5.3),h),(*r.at(r.door,2.4),h)])
    for r in rails:
        yield path([(*r.at(x,3),r.z) for x in [-6,*r.joints[1:-1],133]])


if __name__=='__main__':
    check_walk(ROOT,routes(),site.names)
