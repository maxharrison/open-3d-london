"""Walk strips 1.2 m wide over the triangles exported by station.py."""
import json
from pathlib import Path
import struct

import numpy as np
import shapely as s


def read(name):
    data = Path(name).read_bytes()
    n = struct.unpack_from('<I',data,12)[0]
    doc = json.loads(data[20:20+n])
    def array(i, dtype):
        v = doc['bufferViews'][doc['accessors'][i]['bufferView']]
        return np.frombuffer(data,dtype,v['byteLength']//np.dtype(dtype).itemsize,28+n+v.get('byteOffset',0))
    for p in doc['meshes'][0]['primitives']:
        vertices = array(p['attributes']['POSITION'],'<f4').reshape(-1,3)
        colour = doc['materials'][p['material']]['pbrMetallicRoughness']['baseColorFactor']
        yield vertices[array(p['indices'],'<u2')].reshape(-1,3,3),colour[:3]


def check_openings(folder):
    """Cover the entire cut with upward floor and step faces at or below street."""
    features = json.loads((folder.parent/'models.geojson').read_text())['features']
    cuts = [(f['properties']['level'],ring) for f in features for ring in f['properties'].get('opens',[])]
    for key in ('file','far'):
        floors = []
        for f in features:
            p = f['properties']
            t = np.vstack([a for a,c in read(folder.parent/p[key])]).astype(float)
            t = t[:,:,[0,2,1]]*[1,-1,1]+[*f['geometry']['coordinates'],p['level']]
            a,b,c = t.transpose(1,0,2)
            n = np.cross(b-a,c-a)
            t = t[n[:,2]>.7*np.linalg.norm(n,axis=1)]
            floors.append(t)
        floors = np.vstack(floors)
        lo,hi = floors.min(1),floors.max(1)
        for level,ring in cuts:
            cut = s.Polygon([p[:2] for p in ring])
            x,y,u,v = cut.bounds
            z = max([level]+[p[2] for p in ring if len(p)==3 and p[2] is not None])+.002
            near = floors[(lo[:,0]<u)&(hi[:,0]>x)&(lo[:,1]<v)&(hi[:,1]>y)&(lo[:,2]<=z)]
            # Clip sloping faces at street level, including ramps starting above it.
            flat = near[:,:,2].max(1)<=z
            faces = list(s.polygons(near[flat,:,:2]))
            for tri in near[~flat]:
                outline = []
                for a,b in zip(tri,np.roll(tri,-1,axis=0)):
                    if a[2]<=z:
                        outline.append(a[:2])
                    if (a[2]<=z)!=(b[2]<=z):
                        outline.append((a+(b-a)*(z-a[2])/(b[2]-a[2]))[:2])
                faces.append(s.Polygon(outline))
            # The GLB and grid coordinates are each rounded to millimetres.
            gap = cut.difference(s.union_all(faces).buffer(.002))
            assert gap.is_empty,(folder,key,'uncovered opening',gap.bounds,gap.area)
    print(f'{len(cuts)} ground openings covered in both exports')


def check_walk(folder, paths, names=("station","platform"), offsets=None):
    check_openings(folder)
    t = np.vstack([v + [0,(offsets or {}).get(name,0),0] for name in names for v,c in read(folder / (name+'-far.glb'))]).astype(float)
    t = t[:,:,[0,2,1]]*[1,-1,1]
    a,b,c = t.transpose(1,0,2)
    n = np.cross(b-a,c-a)
    vertical = abs(n[:,2])<.001*np.linalg.norm(n,axis=1)
    low, high = t[:,:,:2].min(1), t[:,:,:2].max(1)
    worst, clearance, count = 0, 100, 0
    for path in paths:
        for u,v in zip(np.array(path),np.array(path[1:])):
            d = v-u
            size = np.linalg.norm(d[:2])
            across = np.array([-d[1],d[0]])/size
            # Exclude distant parts of large stations once per route segment.
            near = np.flatnonzero(((low<=np.maximum(u[:2],v[:2])+.61)&
                                   (high>=np.minimum(u[:2],v[:2])-.61)).all(1))
            lo,hi = low[near],high[near]
            for offset in np.linspace(-.6,.6,7):
                last = u[2]
                for x,y,h in np.linspace(u,v,int(size/.075)+2):
                    p = np.array([x,y])+offset*across
                    ids = near[((lo<=p+.001)&(hi>=p-.001)).all(1)]
                    hits = []
                    for j in ids:
                        if vertical[j]:
                            if abs(n[j,:2]@(p-a[j,:2]))<.04*np.linalg.norm(n[j,:2]):
                                # Clip to this point along the wall. A lintel triangle can
                                # extend below head height on the far side of a jamb.
                                axis = np.argmax(high[j]-low[j])
                                heights = []
                                for u0,u1 in zip(t[j],np.roll(t[j],-1,axis=0)):
                                    run = u1[axis]-u0[axis]
                                    if run and 0 <= (f := (p[axis]-u0[axis])/run) <= 1:
                                        heights.append(u0[2]+f*(u1[2]-u0[2]))
                                if heights:
                                    assert max(heights)<h+.2 or min(heights)>h+2.2,(p,h,'wall',t[j])
                            continue
                        q = t[j,:,:2]-p
                        cross = q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)
                        if cross.min()>=-.006 or cross.max()<=.006:
                            hits.append((a[j,2]-n[j,:2]@(p-a[j,:2])/n[j,2],n[j,2]))
                    floor = max((z for z,nz in hits if nz>0 and z<h+.201),default=-999)
                    assert abs(floor-h)<.201 and abs(floor-last)<.201,(p,h,floor,last)
                    clearance = min(clearance,min((z-floor for z,nz in hits if nz<0 and z>floor+.05),default=100))
                    assert clearance>=2.2,(p,h,hits)
                    worst = max(worst,abs(floor-last))
                    last = floor
                    count += 1
    print(f'{count} samples, max rise {worst:.3f} m, min clearance {clearance:.3f} m')
