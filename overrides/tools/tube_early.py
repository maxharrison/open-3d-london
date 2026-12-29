"""Lift halls, tiled arches and platform crossbeams on the early deep lines."""
import numpy as np
from tube import Axis, point, lift_front, spiral_shaft
from tube_link import GRID


def shaft_mesh(m, axis, level, landing, steps):
    spiral_shaft(m,axis,landing-level,steps)
    axis.box(m,'tile',.94,2.96,3.33,3.47,3.2,3.95)
    axis.box(m,'tile',-3.48,3.48,-3.48,3.48,3.88,4)
    for chunks in m.tris.values():
        for t in chunks:
            t[:,:,1] += level


def lift_bank(m, axis, centres, level):
    for x in centres:
        lift_front(m,Axis(axis.at(x,-.12),axis.u),level)
    if m.detail:
        for x in np.arange(min(centres)-1,max(centres)+1,1.9):
            axis.box(m,'lamp',x,x+.14,-4.6,-.55,level+3.09,level+3.17)


def arch(m, axis, x, w, z):
    angles = np.linspace(0,np.pi,29 if m.detail else 9)
    for a,b in zip(angles,angles[1:]):
        def at(t,r,y):
            return point(axis.at(x+r*np.cos(t),y),z+r*np.sin(t))
        p,q,u,v = at(a,w,-.24),at(b,w,-.24),at(b,w+.21,-.24),at(a,w+.21,-.24)
        m.add('wood',[[p,u,q],[p,v,u],[p,q,u],[p,u,v]])
        m.add('iron',[at(0,0,-.17),at(a,w,-.17),at(b,w,-.17)])
    if m.detail:
        for d in np.linspace(-.92,.92,7):
            axis.box(m,'tile',x+w*d-.035,x+w*d+.035,-.21,-.18,z,z+w*np.sqrt(1-d*d))
        axis.box(m,'tile',x-w,x+w,-.23,-.18,z+.18,z+.26)


def oxblood(m, axis, length, bays, level, height, upper=False):
    box = lambda mat,a,b,y,v,z,h: axis.box(m,mat,a,b,y,v,level+z,level+h)
    box('blue',0,length,-.13,0,3.2,8.2)
    box('iron',0,length,-.23,-.13,7.53,8.03)
    box('blue',-.08,length+.08,-.33,0,8.04,8.27)
    start = 0
    for x,w in bays:
        box('blue',start,x-w,-.14,-.095,0,3.21)
        box('iron',x-w,x+w,-.24,0,3.2,4.07)
        arch(m,axis,x,w,level+4.08)
        for d in (-1,1):
            u = x+d*(w+.16)
            box('blue',u-.16,u+.16,-.3,-.1,0,4.09)
            box('tile',u-.22,u+.22,-.34,-.12,3.13,3.28)
        start = x+w
    box('blue',start,length,-.14,-.095,0,3.21)
    if m.detail:
        if len(bays)==2:
            mid = length/2
            box('iron',mid-.78,mid+.78,-.22,-.14,0,3.16)
            for d in (-1,1):
                u = mid+d*2.15
                box('wood',u-.55,u+.55,-.23,-.14,.68,2.29)
                box('steel',u-.46,u+.46,-.24,-.23,.77,2.2)
            box('tile',mid-2.74,mid+2.74,-.26,-.15,3.25,3.85)
        for z in np.arange(4.18,7.5,.31):
            box('wood',0,length,-.146,-.134,z,z+.016)
        for x in np.arange(1.2,length-1,2.3):
            if all(abs(x-c)>w+.75 for c,w in bays):
                box('iron',x-.5,x+.5,-.18,-.16,4.95,6.9)
                box('blue',x-.64,x+.64,-.26,-.14,4.78,4.98)
                box('steel',x-.48,x+.48,-.2,-.18,6.12,6.17)
        if upper:
            for z in np.linspace(8.7,height-3.45,4):
                for x in np.linspace(1.28,length-1.28,8):
                    box('iron',x-.59,x+.59,-.1,.04,z,z+2.22)
                    box('tile',x-.65,x+.65,-.17,.03,z-.1,z+.03)
                    box('steel',x-.55,x+.55,-.12,-.1,z+1.38,z+1.46)


def period_platform(m,r,colour):
    # Overlap the invert at each cap so float rounding leaves no slit.
    for x in (-32,159):
        r.box(m,'iron',x-.015,x+.015,-1.99,1.99,r.z-1.61,r.z-1.349)
    if not m.detail:
        return
    for x in np.arange(-3,134,13):
        for a,b in zip(np.linspace(.16,2.95,19),np.linspace(.16,2.95,19)[1:]):
            def at(t,h):
                return point(r.at(x,1.65-3.54*np.cos(t)),r.z+h)
            if np.sin(a)>.62 and np.sin(b)>.62:
                p,q,u,v = at(a,3.17),at(b,3.17),at(b,1.05+3.5*np.sin(b)),at(a,1.05+3.5*np.sin(a))
                m.add(colour,[[p,q,u],[p,u,v],[u,q,p],[v,u,p]])
        r.box(m,colour,x-.09,x+.09,-1.15,4.45,r.z+3.05,r.z+3.19)
        r.box(m,'lamp',x-.3,x+.3,1.35,1.58,r.z+2.89,r.z+3.04)
    for a,b in [(-7,r.door-1.6),(r.door+1.6,134)]:
        r.box(m,colour,a,b,5.13,5.24,r.z+2.32,r.z+2.47)
        r.box(m,'iron',a,b,5.12,5.24,r.z+.02,r.z+.38)
