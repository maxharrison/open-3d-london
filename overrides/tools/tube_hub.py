"""Platform boxes, poster fields and capped rail ends for the interchanges."""
import numpy as np
import shapely as s

from tube import Axis, lining, point, side_platform


def posters(m, a, z, x0, x1, y):
    if not m.detail:
        return
    for i,x in enumerate(np.arange(x0+.3,x1-1.5,2.15)):
        mat = ('blue','tile','wood','steel','tile')[i%5]
        a.box(m,mat,x+.055,x+1.245,y-.025,y,z+.565,z+2.195)


def deep(m,a,z,gaps):
    side_platform(m,a,z,gaps)
    for start,end in zip([-7]+[b for _,b in gaps],[b for b,_ in gaps]+[134]):
        posters(m,a,z,start,end,5.181)


def mouth(m,a,z,x,side,left,right,high):
    """An outward-facing approach. Local y is positive to the left."""
    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    cap = x+25*side
    lining(m,a,z,min(x,cap),max(x,cap),bore,'iron')
    centre = point(a.at(cap,0),z)
    for p,q in zip(bore,bore[1:]+bore[:1]):
        u,v = [point(a.at(cap,y),z+h) for y,h in (p,q)]
        m.add('cap',[centre,u,v] if side>0 else [centre,v,u])
    face = s.box(left,-1.35,right,high).difference(s.Polygon(bore))
    for tri in s.get_parts(s.constrained_delaunay_triangles(face)):
        ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
        m.add('tile',[point(a.at(x,y),z+h) for y,h in (ring if side<0 else ring[::-1])])


def road(m,a,z,length,left,right,high):
    for d in (-1,1):
        mouth(m,a,z,d*length,d,left,right,high)
        a.box(m,'steel',-length-25,length+25,d*.75-.034,d*.75+.034,z-1.16,z-.98)
    a.box(m,'iron',-length-25,length+25,-1.91,1.91,z-1.52,z-1.35)
    if m.detail:
        for x in np.arange(-length,length,.84):
            a.box(m,'wood',x,x+.19,-1.24,1.24,z-1.35,z-1.16)


def edge(m,a,z,length):
    if m.detail:
        for y,v,mat in [(1.55,1.7,'tile'),(1.96,2.07,'yellow'),(2.07,2.51,'steel')]:
            a.box(m,mat,-length,length,y,v,z,z+.012)
        for x in np.arange(-length,length-1,1.25):
            a.box(m,'iron',x,x+.012,2.51,4.95,z,z+.006)


def track(station,origin,level,line,number,direction,a,z,half,doors):
    def pos(x):
        return [*(a.at(x,0)+origin).round(3),round(level+z-.98,3)]
    return dict(station=station,line=line,platform=number,direction=direction,
                points=[pos(x) for x in (-half-25,-half,half,half+25)],stop=pos(0),doors=doors)


def frontage(m,building):
    """Leave a six-metre opening in the mapped front edge."""
    a,z,roof,door,ring = building
    m.prism('tile',ring,z+5.3,roof,'steel')
    for i,(u,v) in enumerate(zip(ring,ring[1:]+ring[:1])):
        face = Axis(u,np.subtract(v,u))
        length = np.linalg.norm(np.subtract(v,u))
        x = (a.o-face.o)@face.u
        for start,end in ([(0,x-3),(x+3,length)] if i==door else [(0,length)]):
            face.box(m,'tile',start,end,-.04,.12,z-1.2,z+5.3)
            if m.detail and end-start>1:
                face.box(m,'iron',start+.3,end-.3,-.09,0,z+.36,z+4.7)
        if not m.detail:
            continue
        for h in np.arange(z+5.8,roof-2.1,3.55):
            face.box(m,'iron',0,length,-.08,0,h,h+2.08)
            for k in np.arange(.15,length,2.6):
                face.box(m,'tile',k-.13,k+.13,-.19,0,h-.13,h+2.28)
    a.box(m,'blue',-.55,.12,-3.38,3.38,z+4.82,z+5.35)
    a.box(m,'iron',-.65,.15,-3.45,3.45,z+5.35,z+5.48)


def threshold(m,a,z,run,bottom):
    a.box(m,'steel',-.32,3,-3,3,z-.45,z)
    a.stairs(m,3,run,2.55,z,bottom,round((z-bottom)/.17),True)
    for y in (-2.65,2.65):
        a.box(m,'tile',0,run,y-.1,y+.1,z-.45,z+4.9,z-bottom)
    a.box(m,'tile',0,run,-2.75,2.75,z+4.9,z+5.04,z-bottom)
    a.box(m,'tile',run,run+.13,-2.75,2.75,bottom+3.2,bottom+4.91)
    if m.detail:
        for x in np.arange(.15,run-.6,1.2):
            h = z+4.69-x*(z-bottom)/run
            a.box(m,'lamp',x,x+.2,-2.49,2.49,h,h+.09)
        for y in (-2.51,2.51):
            a.box(m,'blue',0,run,y-.03,y+.03,z+1.9,z+2.04,z-bottom)


