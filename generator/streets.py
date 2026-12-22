"""Build street surfaces in British National Grid metres and paint the static map."""

import json
import sys
from collections import Counter, defaultdict

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import rasterize
from scipy.ndimage import distance_transform_edt
from shapely import get_parts, to_geojson, union_all
from shapely.geometry import LineString, MultiPoint, Point, Polygon, shape
from shapely.ops import substring

from tiles import build_tiles
from profiles import kerb_samples, road_profiles
from scenery import cover, features

ROADS = {"trunk": 12, "primary": 11, "secondary": 10, "tertiary": 8.5,
         "unclassified": 7, "residential": 7, "living_street": 6, "service": 4.5, "busway": 7}
PATHS = {"pedestrian": 6, "footway": 2.2, "path": 2, "steps": 2.5, "cycleway": 2}
# Paint order keeps pavements under intersections and crossings over the road.
COLOURS = {"river": (74, 109, 115),
           "garden": (108, 130, 73), "construction": (165, 135, 99), "plaza": (185, 174, 156),
           "grass": (105, 136, 66), "scrub": (67, 94, 47), "flowerbed": (122, 93, 56),
           "sand": (193, 172, 130), "gravel": (159, 147, 127), "lake": (63, 102, 105),
           "pavement": (173, 166, 151), "asphalt_path": (113, 108, 100), "steps": (149, 142, 130),
           "setts": (144, 138, 126), "cobbles": (128, 122, 111), "fountain": (90, 143, 148),
           "road": (74, 73, 72), "paved_road": (153, 144, 133), "sett_road": (130, 123, 113), "cycleway": (90, 89, 85),
           "paved_cycleway": (157, 150, 138), "marking": (221, 218, 204), "crossing": (230, 228, 213)}


class Network:
    """What the street build collects from the OSM layers for painting and tiling."""

    def __init__(self, vertices, replacement=None):
        # Ways through each vertex, to find dead ends.
        self.vertices = vertices
        # Explicit local surfaces that replace the inferred layout within their footprint.
        self.replacement = replacement
        self.layers = {kind: [] for kind in COLOURS}
        self.carriageways = []
        self.bridges = {}
        self.bridge_islands = defaultdict(list)
        self.roads = []
        self.sidewalks = []
        self.borders = []
        self.constraints = {"islands": [], "crossings": [], "lowered": [], "junctions": []}


def metres(value, default):
    value = (value or "").removesuffix("m").strip()
    return float(value) if value.replace(".", "", 1).isdigit() and float(value) > 0 else default


def side_tag(tags, key, side, default=None):
    return tags.get(f"{key}:{side}", tags.get(f"{key}:both", tags.get(key, default)))


def material(kind, tags):
    surface = tags.get("surface")
    if surface in ("sett", "cobblestone", "unhewn_cobblestone"):
        if kind == "road":
            return "sett_road"
        if kind == "pavement":
            return "setts" if surface == "sett" else "cobbles"
    if kind == "pavement" and surface in ("gravel", "fine_gravel", "compacted"):
        return "gravel"
    if kind == "pavement" and surface == "asphalt":
        return "asphalt_path"
    if kind in ("cycleway", "road") and surface in ("paving_stones", "sett", "tiles", "concrete:plates"):
        return "paved_" + kind
    return kind


