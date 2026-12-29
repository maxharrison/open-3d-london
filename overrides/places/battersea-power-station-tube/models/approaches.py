"""Test the through service separately from the Kennington loop.

Run with generator-tube on PYTHONPATH, an OSM extract and the Vauxhall tracks.json
as arguments. The output is a test map's lines.js, restricted to the Northern line.
"""
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np
import shapely as s
import lines


def approaches(extract, vauxhall):
    places = Path(__file__).resolve().parents[2]
    files = [places/name/'models/tracks.json' for name in
             ('battersea-power-station-tube','nine-elms-tube','kennington-station',
              'oval-station','stockwell-station')]
    stops = {}
    for file in files+[vauxhall]:
        for stop in json.loads(file.read_text()):
            stop['points'] = np.array(stop['points'])
            stops[stop['station'][0]+str(stop['platform'])] = stop

    tracks = []
    # Keep the Bank branch on 3 and 4. The loop shares both junctions with
    # these through services and is not a second isolated pair of bores.
    for name,groups in [('Northern',['B1 N1 K1','K2 N2 B2','O1 K3','K4 O2']),
                        ('Victoria',['S1 V1','V2 S4'])]:
        net = lines.Network(extract,name)
        for group in groups:
            order = [stops[k] for k in group.split()]
            ways = [next(net.route(a,[b])) for a,b in zip(order,order[1:])]
            tracks.append(lines.Track(net,name,order,ways))

    # The solver samples every two metres. Allow for the gap between samples.
    lines.ABOVE = 4.6
    for _ in range(60):
        if lines.part(tracks):
            break
        for track in tracks:
            track.solve()
    for one,two in combinations(tracks,2):
        paths = [s.LineString(t.plan[t.drawn]) for t in (one,two)]
        for p in s.get_parts(paths[0].intersection(paths[1])):
            if p.is_empty:
                continue
            a,b = [np.interp(path.project(p),lines.lengths(t.plan[t.drawn]),t.height[t.drawn])
                   for path,t in zip(paths,(one,two))]
            print(f'E{p.x:.1f} N{p.y:.1f} rail separation {abs(a-b):.3f} m',file=sys.stderr)
            assert abs(a-b)>=4.4
    return [t.row() for t in tracks if t.line=='Northern']


if __name__=='__main__':
    rows = approaches(Path(sys.argv[1]),Path(sys.argv[2]))
    print('document.currentScript.lines('+json.dumps(rows,separators=(',',':'))+')')
