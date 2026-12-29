from station import ROOT, site, rails, L, H, P, shaft, steps, np
from tube_check import check_walk


def routes():
    def path(points):
        return [[*(site.grid.at(x,y)-site.grid.o),z-L] for x,y,z in points]
    yield path([(12.84,7.5,L),(12.84,11,L),(1.85,11,L),(1.85,7.5,L)])
    route = [(5.05,11,L),(5.05,21.6,L)]
    for i in range(steps*2+1):
        t = -i*np.pi/20
        route.append((*shaft.at(1.95*np.cos(t),1.95*np.sin(t)),L+(H-L)*i/(steps*2)))
    yield path(route+[(8.95,21.6,H),(8.95,15,H),(8.95,-15,H)])
    for r,y in zip(rails,(15,-15)):
        yield path([(8.95,y,H),(10,y,H),(21.5,y,P),(24.5,y,P),(*r.at(r.door,2.3),P)])
        yield path([(*r.at(x,3),P) for x in [-6,*r.joints[1:-1],133]])


if __name__=='__main__':
    check_walk(ROOT,routes(),site.names)