def street(tags, xy, normal, left, right, distance, clear, neighbours):
    """Yield (kind, polygon) surfaces for one road profile from profiles.road_profiles.
    neighbours are kerb_samples of lines a pavement can extend to."""
    road = tags["highway"].removesuffix("_link")
    lanes = metres(tags.get("lanes"), 0)
    one_way = tags.get("oneway") in ("yes", "-1")

    def ribbon(a, b, part=slice(None)):
        first = (xy + normal * a[:, None])[part]
        last = (xy + normal * b[:, None])[part]
        return Polygon(np.vstack((first, last[::-1]))).buffer(0).simplify(.025)

    centre = xy + normal * ((left - right) / 2)[:, None]
    yield material("road", tags), ribbon(-right, left)
    for side, sign in (("left", 1), ("right", -1)):
        # Positive offsets follow the left side of the directed OSM way.
        edge = left if sign == 1 else right
        cycle = side_tag(tags, "cycleway", side)
        if cycle in ("lane", "track", "opposite_lane", "opposite_track"):
            bike = metres(tags.get(f"cycleway:{side}:width"), 1.8)
            if cycle.endswith("track"):
                edge = edge + bike
            else:
                divider = sign * (edge - bike)
                for a, b in runs(clear):
                    curve = xy[a:b] + normal[a:b] * divider[a:b, None]
                    yield "marking", LineString(curve).buffer(.07, cap_style="flat")
            yield "cycleway", ribbon(sign * (edge - bike), sign * edge)
        walk = side_tag(tags, "sidewalk", side)
        if walk in ("yes", "both", side):
            sw = metres(tags.get(f"sidewalk:{side}:width"), 3 if road in ("primary", "secondary", "trunk") else 2.2)
            yield "pavement", ribbon(sign * edge, sign * (edge + sw))
        elif not tags.get("bridge") and tags.get("layer", "0") == "0":
            # Pave out to a separate sidewalk, a park or other cover edge, or across a median to the next carriageway.
            beyond = nearest_line(xy, sign * normal, edge, neighbours, 6)
            for a, b in runs(np.isfinite(beyond)):
                yield "pavement", ribbon(sign * edge, sign * beyond, slice(a, b))

    if not one_way and tags.get("lane_markings") == "yes" and lanes >= 2:
        xy = centre
        if distance[0] > distance[-1]:
            distance, xy, clear = distance[::-1], xy[::-1], clear[::-1]
        for a, b in runs(clear):
            for start in np.arange(np.floor(distance[a] / 8) * 8, distance[b-1], 8):
                lo, hi = max(start, distance[a]), min(start + 2, distance[b-1])
                if hi > lo:
                    dash = np.column_stack([np.interp([lo, hi], distance, col) for col in xy.T])
                    yield "marking", LineString(dash).buffer(.075, cap_style="flat")


def nearest_line(xy, normal, edge, lines, reach):
    """Offset of the nearest parallel line within reach beyond each edge sample, or NaN."""
    tree, direction = lines
    found = np.full(len(xy), np.inf)
    nearby = tree.query_ball_point(xy + normal * edge[:, None], reach)
    i = np.repeat(np.arange(len(xy)), [len(row) for row in nearby])
    if i.size:
        k = np.concatenate(nearby).astype(int)
        delta = tree.data[k] - xy[i]
        across = (delta * normal[i]).sum(axis=1)
        along = (delta * normal[i, ::-1] * [-1, 1]).sum(axis=1)
        valid = (abs(along) < .3) & (abs((direction[k] * normal[i]).sum(axis=1)) < .3) & (across > edge[i] + .5)
        np.minimum.at(found, i[valid], across[valid])
    return np.where(np.isfinite(found), found, np.nan)


def runs(mask):
    for a, b in np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2):
        if b - a >= 2:
            yield a, b


