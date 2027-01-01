"""Put the real houses of a block into a place of the map: build the plain ones from the lists, and take the hand-made ones.

uv run --locked overrides/tools/fronts/build.py soho-frith --place soho-frith

It reads data/fronts/<name>/lists/*.json, and the scripts from data/fronts/<name>/hand/*/<key>.py. It writes the models, their scripts and the
entries to overrides/places/<place>/. It also puts a copy of each model where compare.py looks for it."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
from house import House
from mapillary import ROOT

CRS = {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::27700"}}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="the block, as in prepare.py")
    parser.add_argument("--place", required=True, help="the folder in overrides/places")
    options = parser.parse_args()
    folder, place = ROOT / "data/fronts" / options.name, ROOT / "overrides/places" / options.place
    (folder / "models").mkdir(exist_ok=True)
    (place / "models").mkdir(parents=True, exist_ok=True)
    reads = {read["key"]: read for file in sorted(folder.glob("lists/*.json")) for read in json.loads(file.read_text()) if read["place"] != "wrong house"}
    entries, lists, plans = [], [], []
    for house in json.loads((folder / "houses.json").read_text()):
        key, barriers = house["key"], []
        hand = next(iter(sorted(folder.glob(f"hand/*/{key}.glb"))), None)
        mine = {front["key"]: reads[front["key"]] for front in house["fronts"] if front["key"] in reads}
        if house["base"] is None or not (hand or mine):
            print(f"{key}: no list and no model, so the map keeps the house that it has")
            continue
        name = f"{options.place}-{key}"
        path = place / "models" / f"{name}.glb"
        if hand:
            facts = json.loads(hand.with_suffix(".json").read_text())
            origin, up = facts["origin"], facts["pavement"] - house["base"]
            shift(hand, path, up)
            shutil.copy(hand.with_suffix(".py"), path.with_suffix(".py"))
            how = "modelled from photos"
        else:
            built = House(house, mine)
            barriers = built.save(path)
            origin = built.origin
            lists += list(mine.values())
            plans.append(house)
            how = "built by overrides/tools/fronts/house.py from a list that was read from photos"
        shutil.copy(path, folder / "models" / f"{key}.glb")
        (folder / "models" / f"{key}.json").write_text(json.dumps({"origin": [int(v) for v in origin]}))
        credits = {credit["page"]: credit for front in house["fronts"] for credit in front["credits"]}
        entries.append({"type": "Feature", "id": f"local:model-{name}", "geometry": {"type": "Point", "coordinates": [int(v) for v in origin]}, "properties": {
            "action": "add", "file": f"models/{path.name}", "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "replaces": {house["id"]: house["version"]},
            **({"barriers": barriers} if barriers else {}),
            "source": f"OSM {house['id']} v{house['version']} for the plan and the name, EA 1 m LiDAR for the heights, and the listed photos for the front.",
            "photos": list(credits.values()), "reason": f"A real front, {how}. What is on no photo is a guess."}})
    for file, value in (("fronts.json", {"credit": "Read from photos on Mapillary, CC BY-SA 4.0. The entries name the photos and their authors.", "fronts": lists}), ("houses.json", plans)):
        (place / "models" / file).write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n")
    (place / "models.geojson").write_text(json.dumps({"type": "FeatureCollection", "crs": CRS, "features": entries}, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(entries)} houses in {place}")


def shift(source, target, up):
    """Copy a GLB and lift it. A modeller puts y = 0 on the pavement, and the map puts it on the level of the house."""
    raw = bytearray(source.read_bytes())
    size = int.from_bytes(raw[12:16], "little")
    gltf = json.loads(raw[20:20 + size])
    for index in {part["attributes"]["POSITION"] for part in gltf["meshes"][0]["primitives"]}:
        accessor = gltf["accessors"][index]
        start = 28 + size + gltf["bufferViews"][accessor["bufferView"]].get("byteOffset", 0) + accessor.get("byteOffset", 0)
        points = np.frombuffer(raw, "<f4", accessor["count"] * 3, start).reshape(-1, 3) + np.array([0, up, 0], "<f4")
        raw[start:start + points.nbytes] = points.astype("<f4").tobytes()
        accessor["min"], accessor["max"] = points.min(0).tolist(), points.max(0).tolist()
    head = json.dumps(gltf, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    rest = bytes(raw[20 + size:])
    whole = b"glTF" + (2).to_bytes(4, "little") + (20 + len(head) + len(rest)).to_bytes(4, "little") + len(head).to_bytes(4, "little") + b"JSON" + head + rest
    target.write_bytes(whole)


if __name__ == "__main__":
    main()
