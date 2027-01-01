"""Joined halls, sloping links and platform finishes for large Tube stations."""
import numpy as np
import shapely as s

from tube import Axis, escalators, lining, panel, point, side_platform, wall


def at_level(m, height, build, *args):
    """Build one entrance relative to its pavement, then place it in the station."""
    start = {k:len(v) for k,v in m.tris.items()}
    build(m,*args)
    for k,parts in m.tris.items():
        for tri in parts[start.get(k,0):]:
            tri[:,:,1] += height


def hall(m, grid, plan, level, portals, lights):
    """A union of corridors, with open ends shared with the adjacent flights."""
    for tri in s.get_parts(s.constrained_delaunay_triangles(plan)):
        ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
        m.add('steel', [point(grid.at(x,y), level) for x,y in ring])
        m.add('tile', [point(grid.at(x,y), level+3.2) for x,y in ring[::-1]])
    edges = plan.boundary.difference(s.union_all([s.LineString(p).buffer(.00001) for p in portals]))
    for part in s.get_parts(edges):
        for a,b in zip(part.coords, list(part.coords)[1:]):
            u,v = grid.at(*a),grid.at(*b)
            wall(m,u,v,level,level+3.2,trim=False)
            if m.detail:
                axis = Axis(u,v-u)
                length = np.linalg.norm(v-u)
                for side in (-1,1):
                    for x in np.arange(1.2,length-.01,1.2):
                        panel(m,axis,'steel',x,x+.012,side*.095,level+.14,level+3)
                    for z,h,mat in [(0,.14,'iron'),(3,3.05,'steel')]:
                        panel(m,axis,mat,0,length,side*.1,level+z,level+h)
    if m.detail:
        for x,y,a,b in lights:
            grid.box(m,'lamp',x,a,y,b,level+3.09,level+3.18)


def flight(m, axis, length, top, bottom, half, mechanical=False):
    steps = round((top-bottom)/.17)
    if mechanical:
        escalators(m,axis,length,top,bottom,steps)
        if m.detail:
            profile = [(-2.46*np.cos(t),1.88+1.3*np.sin(t)) for t in np.linspace(0,np.pi,25)]
            for i,((y,h),(v,k)) in enumerate(zip(profile,profile[1:])):
                a,b,c,d = [point(axis.at(x,q),top+z-(top-bottom)*x/length)
                           for x,q,z in [(0,y,h),(0,v,k),(length,v,k),(length,y,h)]]
                m.add('steel' if i%4 else 'iron',[[a,b,c],[a,c,d]])
            for x in np.arange(.3,length-1.45,1.65):
                h = top+3.04-(top-bottom)*x/length
                axis.box(m,'lamp',x,x+1.4,-.11,.11,h,h+.08,(top-bottom)*1.4/length)
    else:
        axis.stairs(m,0,length,half,top,bottom,steps)
        for y in (-half,half):
            axis.box(m,'tile',0,length,y-.08,y+.08,top-.32,top+3.2,top-bottom)
        axis.box(m,'tile',0,length,-half,half,top+3.2,top+3.35,top-bottom)
        if m.detail:
            axis.box(m,'lamp',0,length,-.1,.1,top+3.08,top+3.18,top-bottom)
    # Bridge the millimetre rounding of the two independently exported slabs.
    axis.box(m,'iron',0,length,-half,half,top-.49,top-.28,top-bottom)
    for x,h in [(0,top),(length,bottom)]:
        axis.box(m,'iron',x-.08,x+.08,-half,half,h-.32,h-.002)
        axis.box(m,'tile',x-.08,x+.08,-half,half,h+3.202,h+3.34)


def platform(m, axis, level, links, diagonal):
    side_platform(m,axis,level,[(x-1.4,x+1.4) for x in links])
    if not m.detail:
        return
    # The two halves of the Bakerloo paving have narrow bands half a pitch apart.
    for i,x in enumerate(np.arange(-7,134,1.5 if diagonal else 1.84)):
        for j in range(2):
            y = 2.8+j*1.25
            if diagonal:
                ring = [(x,y),(x+1.5,y),(x+1.5,y+1.25),(x,y+1.25)]
                k = (i+j)%2
                m.add('tile',[point(axis.at(*ring[n]),level+.006) for n in (k,k+1,k+2)])
            else:
                start = x+j*.92
                if start+.37>134:
                    continue
                a,b,c,d = [point(axis.at(u,v),level+.006) for u,v in
                           [(start,y),(start+.37,y),(start+.37,y+1.25),(start,y+1.25)]]
                m.add('tile',[[a,b,c],[a,c,d]])
    for x in links:
        for y in (x-1.45,x+1.45):
            axis.box(m,'iron',y-.05,y+.05,5.12,5.31,level,level+3.2)
        axis.box(m,'iron',x-1.5,x+1.5,5.12,5.31,level+2.9,level+3.2)
    for a,b in zip([-7]+[x+1.4 for x in links],[x-1.4 for x in links]+[134]):
        for end in [x for x in axis.joints if a<x<b]+[b]:
            for row,h in enumerate(np.arange(.2,2.48,.17)):
                panel(m,axis,'steel',end,a,5.29,level+h,level+h+.009)
                if not diagonal:
                    for x in np.arange(a+.17+row%2*.17,end-.01,.34):
                        panel(m,axis,'steel',x+.007,x,5.285,level+h+.009,level+h+.17)
            a = end