def surfaces(net, geom, tags):
    """Yield (kind, polygon) surfaces for one mapped way or area. Roads are queued
    in net.roads for profiling, and bridges and constraints are recorded in net."""
    hw = tags.get("area:highway", tags.get("highway"))
    bridges, bridge_islands, constraints = net.bridges, net.bridge_islands, net.constraints
    if tags.get("indoor") == "yes" or tags.get("tunnel") not in (None, "no", "building_passage"):
        return
    # Keep open road ramps. Never flatten upper floors or detached highwalks onto the terrain.
    if (hw or "").removesuffix("_link") not in ROADS:
        if tags.get("level", "0") not in ("0", "0.0"):
            return
        if tags.get("bridge") == "yes" or tags.get("layer", "0") != "0":
            if tags.get("bridge") != "yes":
                return
            layer = tags.get("layer", "0")
            if tags.get("footway") == "traffic_island" or hw == "traffic_island":
                width = metres(tags.get("width"), PATHS["footway"])
                bridge_islands[layer].append(geom if geom.area else geom.buffer(width / 2, cap_style="flat"))
            elif hw in ("footway", "cycleway") and tags.get("name"):
                key = (tags["name"], layer)
                kind = "cycleway" if hw == "cycleway" else "pavement"
                width = metres(tags.get("width"), PATHS[hw])
                for line in get_parts(geom):
                    bridges.setdefault(key, []).append((line, [(kind, line.buffer(width / 2))]))
            return
    if geom.area:
        if hw == "traffic_island" or tags.get("footway") == "traffic_island":
            constraints["islands"].append(geom)
            yield "pavement", geom
            return
        if hw in ROADS:
            yield material("road", tags), geom
            return
        if hw == "cycleway":
            yield material("cycleway", tags), geom
            return
        kind = cover(tags)
        if kind:
            net.borders.append(geom.boundary)
            yield kind, geom
            return
        if hw in ("pedestrian", "footway", "sidewalk") or tags.get("place") == "square":
            yield material("pavement", tags), geom
        return
    for line in get_parts(geom):
        road = hw.removesuffix("_link")
        if road in ROADS:
            lanes = metres(tags.get("lanes"), 0)
            one_way = tags.get("oneway") in ("yes", "-1")
            fallback = min(ROADS[road], 4.5) if one_way else ROADS[road]
            width = metres(tags.get("width"), max(4, lanes * 3.3) if lanes else fallback)
            net.carriageways.append((line, int(lanes) or max(1, round(width / 3.3))))
            net.roads.append((line, tags, width))
        elif hw in PATHS:
            width = metres(tags.get("width"), PATHS[hw])
            if tags.get("footway") == "traffic_island":
                refuge = line.buffer(width / 2, cap_style="flat")
                constraints["islands"].append(refuge)
                yield "pavement", refuge
            elif tags.get("footway") == "crossing":
                constraints["crossings"].append(line.buffer(width / 2))
                # Join each end to the kerb even where the crossing has no paint.
                yield "pavement", line.buffer(width / 2)
                if tags.get("crossing") in ("unmarked", "informal") or tags.get("crossing:markings") == "no":
                    continue
                if "zebra" in tags.get("crossing:markings", "") or tags.get("crossing") == "zebra":
                    for start in np.arange(0, line.length, 1.2):
                        yield "crossing", substring(line, start, start + .6).buffer(width / 2, cap_style="flat")
                elif tags.get("crossing:markings") == "dashes":
                    for side in (-1, 1):
                        edge = line.offset_curve(side * width / 2)
                        for d in np.arange(0, edge.length, 1.2):
                            yield "crossing", substring(edge, d, d + .6).buffer(.075, cap_style="flat")
                elif tags.get("crossing:markings") == "dots":
                    studs = []
                    for side in (-1, 1):
                        edge = line.offset_curve(side * width / 2)
                        studs.extend(edge.interpolate(d).buffer(.105, cap_style="square")
                                     for d in np.arange(.4, edge.length, .8))
                    yield "crossing", union_all(studs)
                elif tags.get("crossing:markings") in ("lines", "yes"):
                    for side in (-1, 1):
                        yield "crossing", line.offset_curve(side * width / 2).buffer(.075)
            else:
                if tags.get("footway") == "sidewalk":
                    net.sidewalks.append(line)
                # Round only the ends that join another way, so dead ends stay square.
                joints = [Point(p).buffer(width / 2) for p in line.boundary.geoms if net.vertices[p.coords[0]] > 1]
                kind = hw if hw in ("cycleway", "steps") else "pavement"
                yield material(kind, tags), union_all([line.buffer(width / 2, cap_style="flat"), *joints])


