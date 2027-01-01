"""Write the course of trains in the open to surface.js, as a trial. TRAINS.md has the plan for all the others.

Each route in OSM whose name begins with one of the given texts becomes a row, if it has no tunnel but short
ones below a road. The train runs at the height of the rails in the finished tiles. Run it after tracks.py."""

import argparse
import json

import numpy as np
import shapely as s

from cells import ORIGIN, OUT, index
from lines import corners, lengths
from names import read
from services import drawn, routes

# The longest stretch below a road, in metres. Longer ones need a tunnel to look at, and trains that the tunnel fits.
SHORT = 150
# The top of the rails above the points of a track, metres between two points of the course, and how far from it the rails
# can lie.
RAIL, STEP, NEAR = .15, 1, .6


def course(ways):
    """The points of a route from its ways in the order of travel, or None where two of them do not meet."""
    points = None
    for k, way in enumerate(ways):
        if points is None:
            # The first way begins where the second one does not touch it.
            after = ways[k + 1] if len(ways) > 1 else way
            points = way if min(np.abs(after[[0, -1]] - way[-1]).sum(axis=1)) < .1 else way[::-1]
            continue
        ends = np.abs(way[[0, -1]] - points[-1]).sum(axis=1)
        if ends.min() > .1:
            return None
        points = np.concatenate((points, (way if ends[0] < ends[1] else way[::-1])[1:]))
    return points


def main(extract, names, every, long):
    about = index(True)
    ways = {tags["osm_id"]: (tags, s.get_coordinates(line).round(2))
            for tags, line in read(extract, "lines", "railway IN ('rail', 'light_rail', 'subway')")}
    stops = {tags["osm_id"]: (tags.get("name"), point) for tags, point in read(extract, "points", "name IS NOT NULL")}
    rails = s.STRtree(s.linestrings([pair for track in drawn() for pair in np.stack((track[:-1], track[1:]), axis=1)]))
    rows = []
    for _, name, own_stops, own in routes(extract):
        if not name.startswith(tuple(names)):
            continue
        own = [ways[way] for way in own if way in ways]
        hidden = max([lengths(xy)[-1] for tags, xy in own if tags.get("tunnel", "no") != "no"], default=0)
        points = course([xy for _, xy in own])
        if hidden > SHORT or points is None:
            print(f"{name}: left out, " + (f"a tunnel of {hidden:.0f} m" if hidden > SHORT else "its ways do not meet"))
            continue
        line = s.LineString(points)
        flat = s.get_coordinates(s.segmentize(line, STEP))
        which, near = rails.query(s.points(flat), predicate="dwithin", distance=NEAR)
        height = np.full(len(flat), np.nan)
        # Where tracks cross on two levels, keep to the one before.
        for k in range(len(flat)):
            found = rails.geometries[near[which == k]]
            if len(found):
                ends = s.get_coordinates(found, include_z=True).reshape(-1, 2, 3)
                share = np.clip(s.line_locate_point(found, s.points(flat[k])) / np.maximum(s.length(found), .01), 0, 1)
                z = ends[:, 0, 2] + share * (ends[:, 1, 2] - ends[:, 0, 2])
                known = height[:k][np.isfinite(height[:k])]
                height[k] = z[abs(z - known[-1]).argmin()] if len(known) else z[s.distance(found, s.points(flat[k])).argmin()]
        lost = np.isnan(height)
        height = np.interp(np.arange(len(flat)), np.flatnonzero(~lost), height[~lost]) + RAIL
        shape = np.column_stack((flat[:, 0] - ORIGIN[0], height, ORIGIN[1] - flat[:, 1]))
        along = lengths(shape)
        used = corners(shape, along, set())
        measure = lengths(shape[used])
        calls = []
        for stop in own_stops:
            if stop in stops:
                at = float(np.interp(line.project(stops[stop][1]), lengths(flat), np.interp(along, along[used], measure)))
                # The train has to fit on the track where a line ends.
                calls.append([stops[stop][0].split(" Platform")[0], round(min(max(at, long / 2 + 2), measure[-1] - long / 2 - 2), 2), 0])
        slope = abs(np.diff(height[::10])) / 10
        print(f"{name}: {measure[-1]:.0f} m, {len(used)} points, {len(calls)} stops, {lost.sum()} m without rails, steepest {slope.max():.1%}")
        rows.append([name.split(":")[0], name.split("→")[-1].strip(), shape[used].round(2).ravel().tolist(), [], calls, every])
    about["surface"] = True
    (OUT / "surface.js").write_text(f"document.currentScript.surface({json.dumps(rows, separators=(',', ':'))})\n")
    (OUT / "index.js").write_text(f"showMap({json.dumps(about, separators=(',', ':'))})\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="+", help="how the names of the routes begin, such as 'DLR: Beckton'")
    parser.add_argument("--extract", default="data/raw/london.osm.pbf")
    parser.add_argument("--every", type=int, default=300, help="seconds between two trains")
    parser.add_argument("--long", type=float, default=86.4, help="the length of a train in metres")
    options = parser.parse_args()
    main(options.extract, options.names, options.every, options.long)