class BentRail(Axis):
    """Straight chords meeting on the bisector of each bend, including the platform edge."""
    def __init__(self, grid, centre, y, sign, bends):
        super().__init__(grid.at(centre,y),sign*grid.u)
        self.joints = sorted(67+(x-centre)*sign for x,angle in bends)
        self.turns = []
        for side in (-1,1):
            before = 0
            for x,angle in sorted(bends,key=lambda pair:abs(pair[0]-centre)):
                if (x-centre)*side<0:
                    continue
                along = grid.u*np.cos(angle)+grid.v*np.sin(angle)
                across = grid.v*np.cos(angle)-grid.u*np.sin(angle)
                self.turns.append((side*sign,67+(x-centre)*sign,sign*along,sign*across,np.tan((angle-before)/2)))
                before = angle

    def at(self, x, y):
        p,along,across = self.o+(x-67)*self.u,self.u,self.v
        for side,joint,u,v,tangent in self.turns:
            if side*(x-joint)<0:
                continue
            if x==joint:
                return p+y*(across-tangent*along)
            p += (x-joint)*(u-along)
            along,across = u,v
        return p+y*across

    def box(self, m, mat, a, b, c, d, lo, hi, drop=0):
        for end in [x for x in self.joints if a<x<b]+[b]:
            super().box(m,mat,a,end,c,d,lo,hi)
            a = end


def screen_bore(m):
    return [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]


def screens(m, rail, level, links):
    """Island face with a full-height screen and a barrel over the track."""

    def box(mat,a,b,c,d,z,h):
        rail.box(m,mat,a,b,c,d,level+z,level+h)

    bore = screen_bore(m)
    for a,b in [(-32,-7),(134,159)]:
        lining(m,rail,level,a,b,bore,'iron')
    arch = [(-2,-1.35),(-2,1.05),*[(1.65-3.65*np.cos(t),1.05+3.52*np.sin(t))
            for t in np.linspace(0,np.pi*.79,33 if m.detail else 13)[1:]],(5.3,3.2)]
    lining(m,rail,level,-7,134,arch,'tile')
    end = s.Polygon([*arch,(5.3,-1.35)]).difference(s.Polygon(bore))
    for x in (-7,134):
        for tri in s.get_parts(s.constrained_delaunay_triangles(end)):
            ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            m.add('steel',[point(rail.at(x,y),level+h) for y,h in (ring if x<0 else ring[::-1])])
    box('iron',-32,159,-2.02,5.31,-1.58,-1.35)
    box('stone',-7,134,1.55,5.3,-1.35,0)
    box('steel',-7,134,5.2,5.4,-.15,-.002)
    box('steel',-7,134,5.2,5.4,3.202,3.3)
    for y in [-.75,.75]:
        box('steel',-32,159,y-.035,y+.035,-1.15,-.98)
    box('clear' if m.detail else 'glass',-7,134,1.64,1.69,.13,2.32)
    box('iron',-7,134,1.57,1.75,0,.16)
    box('steel',-7,134,1.56,1.79,2.3,4.58)
    for a,b in zip([-7]+[x+1.4 for x in links],[x-1.4 for x in links]+[134]):
        box('tile',a,b,5.3,5.42,0,3.2)
        if m.detail:
            box('iron',a,b,5.22,5.3,0,.31)
            box('steel',a,b,5.2,5.3,2.18,3.2)
            box('lamp',a,b,5.17,5.2,2.21,2.44)
            for x in np.arange(a+.2,b-.1,1.2):
                box('steel',x,x+.016,5.16,5.31,.31,3.2)
            for x in np.arange(a+1,b-4,7):
                box('stone',x,x+3.5,4.95,5.29,.63,.78)
                box('tile',x,x+3.5,4.93,5.3,.76,.85)
    if not m.detail:
        return
    box('yellow',-7,134,1.69,1.71,.94,1.005)
    box('iron',-7,134,1.77,1.84,2.31,2.43)
    vault = [(1.78,3.08),(2.2,3.38),(2.7,3.53),(3.3,3.6),
             (3.9,3.53),(4.45,3.32),(4.92,2.94),(5.2,2.44)]
    lining(m,rail,level,-7,134,vault,'tile')
    box('iron',-7,134,3.03,3.56,3.12,3.63)
    for i in range(70):
        x = -7+2*i
        box('lamp',x+.09,x+1.91,3.16,3.43,3.08,3.13)
        box('steel',x,x+.015,1.8,5.28,0,.003)
        lining(m,rail,level,x,x+.035,[(y,h-.012) for y,h in vault],'steel')
    for x in np.linspace(-7,134,36)[:-1]:
        # Paired leaves, fixed lights and the projecting equipment jamb.
        for v,w,mat in [(0,.16,'steel'),(.95,.06,'iron'),(1.95,.035,'iron'),(2.95,.06,'iron')]:
            box(mat,x+v,x+v+w,1.6,1.82 if v else 1.94,.03,2.33)
        box('steel',x+.95,x+3.01,1.65,1.83,2.16,2.3)
        box('lamp',x+.98,x+2.98,1.8,1.84,2.34,2.38)
    for x in range(3,134,22):
        box('iron',x,x+.13,2.1,4.7,2.55,3.18)
        box('black',x-.01,x+.14,2.16,4.64,2.6,3.13)


def returns(m,axis,z):
    # The stainless returns project onto the landing before the first step.
    for y in [-1.65,0,1.65]:
        axis.box(m,'steel',-.9,0,y-.17,y+.17,z,z+.88)
        if m.detail:
            axis.box(m,'iron',-.9,0,y-.17,y+.17,z+.88,z+.97)
            for i in range(12):
                a,b = np.pi*np.array([i,i+1])/12
                for mat,r,q in [('steel',.01,.44),('iron',.44,.53)]:
                    ring = [(-.9-k*np.sin(t),.44+k*np.cos(t))
                            for k,t in [(r,a),(q,a),(q,b),(r,b)]]
                    m.hexa(mat,[point(axis.at(x,v),z+h) for v in (y-.17,y+.17) for x,h in ring])
