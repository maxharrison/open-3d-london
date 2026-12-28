"""Streets that pass below a railway on a viaduct. Many are mapped as short tunnels, but they lie on the ground, and the
railway crosses them on a bridge."""

import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import rasterio
import shapely as s
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components

from levels import level
from lidar import DSM, DTM
from profiles import PATHS, ROADS
from scenery import features

WAYS = Path("data/build/ways.geojson")
# The longest one, in metres, and how far the track has to lie above the street.
LONGEST, ROOM = 100, 2.5
# One that leads on into another tunnel within this many metres stays a tunnel. So does one below another street that
# lies more than ABOVE metres higher, because the open cut would go through that street.
NEXT, ABOVE = 30, 1.5
# The tag with the ends of such a street and the height of the ground there.
ENDS = "map:under"


def road(tags):
    return (tags.get("highway") or "").removesuffix("_link") in ROADS


def street(tags):
    """Whether this can be such a street. Paths with a floor or a gate are in a station."""
    path = tags.get("highway") in PATHS and tags["highway"] != "steps" and not {"toll", "level"} & set(tags)
    return tags.get("tunnel") == "yes" and level(tags) >= -1 and tags.get("indoor", "no") == "no" and (
        road(tags) or path)


def between(ends, xy):
    """The height of the ground at some points of a street, from those at its ends."""
    away = np.linalg.norm(np.asarray(xy)[:, None] - ends[None, :, :2], axis=2)
    weight = 1 / (away + .1)
    return weight @ ends[:, 2] / weight.sum(axis=1)


def ends_of(tags):
    return np.array([[float(value) for value in end.split(",")] for end in tags[ENDS].split(";")])


class Survey:
    def __init__(self, path):
        with rasterio.open(path) as src:
            self.grid, self.inverse = np.where(abs(src.read(1)) < 1000, src.read(1), np.nan), ~src.transform

    def around(self, point, reach):
        """The cells of a square round a point."""
        col, row = (int(value) for value in self.inverse * tuple(point))
        cells = self.grid[max(row - reach, 0):row + reach + 1, max(col - reach, 0):col + reach + 1]
        return cells[~np.isnan(cells)]


def corners(line):
    return [tuple(xy) for xy in s.get_coordinates(line).round(1).tolist()]


def main():
    layer = json.loads(WAYS.read_text())
    ways = [(props | props.get("other_tags", {}), s.geometry.shape(feature["geometry"]))
            for feature in layer["features"] for props in [feature["properties"]]]
    rails = [line for tags, line in features("rails") if tags.get("tunnel", "no") == "no" and level(tags) >= 0]
    rows = [i for i, (tags, line) in enumerate(ways) if line.geom_type == "LineString" and street(tags)]
    if not rows or not rails:
        return
    bare, first, tracks = Survey(DTM), Survey(DSM), s.STRtree(rails)
    # One street can have several ways, which share their ends.
    _, node = np.unique([corners(ways[i][1])[k] for i in rows for k in (0, -1)], axis=0, return_inverse=True)
    a, b = node.reshape(-1, 2).T
    size = node.max() + 1
    run = connected_components(coo_array((np.ones(len(a)), (a, b)), shape=(size, size)), directed=False)[1][a]
    streets = defaultdict(list)
    for i, name in zip(rows, run):
        streets[name].append(i)
    beyond = {xy for i, (_, line) in enumerate(ways) if i not in set(rows) for xy in corners(line)}
    found = []
    for parts in streets.values():
        whole = s.MultiLineString([ways[i][1] for i in parts])
        crossed = [s.get_coordinates(whole.intersection(rails[k])) for k in tracks.query(whole, predicate="crosses")]
        # It starts and ends where it meets the ways in the open.
        points = {xy for i in parts for xy in corners(ways[i][1])[::len(corners(ways[i][1])) - 1]} & beyond
        ends = [[*xy, float(np.median(ground))] for xy in sorted(points) if len(ground := bare.around(xy, 2))]
        if whole.length > LONGEST or not crossed or len(ends) < 2:
            continue
        crossed = np.concatenate(crossed)
        tops = [np.percentile(cells, 30) if len(cells := first.around(xy, 1)) else np.nan for xy in crossed]
        if np.nanmedian(tops - between(np.array(ends), crossed)) > ROOM:
            found.append((parts, whole, ends))
    open_now = {i for parts, *_ in found for i in parts}
    tunnels = s.STRtree([line for i, (tags, line) in enumerate(ways)
                         if i not in open_now and tags.get("tunnel") == "yes" and road(tags)])
    found = [row for row in found if not len(tunnels.query(row[1], predicate="dwithin", distance=NEXT))]
    # Also a street on a bridge, because the bank at its end can reach far below it.
    others = s.STRtree([line for tags, line in ways if road(tags) and tags.get("tunnel", "no") == "no"])

    def buried(whole, ends):
        places = [xy for k in others.query(whole, predicate="crosses")
                  for xy in s.get_coordinates(whole.intersection(others.geometries[k]))]
        return any(np.median(bare.around(xy, 1)) - between(np.array(ends), [xy])[0] > ABOVE for xy in places)
    found = [row for row in found if not buried(*row[1:])]
    for parts, _, ends in found:
        for i in parts:
            props = layer["features"][i]["properties"]
            tags = {key: value for key, value in props.get("other_tags", {}).items() if key not in ("layer", "tunnel")}
            tags[ENDS] = ";".join(",".join(f"{value:.2f}" for value in end) for end in ends)
            layer["features"][i]["properties"] = {key: value for key, value in props.items()
                                                  if key not in ("layer", "tunnel")} | {"other_tags": tags}
    WAYS.write_text(json.dumps(layer))
    print(f"{len(found)} streets pass below a railway")


if __name__ == "__main__":
    main()
