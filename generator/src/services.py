"""Which tracks each kind of train uses on the map, from the routes in OSM, and where they have faults.

It prints a table for TRAINS.md and a list of faults, and draws data/services.svg with a colour for each service. Run it
after a build, with the OSM extract of the map. The heights of the tracks come from the finished tiles."""

import argparse
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import rasterio
import shapely as s
from rasterio.windows import from_bounds
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

import grid  # Sets up the conversion.
from cells import CELL, ORIGIN, OUT, index, load
from names import read

# Each service with its colour, and what finds its routes in "route line ref operator name". The first match counts.
SERVICES = [(line, colour, f"^subway {line}") for line, colour in (
    ("Bakerloo", "#b36305"), ("Central", "#e32017"), ("Circle", "#ffd300"), ("District", "#00782a"),
    ("Hammersmith & City", "#f3a9bb"), ("Jubilee", "#8f989e"), ("Metropolitan", "#9b0056"), ("Northern", "#222222"),
    ("Piccadilly", "#003688"), ("Victoria", "#0098d4"), ("Waterloo & City", "#76d0bd"))] + [
    ("DLR", "#00afad", "^light_rail .*DLR"), ("Trams", "#5fb526", "^tram"), ("Elizabeth line", "#6950a1", "Elizabeth"),
    *((line, colour, f" {line} ") for line, colour in (
        ("Lioness", "#f1b41c"), ("Mildmay", "#437ec1"), ("Windrush", "#ef4d5e"), ("Weaver", "#972861"),
        ("Suffragette", "#39b97a"), ("Liberty", "#606667"))),
    ("Thameslink", "#e5007d", "Thameslink: "), ("Great Northern", "#7a4fb0", "Great Northern: "),
    ("Gatwick Express", "#eb1e2d", "Gatwick Express"), ("Southern", "#6aa51e", "Southern: | Southern |London Bridge-West Croydon"),
    ("Southeastern High Speed", "#1e1e50", " HS1 "), ("Southeastern", "#389cff", "South ?[Ee]astern"),
    ("South Western", "#24398c", "South Western"), ("Great Western", "#0a493e", "Great Western|Greenford"),
    ("Heathrow Express", "#532e63", " HX "), ("Chiltern", "#00a3e0", "Chiltern"), ("Avanti West Coast", "#004354", "Avanti"),
    ("London Northwestern", "#ff8300", "West Midlands"), ("Caledonian Sleeper", "#1d2e35", "Caledonian"),
    ("East Midlands", "#713563", "East Midlands"), ("LNER", "#ce0e2d", "North Eastern|East Coast"), ("Lumo", "#2b6ef5", "Lumo"),
    ("Grand Central", "#555555", "Grand Central"), ("Greater Anglia", "#d70428", "Greater Anglia|Liverpool Street =>"),
    ("c2c", "#b7007c", " c2c "), ("Eurostar", "#e9b000", "Eurostar")]
# The ground this far beside a track says whether it lies in a cutting, by how many metres.
BESIDE, DEEP = 25, 2
# A track that climbs by more than RISE metres at more than STEEP, and ends that differ by RISE, are faults. Those nearer
# than TOGETHER count once.
RISE, STEEP, TOGETHER = 1, .1, 60
WHERE = ("tunnel", "cutting", "ground", "bank", "bridge")


def routes(extract):
    """The routes of the trains, as (service, name, stops, ways) with the OSM IDs of their members."""
    def plain(text):
        return re.sub("%([0-9a-f]+)%", lambda code: chr(int(code[1], 16)), text)
    picked = subprocess.Popen(["osmium", "tags-filter", "-R", extract, "r/route=train,subway,light_rail,tram", "-f", "pbf", "-o", "-"],
                              stdout=subprocess.PIPE)
    text = subprocess.check_output(["osmium", "cat", "-F", "pbf", "-f", "opl", "-"], stdin=picked.stdout, text=True)
    for row in text.splitlines():
        parts = {part[0]: part[1:] for part in row.split(" ")[1:]}
        tags = dict(map(plain, tag.split("=", 1)) for tag in parts["T"].split(",") if tag)
        if "route" not in tags:
            continue
        about = " ".join(tags[key] for key in ("route", "line", "ref", "operator", "name") if key in tags) + " "
        service = next((name for name, _, sign in SERVICES if re.search(sign, about)), None)
        members = [member.split("@") for member in parts["M"].split(",") if member]
        yield (service, tags.get("name", ""), [one[1:] for one, role in members if one[0] == "n" and "stop" in role],
               [one[1:] for one, role in members if one[0] == "w" and "platform" not in plain(role)])