def street_guide(grid, carriageways):
    """Encode the nearest road's direction, signed offset and lane count for the shader."""
    nearest = np.full(grid.shape, 12.0)
    guide = np.zeros((3, *grid.shape), dtype="uint8")
    degree = {}
    for line, lanes in carriageways:
        points = np.asarray(line.coords)
        for i, point in enumerate(line.coords):
            degree[point] = degree.get(point, 0) + (1 if i in (0, len(points) - 1) else 2)
        for (x, y), (dx, dy) in zip(points, np.diff(points, axis=0)):
            length = np.hypot(dx, dy)
            if length == 0:
                continue
            x, y = x - grid.bounds.left, grid.bounds.top - y
            dy = -dy
            # Limit each segment's work to the road and nearby pavements.
            x0, x1 = max(0, int(min(x, x + dx)) - 12), min(grid.width, int(max(x, x + dx)) + 13)
            y0, y1 = max(0, int(min(y, y + dy)) - 12), min(grid.height, int(max(y, y + dy)) + 13)
            rows, cols = np.ogrid[y0:y1, x0:x1]
            u, v = cols + .5 - x, rows + .5 - y
            t = np.clip((u * dx + v * dy) / length**2, 0, 1)
            distance = np.hypot(u - t * dx, v - t * dy)
            best = nearest[y0:y1, x0:x1]
            closer = distance < best
            best[closer] = distance[closer]
            angle = np.arctan2(dy, dx) % np.pi
            offset = v * np.cos(angle) - u * np.sin(angle)
            pixels = guide[:, y0:y1, x0:x1]
            pixels[0, closer] = round(angle * 255 / np.pi)
            pixels[1, closer] = np.rint(128 + offset[closer] * 10)
            pixels[2, closer] = min(7, lanes)

    # Low three bits store the lane count. Fade wheel wear through junctions.
    junctions = np.zeros(grid.shape, dtype=bool)
    for point, count in degree.items():
        if count > 2:
            junctions[grid.index(*point)] = True
    fade = np.clip((distance_transform_edt(~junctions) - 5) / 8, 0, 1)
    guide[2] += (np.rint(fade * 31).astype("uint8") << 3)
    with rasterio.open("data/build/street-guide.png", "w", driver="PNG", count=3,
                       width=grid.width, height=grid.height, dtype="uint8", transform=grid.transform) as dst:
        dst.write(guide)


def add_surfaces(net, geom, props, polygons, out=sys.stdout):
    """Add surfaces to net.layers, cut around net.replacement, and write street features to out."""
    if polygons and props.get("bridge") == "yes" and geom.geom_type == "LineString":
        key = (props.get("name") or props["osm_id"], props.get("layer", "0"))
        net.bridges.setdefault(key, []).append((geom, polygons))
    replacement = net.replacement
    for kind, polygon in polygons:
        # Keep mapped paint. It is clipped to the final carriageway later.
        if replacement is not None and kind not in ("crossing", "marking") and polygon.intersects(replacement):
            polygon = polygon.difference(replacement).buffer(0)
        if polygon.is_empty:
            continue
        net.layers[kind].append(polygon)
        if kind != "marking" and (props.get("highway") or props.get("area:highway") or props.get("place") == "square"):
            attrs = {"osm_id": props.get("osm_way_id") or props["osm_id"],
                     "name": props.get("name"), "kind": kind}
            print('{"type":"Feature","properties":' + json.dumps(attrs) +
                  ',"geometry":' + to_geojson(polygon) + '}', file=out)


