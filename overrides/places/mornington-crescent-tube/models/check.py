from station import ROOT, site, rails, L, H, P, shaft, shop, steps, np, bend
from tube_check import check_walk


def routes():
    def path(points):
        return [[*(site.grid.at(x,y)-site.grid.o),z-L] for x,y,z in points]
    route = [(*shop.at(x,y),L) for x,y in [(0,-.05),(0,-2.25),(14.05,-2.25),(14.05,-6)]]
    for i in range(steps*2+1):
        t = -i*np.pi/20
        route.append((*shaft.at(1.95*np.cos(t),1.95*np.sin(t)),L+(H-L)*i/(steps*2)))
    route += [(*shop.at(x,y),H) for x,y in [(10.15,-6),(10.15,-3.5),(3.4,-3.5)]]
    yield path(route+[(*bend,H),(14,3,H),(14,0,H),(11,0,H),(2.5,0,P),(0,0,P)])
    for r in rails:
        yield path([(0,0,P),(*r.at(r.door,2.35),P)])
        yield path([(*r.at(x,3),P) for x in [-6,*r.joints[1:-1],133]])


if __name__=='__main__':
    check_walk(ROOT,routes(),site.names)