def drawn():
    """The tracks in the tiles, as arrays of points in British National Grid with their heights."""
    about = index(True)
    for col, row, piece, *_ in about["cells"]:
        path = OUT / about["pieces"][piece] / f"tracks_{col}_{row}.js"
        for track in json.loads(load(path))[1] if path.exists() else ():
            points = np.cumsum(np.reshape(track[8], (-1, 3)), axis=0) / 100
            points[:, :2] = ORIGIN + np.multiply((col, row), CELL) * [1, -1] + points[:, :2] * [1, -1]
            yield points


def survey(paths, points):
    """The height of the bare ground at each point."""
    found = np.full(len(points), np.nan)
    for path in paths:
        with rasterio.open(path) as file:
            left, low, right, top = file.bounds
            on = (points[:, 0] >= left) & (points[:, 0] < right) & (points[:, 1] > low) & (points[:, 1] <= top)
            if on.any():
                found[on] = [value[0] for value in file.sample(points[on])]
    return np.where(found > -100, found, np.nan)


def together(places):
    """The places that lie near each other, as lists of their numbers."""
    if not len(places):
        return []
    pairs = s.STRtree(s.points(places)).query(s.points(places), predicate="dwithin", distance=TOGETHER)
    label = connected_components(csr_matrix((np.ones(len(pairs[0])), pairs), shape=(len(places),) * 2))[1]
    return [np.flatnonzero(label == number) for number in range(label.max() + 1)]


def faults(tracks):
    """Where the tracks in the tiles are too steep or do not meet, as (place, metres, what)."""
    found, ends = [], defaultdict(list)
    for points in tracks:
        for end in (0, -1):
            ends[tuple(points[end, :2].round(1))].append(points[end, 2])
        step = np.diff(points, axis=0)
        long = np.linalg.norm(step[:, :2], axis=1)
        slope = step[:, 2] / np.maximum(long, .01)
        # Join the parts that climb the same way.
        way = np.where(abs(slope) > STEEP, np.sign(slope), 0)
        for run in np.split(np.arange(len(way)), np.flatnonzero(np.diff(way)) + 1):
            rise = abs(step[run, 2].sum())
            if len(run) and way[run[0]] and rise > RISE:
                found.append((points[run[0], :2], rise, "steep"))
    found += [(np.array(place), max(own) - min(own), "gap") for place, own in ends.items() if max(own) - min(own) > RISE]
    return found