def build_network(ways, areas, kerbs, out=sys.stdout):
    """Build street surfaces from (tags, geometry) pairs of the ways, areas and kerbs layers."""
    ways = list(ways)
    net = Network(Counter(p for _, geom in ways for line in get_parts(geom) for p in line.coords))

    areas_kept, patches = [], []
    for tags, geom in areas:
        replace = tags.get("osm_id", "").startswith("local:") and tags.get("map:replace") == "yes"
        (patches if replace else areas_kept).append((tags, geom))
    net.replacement = union_all([g for _, g in patches]) if patches else None
    for source in (areas_kept, ways):
        for tags, geom in source:
            add_surfaces(net, geom, tags, list(surfaces(net, geom, tags)), out)

    kerb_lines = []
    for tags, geom in kerbs:
        if (tags.get("layer", "0") != "0" or tags.get("bridge") == "yes"
                or tags.get("area:highway") == "traffic_island"):
            continue
        if tags.get("kerb") in ("flush", "lowered"):
            net.constraints["lowered"].append(geom)
        else:
            kerb_lines.extend(get_parts(geom))

    ground = [line for line, tags, _ in net.roads if not tags.get("bridge") and tags.get("layer", "0") == "0"]
    neighbours = kerb_samples(net.sidewalks + net.borders + ground)
    joins = defaultdict(list)
    for line, tags, *profile in road_profiles(net.roads, kerb_samples(kerb_lines), joins, net.constraints):
        add_surfaces(net, line, tags, list(street(tags, *profile, neighbours)), out)

    # Join the actual arm edges, without a round end cap on every approach.
    for (node, degree), edges in joins.items():
        patch = MultiPoint(edges).convex_hull
        if net.replacement is not None and patch.intersects(net.replacement):
            patch = patch.difference(net.replacement)
        if patch.area:
            net.layers["road"].append(patch)
        if degree > 2:
            radius = max(np.linalg.norm(edge - node) for edge in edges)
            net.constraints["junctions"].append(Point(node).buffer(radius + 1))

    if net.replacement is not None:
        replacement = net.replacement
        for key, shapes in net.constraints.items():
            if key == "crossings":
                continue
            net.constraints[key] = [g.difference(replacement) for g in shapes if not replacement.covers(g)]
        net.replacement = None
        for tags, geom in patches:
            add_surfaces(net, geom, tags, list(surfaces(net, geom, tags)), out)

    # Pave small pockets that streets enclose, such as gore areas and slivers between strips.
    surface = union_all([p for kind, layer in net.layers.items() if kind != "river" for p in layer])
    net.layers["pavement"].extend(Polygon(ring) for p in get_parts(surface) for ring in p.interiors
                                  if Polygon(ring).area < 100)
    return net


def paint_map(net, shade):
    """Write out/map.png and the street guide at half-metre pixels over the shade grid."""
    street_guide(shade, net.carriageways)
    size = (shade.height * 2, shade.width * 2)
    transform = shade.transform * shade.transform.scale(.5)
    paint = [(poly, i) for i, layer in enumerate(net.layers.values(), 1) for poly in layer]
    paint.extend((p, list(COLOURS).index("pavement") + 1) for p in net.constraints["islands"])
    classes = rasterize(paint,
                        out_shape=size, transform=transform, dtype="uint8")
    light = shade.read(1, out_shape=size, resampling=Resampling.bilinear)
    palette = np.array([(134, 109, 85), *COLOURS.values()], dtype="float32")
    with rasterio.open("out/map.png", "w", driver="PNG", count=3, width=size[1], height=size[0],
                       dtype="uint8", transform=transform, crs=shade.crs) as dst:
        for band in range(3):
            values = palette[classes, band] * (.55 + light / 400)
            values[classes == 1] = COLOURS["river"][band]
            values[light == 0] = 0
            dst.write(values.clip(0, 255).astype("uint8"), band + 1)


def main():
    net = build_network(features("ways"), features("areas"), features("kerbs"))
    with open("data/build/river.geojson") as file:
        for feature in json.load(file)["features"]:
            net.layers["river"].extend(p for p in get_parts(shape(feature["geometry"])) if p.area > 0)
    # Half-metre pixels keep narrow lanes legible without changing the terrain grid.
    with rasterio.open("data/build/shade.tif") as shade:
        paint_map(net, shade)
    build_tiles(net.layers, net.bridges, net.bridge_islands, net.constraints)


if __name__ == "__main__":
    main()
