"""Photos from Mapillary: the list of 360 degree photos in a box, the pictures, and where each of them looks.

The API needs a token, from https://www.mapillary.com/dashboard/developers. Put it into data/mapillary-token, which Git ignores. It goes
into a header only. Never print it, send it on or write it into an address."""

import json
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "generator/src"))

import grid  # noqa: F401  It tells GDAL to use the OSTN15 grid.
import numpy as np
import rasterio

TOKEN, PHOTOS = ROOT / "data/mapillary-token", ROOT / "data/fronts/photos"
AGENT = {"User-Agent": "house-fronts/1.0"}
FIELDS = "id,captured_at,computed_geometry,computed_rotation,width,is_pano,creator,sequence,merge_cc"


def convert(points, back=False):
    """Longitude and latitude to British National Grid, or back, with the grid of the Ordnance Survey."""
    way = ["-s_srs", "EPSG:27700", "-t_srs", "EPSG:4326"] if back else ["-s_srs", "EPSG:4326", "-t_srs", "EPSG:27700"]
    lines = "\n".join(f"{x:.9f} {y:.9f}" for x, y in points)
    done = subprocess.run(["gdaltransform", *way, "-output_xy"], input=lines, capture_output=True, text=True, check=True)
    return np.array([[float(v) for v in line.split()[:2]] for line in done.stdout.splitlines()])


def ask(path, **query):
    """One answer of the API. It waits when Mapillary asks for patience."""
    if not TOKEN.exists():
        sys.exit(f"{TOKEN} is missing. mapillary.py says where to get a token.")
    token = TOKEN.read_text().strip()
    address = f"https://graph.mapillary.com/{path}?{urllib.parse.urlencode(query)}"
    for wait in (60, 120, 240, 0):
        try:
            with urllib.request.urlopen(urllib.request.Request(address, headers=AGENT | {"Authorization": f"OAuth {token}"}), timeout=90) as answer:
                return json.load(answer)
        except HTTPError as error:
            if error.code not in (429, 500, 502, 503) or not wait:
                sys.exit(f"Mapillary answers {error.code}: {error.read()[:200].decode(errors='replace').replace(token, '***')}")
            time.sleep(wait)


def panoramas(bounds):
    """All 360 degree photos in a box of the National Grid that Mapillary has placed, with their place as `p` and their turn as `turn`."""
    west, south, east, north = bounds
    corners = convert([(west, south), (west, north), (east, south), (east, north)], back=True)
    (x0, y0), (x1, y1) = corners.min(0), corners.max(0)
    found, steps = {}, max(1, int(np.ceil(max(east - west, north - south) / 130)))
    for i in range(steps):
        for j in range(steps):
            box = [x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * j / steps, x0 + (x1 - x0) * (i + 1) / steps, y0 + (y1 - y0) * (j + 1) / steps]
            for photo in ask("images", bbox=",".join(f"{v:.6f}" for v in box), is_pano="true", fields=FIELDS, limit=2000)["data"]:
                if photo.get("computed_geometry") and photo.get("computed_rotation") and photo["width"] >= 4000:
                    found[photo["id"]] = photo
            time.sleep(1.5)
    photos = list(found.values())
    for photo, place in zip(photos, convert([photo["computed_geometry"]["coordinates"] for photo in photos]) if photos else []):
        photo["p"] = place.tolist()
    return photos


def picture(key):
    """The photo itself. It is fetched once."""
    path = PHOTOS / f"{key}.jpg"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        address = ask(key, fields="thumb_original_url")["thumb_original_url"]
        with urllib.request.urlopen(urllib.request.Request(address, headers=AGENT), timeout=120) as answer:
            path.write_bytes(answer.read())
        time.sleep(1.5)
    with rasterio.open(path) as photo:
        return photo.read([1, 2, 3])


def turn(photo):
    """The matrix from true north, east and up to the camera, whose x looks right, y down and z ahead."""
    vector = np.array(photo["computed_rotation"], float)
    angle = np.linalg.norm(vector)
    x, y, z = vector / angle
    cross = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle) * cross + (1 - np.cos(angle)) * cross @ cross


def north(place):
    """The turn from grid north to true north at a place."""
    (lon, lat), = convert([place], back=True)
    angle = np.radians((lon + 2) * np.sin(np.radians(lat)))
    return np.array([[np.cos(angle), np.sin(angle), 0], [-np.sin(angle), np.cos(angle), 0], [0, 0, 1]])


def credit(photo):
    """What has to stand beside a model that was measured from a photo."""
    return {"page": f"https://www.mapillary.com/app/?pKey={photo['id']}", "author": photo["creator"]["username"],
            "date": time.strftime("%Y-%m-%d", time.gmtime(photo["captured_at"] / 1000)), "licence": "CC BY-SA 4.0"}