def main(extract, ground, picture):
    about = index(True)
    area = s.union_all([s.box(x, y - CELL, x + CELL, y) for x, y in
                        (ORIGIN + np.multiply(cell[:2], CELL) * [1, -1] for cell in about["cells"])])
    s.prepare(area)
    ways = {tags["osm_id"]: (tags, line) for tags, line in read(extract, "lines", "railway IS NOT NULL")}
    stops = {tags["osm_id"]: (tags.get("name"), point) for tags, point in read(extract, "points", "name IS NOT NULL")}
    used, calls, count, breaks, unknown = defaultdict(set), defaultdict(set), Counter(), defaultdict(list), []
    for service, name, own_stops, own in routes(extract):
        own = [way for way in own if way in ways and ways[way][1].intersects(area)]
        if not own:
            continue
        if not service:
            unknown.append(name)
            continue
        count[service] += 1
        used[service] |= set(own)
        # Some stops are named after their platform.
        calls[service] |= {re.sub(r" \(?Platforms? .*", "", stops[i][0]) for i in own_stops
                           if i in stops and stops[i][0] and area.contains(stops[i][1])}
        # A route is whole where all of its ways on the map touch each other.
        lines = s.clip_by_rect(np.array([ways[way][1] for way in own], dtype=object), *area.bounds)
        tree = s.STRtree(lines)
        pairs = tree.query(lines, predicate="dwithin", distance=.5)
        parts, label = connected_components(csr_matrix((np.ones(len(pairs[0])), pairs), shape=(len(own),) * 2))
        groups = [s.union_all(lines[label == part]) for part in range(parts)]
        largest = max(range(parts), key=lambda part: groups[part].length)
        for part in range(parts):
            other = s.union_all([group for k, group in enumerate(groups) if k != part]) if parts > 1 else None
            if part != largest and (away := groups[part].distance(other)) > .5:
                breaks[service].append((away, groups[part].centroid, name))

    # Where each way lies, by the metres in each place.
    tracks = list(drawn())
    points = np.concatenate([s.get_coordinates(s.segmentize(s.linestrings(track), 1), include_z=True) for track in tracks])
    rails, places = s.STRtree(s.points(points[:, :2])), {}
    everything = sorted(set().union(*used.values()))
    for way in everything:
        tags, line = ways[way]
        line = s.intersection(line, area)
        at = np.array([part.interpolate(d).coords[0][:2] + part.interpolate(d + .5).coords[0][:2] for part in s.get_parts(line)
                       if part.length for d in np.arange(min(5, part.length / 2), part.length, 10)]).reshape(-1, 4)
        places[way] = [line.length, tags, at]
    at = np.concatenate([row[2] for row in places.values()])
    ahead = (at[:, 2:] - at[:, :2]) / np.maximum(np.linalg.norm(at[:, 2:] - at[:, :2], axis=1), 1e-9)[:, None]
    side = np.column_stack((-ahead[:, 1], ahead[:, 0])) * BESIDE
    land = np.nanmean([survey(ground, at[:, :2] + side), survey(ground, at[:, :2] - side)], axis=0)
    near, which = rails.query_nearest(s.points(at[:, :2]), max_distance=1, all_matches=False)
    bed = np.full(len(at), np.nan)
    bed[near] = points[which, 2]
    start, lies, missing = 0, {}, {}
    for way, (length, tags, own) in places.items():
        rise = (bed - land)[start:start + len(own)]
        start += len(own)
        share = np.bincount(np.digitize(rise, [-DEEP, DEEP]) + 1, minlength=5) if len(own) else np.zeros(5)
        missing[way] = 0
        if tags.get("tunnel", "no") != "no":
            share = np.array([1, 0, 0, 0, 0])
        elif tags.get("bridge", "no") != "no":
            share = np.array([0, 0, 0, 0, 1])
        else:
            lost = np.isnan(rise)
            share = np.array([0, *(np.sum(part) for part in (rise < -DEEP, (abs(rise) <= DEEP) | lost, rise > DEEP)), 0])
            missing[way] = length * lost.mean() if len(own) else 0
        lies[way] = length * share / max(share.sum(), 1)

    wrong = faults(tracks)
    groups = together([place for place, *_ in wrong])
    tree, names = s.STRtree([ways[way][1] for way in everything]), defaultdict(set)
    for service, own in used.items():
        for way in own:
            names[way].add(service)
    found, counted = [], Counter()
    for group in groups:
        worst = max(group, key=lambda k: wrong[k][1])
        hit = tree.query(s.points([wrong[k][0] for k in group]), predicate="dwithin", distance=.5)[1]
        own = sorted(set().union(*(names[everything[k]] for k in hit)))
        counted.update(own)
        found.append((wrong[worst][1], wrong[worst][2], wrong[worst][0], own))

    print("| Service | Routes | Stations | Track, km | Tunnel | Cutting | Ground | Bank | Bridge | Breaks | Not drawn, km | Bad heights |")
    print("| --- " + "| ---: " * 11 + "|")
    for service, *_ in SERVICES:
        if service in used:
            km = sum(lies[way] for way in used[service]) / 1000
            lost = sum(missing[way] for way in used[service]) / 1000
            print(f"| {service} | {count[service]} | {len(calls[service])} | {km.sum():.0f} | "
                  + " | ".join(f"{part / max(km.sum(), .001):.0%}" for part in km)
                  + f" | {len(breaks[service])} | {lost:.1f} | {counted[service]} |")
    total = sum(lies.values()) / 1000
    print(f"\n{total.sum():.0f} km of track in all: " + ", ".join(f"{part:.0f} {name}" for part, name in zip(total, WHERE)))
    print("\nBreaks in routes, the longest of each service:")
    for service, rows in filter(lambda item: item[1], breaks.items()):
        away, place, name = max(rows, key=lambda row: row[0])
        print(f"- {service}: {away:.0f} m at E{place.x:.0f} N{place.y:.0f}, {name}")
    print(f"\n{len(found)} places with bad heights, {sum(bool(row[3]) for row in found)} of them on a service:")
    for metres, what, (x, y), own in sorted(found, key=lambda row: -row[0]):
        if own:
            print(f"- {metres:.1f} m, {what}, E{x:.0f} N{y:.0f}: {', '.join(own)}")
    print("\nStations:")
    for service, *_ in SERVICES:
        if service in used:
            print(f"- {service}: {', '.join(sorted(calls[service]))}")
    print("\nRoutes without a service:", "; ".join(sorted(unknown)) or "none")
    draw(picture, area, ways, names, {service: sum(lies[way].sum() for way in own) / 1000 for service, own in used.items()})


