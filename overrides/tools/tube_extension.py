"""Cut-and-cover island stations of the Northern line extension."""
import json
import numpy as np
import shapely as s
from tube import Axis, Tube, PLATFORM, point, surface, tunnel_caps, lining
from tube_link import GRID

PALETTE = PLATFORM | dict(tile=0xD9D8D2, steel=0x999B9B, iron=0x28292A, wood=0x626367,
                          blue=0x354657, yellow=0xF1D235)


class Island:
    def __init__(self, root, name, origin, direction, level, platform, span, gauge, height):
        self.root,self.name,self.level,self.p = root,name,level,platform
        self.grid = Axis(origin,direction)
        self.span,self.gauge,self.height = span,gauge,height
        self.end = span+25
        self.edge = gauge-1.55
        self.width = gauge+2.32
        self.exits,self.cuts,self.wells = [],[],[]

    def tracks(self):
        for i,d in enumerate((1,-1)):
            def pos(x):
                return [*self.grid.at(x,d*self.gauge).round(3),round(self.p-.98,2)]
            yield dict(station=self.name,line='Northern',branch='Charing Cross',platform=i+1,
                       direction='northbound' if d==1 else 'southbound',doors='right',
                       stop=pos(0),points=[pos(x*d) for x in (-self.end,-self.span,self.span,self.end)],
                       estimates=['rail offset','train midpoint','tunnel ends'])

    def build(self,parts,colours):
        (self.root/'tracks.json').write_text(json.dumps(list(self.tracks()),indent=2)+'\n')
        for name,draw in parts.items():
            for detail in (True,False):
                m = Tube(PALETTE | colours(name),detail,self.p)
                draw(m)
                a,b = self.grid.u
                for chunks in m.tris.values():
                    for tri in chunks:
                        x,z = tri[:,:,0].copy(),tri[:,:,2].copy()
                        tri[:,:,0],tri[:,:,2] = a*x+b*z,a*z-b*x
                        tri[:,:,1] -= self.level
                m.save(self.root/(name+('' if detail else '-far')+'.glb'),asset_extras={'underground':True})

    def bores(self,m):
        p,t,end = self.p,self.span,self.end
        bore = [(-1.91,-1.35),*[(-1.91*np.cos(a),.48+1.91*np.sin(a))
                for a in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
        face = s.box(-self.width,-1.35,self.width,self.height)
        for d in (-1,1):
            y = d*self.gauge
            e = Axis((0,y),(1,0))
            tunnel_caps(m,e,p,bore,(-end,end))
            for a,b in [(-end,-t),(t,end)]:
                lining(m,e,p,a,b,bore,'iron')
            face = face.difference(s.Polygon([(k+y,h) for k,h in bore]))
            e.box(m,'iron',-end-.015,end+.015,-2,2,p-1.57,p-1.35)
            for v in (-.75,.75):
                e.box(m,'steel',-end,end,v-.039,v+.039,p-1.16,p-.98)
            if m.detail:
                for v in (0,d*1.2):
                    e.box(m,'steel',-end,end,v-.063,v+.063,p-1.02,p-.91)
                    for x in np.arange(-end,end-.2,3.2):
                        e.box(m,'tile',x,x+.14,v-.075,v+.075,p-1.22,p-1.02)
                for x in np.arange(-end,end-.2,.8):
                    e.box(m,'wood',x,x+.19,-1.32,1.32,p-1.35,p-1.17)
        for tri in s.get_parts(s.constrained_delaunay_triangles(face)):
            ring = list(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            for x in (-t,t):
                m.add('steel',[point((x,y),p+h) for y,h in (ring if x<0 else ring[::-1])])

    def platform(self,m,posters=True,strip='wood'):
        p,t,w,e,h = self.p,self.span,self.width,self.edge,self.height
        box = lambda mat,a,b,c,d,z,k: GRID.box(m,mat,a,b,c,d,p+z,p+k)
        box('iron',-t-.02,t+.02,-w-.02,w+.02,-1.62,-1.35)
        box('tile',-t,t,-e,e,-1.35,0)
        roof = s.box(-t,-w,t,w).difference(s.union_all(self.wells))
        surface(m,roof,p+h,'steel',True)
        for d in (-1,1):
            def band(mat,a,b,u,v,z,k):
                box(mat,a,b,*sorted((d*u,d*v)),z,k)
            band('tile',-t,t,w,w+.15,-1.38,h+.08)
            if not m.detail:
                continue
            band('iron',-t,t,w-.12,w,.04,2.98)
            band('iron',-t,t,e-.88,e-.31,0,.011)
            band('yellow',-t,t,e-.31,e-.22,0,.014)
            band('steel',-t,t,e-.08,e,0,.01)
            for y in np.arange(.35,.87,.084):
                band(strip,-t,t,e-y,e-y+.026,.01,.018)
            for x in np.arange(-t+.5,t-3.6,3.65) if posters else ():
                band('wood',x,x+3.4,w-.14,w-.11,.3,2.36)
                band('blue' if x%3>1.5 else 'steel',x+.07,x+3.33,w-.16,w-.14,.36,2.3)
            for x in np.arange(-t,t-.6,.84):
                band('iron',x,x+.105,e+.02,w-.08,h-.43,h)
            for x in np.arange(-t,t-2,2.4):
                band('lamp',x,x+2.29,e-1.48,e-1.24,h-.68,h-.58)
                band('steel',x,x+.014,e-2.42,e-.88,0,.004)
            band('iron',-t,t,e-1.54,e-1.19,h-.57,h-.38)


def bank(m,e,length,width,top,bottom,count):
    """Parallel escalators, with the same clear lanes in the sloping solid."""
    drop = top-bottom
    e.stairs(m,0,length,width,top,bottom,int(np.ceil(drop/.16)))
    for y in np.linspace(-width+.1,width-.1,count+1):
        e.box(m,'steel',0,length,y-.1,y+.1,top-.24,top+.91,drop)
        e.box(m,'iron',0,length,y-.095,y+.095,top+.91,top+1,drop)
        if m.detail:
            e.box(m,'lamp',0,length,y-.107,y+.107,top+.21,top+.25,drop)
            for x,z in [(0,top),(length,bottom)]:
                e.box(m,'steel',x-.32,x+.32,y-.1,y+.1,z,z+.77)
                e.box(m,'iron',x-.28,x+.28,y-.105,y+.105,z+.77,z+.86)
    for x,z in [(0,top),(length,bottom)]:
        e.box(m,'iron',x-.03,x+.03,-width,width,z-.18,z)


def barrier(m,axis,z,lanes):
    for x in lanes:
        axis.box(m,'steel',x-.14,x+.14,-.84,.84,z,z+.94)
        axis.box(m,'iron',x-.15,x+.15,-.86,.86,z+.94,z+1.03)
        if m.detail:
            axis.box(m,'lamp',x-.08,x+.08,-.77,-.61,z+1.03,z+1.05)


def bench(m,x,y,z):
    for u in range(4):
        a = x+.62*u
        GRID.box(m,'steel',a,a+.58,y-.35,y+.35,z+.41,z+.5)
        GRID.box(m,'iron',a,a+.035,y-.34,y+.34,z+.4,z+.69)
    for u in (.32,2.1):
        GRID.box(m,'iron',x+u,x+u+.12,y-.28,y+.28,z,z+.41)