def concourse(m,z,paths,portals):
    """Corridors end at transverse mouths. Keep the adjacent stair wells free."""
    from tube_large import hall
    plan = s.union_all([s.LineString(path).buffer(w,cap_style='flat' if w<3 else 'square',join_style='bevel') for path,w in paths])
    holes = []
    for a,w in portals:
        holes.append(a.opening(0,w))
        plan = plan.difference(s.Polygon([*a.opening(0,w),*a.opening(-5,w)[::-1]]))
    plan = plan.simplify(.001)
    assert plan.geom_type=='Polygon'
    hall(m,Axis((0,0),(1,0)),plan,z,holes,[])
    if m.detail:
        for path,w in paths:
            for p,q in zip(path,path[1:]):
                a = Axis(p,np.subtract(q,p))
                for x in np.arange(.4,np.linalg.norm(np.subtract(q,p))-1.5,3):
                    a.box(m,'lamp',x,x+1.4,-.17,.17,z+3.07,z+3.17)


def gallery(m,a,z,start,end,links,w,door=1.5):
    from tube_large import hall
    plan = s.union_all([s.box(start,-2.55,end,2.55)]+[s.box(x-door,-w,x+door,w) for x in links])
    holes = [[(x-door,y),(x+door,y)] for x in links for y in (-w,w)]
    holes.append([(start,-2.55),(start,2.55)])
    if door==2:
        holes.append([(end,-2.55),(end,2.55)])
    hall(m,a,plan,z,holes,[(x,-.18,x+1.8,.18) for x in np.arange(start+.4,end-2,3)])


def tube_pair(m,a,z,links):
    for d in (1,-1):
        rail = Axis(a.at(-63.5*d,-9*d),d*a.u)
        gaps = sorted((63.5+x*d-1.5,63.5+x*d+1.5) for x in links)
        deep(m,rail,z,gaps)


def write_station(root,tracks,parts):
    import json
    from tube import Tube
    (root/'tracks.json').write_text(json.dumps(list(tracks),indent=2)+'\n')
    for name,build,colours in parts:
        for detail in (True,False):
            m = Tube(colours,detail,0)
            build(m)
            m.save(root/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})


def elizabeth(m,a,doors,E):
    def box(mat,x,u,y,v,z,h):
        a.box(m,mat,x,u,y,v,E+z,E+h)
    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    curve = [(3.35+4.65*np.sin(t),.82+3.65*np.cos(t)) for t in np.linspace(0,np.pi/2,19 if m.detail else 6)]
    arch = [(-2,-1.35),(-2,4.47),*curve]
    end = s.Polygon([*arch,(8,-1.35)]).difference(s.Polygon(bore))
    for x,t in [(0,-25),(216,241)]:
        lining(m,a,E,*sorted((x,t)),bore,'iron')
        for tri in s.get_parts(s.constrained_delaunay_triangles(end)):
            ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            m.add('steel',[point(a.at(x,y),E+h) for y,h in (ring if x==0 else ring[::-1])])
        for u,v in zip(bore,bore[1:]+bore[:1]):
            p,q = [point(a.at(t,y),E+h) for y,h in (u,v)]
            m.add('cap',[point(a.at(t,0),E),q,p] if t<0 else [point(a.at(t,0),E),p,q])
    box('iron',-25,241,-2,2,-1.56,-1.35)
    box('iron',0,216,2,8,-1.56,-1.35)
    box('stone',0,216,1.55,8,-1.35,0)
    for y in (-.75,.75):
        box('steel',-25,241,y-.035,y+.035,-1.16,-.98)
    box('clear' if m.detail else 'steel',0,216,1.65,1.7,0,2.55)
    box('iron',0,216,1.61,1.88,2.54,4.47)
    box('iron',0,216,1.62,1.82,0,.18)
    # The arch flattens above each side opening.
    for u,v in zip([0]+[x+2 for x in doors],[x-2 for x in doors]+[216]):
        lining(m,a,E,u,v,arch,'tile')
        box('tile',u,v,7.99,8.1,0,.83)
        box('iron',u,v,7.92,8,0,.16)
        if m.detail:
            for x in np.arange(u+.4,v,1.25):
                lining(m,a,E,x,min(v,x+.019),[(y-.012,h-.012) for y,h in curve],'steel')
            for y,h in curve[2::3]:
                box('steel',u,v,y-.025,y,h-.016,h+.005)
    flat = [*arch[:3],(8,4.47),(8,3.2)]
    cheek = s.Polygon([*flat[2:],(8,.82),*curve[::-1]]).buffer(0)
    for x in doors:
        lining(m,a,E,x-2,x+2,flat,'tile')
        for u in (x-2,x+2):
            for tri in s.get_parts(s.constrained_delaunay_triangles(cheek)):
                ring = np.array(tri.exterior.coords)[:3]
                pts = [point(a.at(u,y),E+h) for y,h in ring]
                m.add('tile',[pts,pts[::-1]])
        box('steel',x-2,x+2,7.92,8.08,-.15,-.002)
        box('tile',x-2,x+2,7.92,8.08,3.202,3.31)
    if not m.detail:
        return
    box('iron',0,216,-2,-1.95,-1.35,3.1)
    box('lamp',0,216,1.9,2.84,4.22,4.36)
    box('steel',0,216,1.7,1.91,2.64,2.78)
    box('blue',0,216,1.7,1.74,1.15,1.19)
    for x in np.arange(0,216,1.5):
        box('iron',x,x+.07,1.62,1.8,.15,2.56)
        box('steel',x,x+.016,1.82,7.96,0,.004)
    for x in np.arange(0,216,6):
        box('iron',x,x+.2,1.6,1.91,0,2.65)
        box('lamp',x+.2,x+2.95,1.81,1.9,2.35,2.45)
    for y in np.arange(2,8,1.5):
        box('steel',0,216,y,y+.015,0,.005)