def draw(path, area, ways, names, length):
    """A map of the tracks. Where several services share a track, their colours take turns along it."""
    west, south, east, north = area.bounds
    colours = {service: colour for service, colour, _ in SERVICES}
    wide, scale, dash = 620, 10, 14
    text = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {(east - west) / scale + wide:.0f} {(north - south) / scale:.0f}" '
            'font-family="Helvetica, Arial, sans-serif"><rect width="100%" height="100%" fill="#fff"/>'
            f'<g fill="none" stroke-width="7">']
    order = [service for service, *_ in SERVICES]
    for way, own in sorted(names.items()):
        tags, line = ways[way]
        own = sorted(own, key=order.index)
        for part in s.get_parts(s.intersection(line, area)):
            xy = (s.get_coordinates(part) - [west, north]) * [1 / scale, -1 / scale]
            course = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
            faint = ' stroke-opacity=".55"' if tags.get("tunnel", "no") != "no" else ""
            for k, service in enumerate(own):
                turns = f' stroke-dasharray="{dash} {dash * (len(own) - 1)}" stroke-dashoffset="{-dash * k}"' if len(own) > 1 else ""
                text.append(f'<polyline points="{course}" stroke="{colours[service]}"{turns}{faint}/>')
    text.append("</g>")
    left = (east - west) / scale + 30
    text.append(f'<text x="{left}" y="60" font-size="34" font-weight="bold">Trains on the map</text>'
                f'<text x="{left}" y="95" font-size="22">km of single track. Pale lines are in tunnels.</text>')
    for k, service in enumerate(service for service in order if service in length):
        y = 145 + 42 * k
        name = service.replace("&", "&amp;")
        text.append(f'<line x1="{left}" x2="{left + 70}" y1="{y - 8}" y2="{y - 8}" stroke="{colours[service]}" stroke-width="14"/>'
                    f'<text x="{left + 90}" y="{y}" font-size="26">{name}</text>'
                    f'<text x="{left + 560}" y="{y}" font-size="26" text-anchor="end">{length[service]:.0f}</text>')
    path.write_text("\n".join([*text, "</svg>"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extract", nargs="?", default="data/raw/london.osm.pbf")
    parser.add_argument("--ground", nargs="+", type=Path, default=sorted(Path("data/raw/lidar-tiles").glob("dtm_*.tif")))
    parser.add_argument("--picture", type=Path, default=Path("data/services.svg"))
    options = parser.parse_args()
    main(options.extract, options.ground, options.picture)
