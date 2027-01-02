"""Put the real houses of a block into a place of the map: build the plain ones from the lists, and take the hand-made ones.

uv run --locked overrides/tools/fronts/build.py soho-frith --place soho-frith

It reads data/fronts/<name>/lists/*.json, and the scripts from data/fronts/<name>/hand/*/<key>.py. A plain house whose windows stand in even
rows becomes a few numbers, and any other a model. It writes the models, their scripts and houses.json to overrides/places/<place>/, and
generator/src/packs.py puts them into the map. It also puts a copy of each model where compare.py looks for it.

data/fronts/<name>/boards.json can correct names, as {"30": "The name on the board"}."""

import argparse
import json
import re
import shutil
from collections import Counter

import numpy as np
import shapely as s
from cut import cut
from ground import openings
from house import House, as_list
from mapillary import ROOT
from rows import likeness, row


TOOLS = ROOT / "overrides/tools/fronts"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="the block, as in prepare.py")
    parser.add_argument("--place", required=True, help="the folder in overrides/places")
    options = parser.parse_args()
    folder, place = ROOT / "data/fronts" / options.name, ROOT / "overrides/places" / options.place
    (folder / "models").mkdir(exist_ok=True)
    (place / "models").mkdir(parents=True, exist_ok=True)
    reads = {read["key"]: read for file in sorted(folder.glob("lists/*.json")) for read in json.loads(file.read_text()) if read["place"] not in ("wrong house", "several")}
    boards = json.loads(file.read_text()) if (file := folder / "boards.json").exists() else {}
    houses, lists, ways = [], [], Counter()
    for house in json.loads((folder / "houses.json").read_text()):
        key, barriers, model, copy = house["key"], [], None, folder / "models" / f"{house['key']}.glb"
        hand = next(iter(sorted(folder.glob(f"hand/*/{key}.glb"))), None)
        mine = {front["key"]: reads[front["key"]] for front in house["fronts"] if front["key"] in reads}
        if house["base"] is None or not (hand or mine):
            print(f"{key}: no list and no model, so the map keeps the house that it has")
            continue
        name = f"{options.place}-{key}"
        path = place / "models" / f"{name}.glb"
        look, note = (None, "modelled by hand") if hand else row(house, mine)
        if hand:
            facts = json.loads(hand.with_suffix(".json").read_text())
            origin = facts["origin"]
            shift(hand, path, facts["pavement"] - house["base"])
            keep(hand, path)
            ways["modelled by hand"] += 1
        else:
            lists += list(mine.values())
            print(f"{key}: {f'a row, its windows within {note:.2f} m' if look else f'built by the program, because {note}'}")
            built = House(house, mine)
            barriers, origin = built.save(copy if look else path), built.origin
            ways["as rows" if look else "built by the program"] += 1
        if not look:
            if ways_through := openings(plan := s.Polygon(house["plan"]).buffer(0)):
                print(f"{key}: {len(ways_through)} ways through the house")
                cut(path, plan, np.array(origin), house["base"], ways_through)
            shutil.copy(path, copy)
            model, look = f"models/{path.name}", likeness(house, path, np.array(origin))
        copy.with_suffix(".json").write_text(json.dumps({"origin": [int(v) for v in origin]}))
        signs = [sign["name"] for read in mine.values() for sign in as_list(read["ground"]["sign"])]
        title = boards.get(key, next(iter(signs + [known["name"] for known in house["names"]]), None))
        houses.append({"key": name, "name": title, "id": house["id"], "version": house["version"], "plan": house["plan"], "base": house["base"],
                       "origin": [int(v) for v in origin], "model": model, "front": look, "shown": [[front["left"], front["right"]] for front in house["fronts"] if front["pictures"]], **({"barriers": walls(barriers, house["base"])} if barriers and model else {}),
                       "photos": list({credit["page"]: credit for front in house["fronts"] for credit in front["credits"]}.values())})
    for path in (place / "models").glob(f"{options.place}-*"):
        if path.suffix in (".glb", ".py") and not any(house["model"] == f"models/{path.stem}.glb" for house in houses):
            path.unlink()
    for path in (place / "models").glob("*_*.py"):
        if not any(f" {path.stem} " in script.read_text() for script in (place / "models").glob("*.py")):
            path.unlink()
    (place / "models/fronts.json").write_text(json.dumps({"credit": "Read from photos on Mapillary, CC BY-SA 4.0. houses.json names the photos and their authors.", "fronts": lists}, indent=1, ensure_ascii=False) + "\n")
    (place / "houses.json").write_text(json.dumps({"credit": "Plans and names from OpenStreetMap, ODbL. Heights from the 1 m LiDAR of the Environment Agency. Fronts from the photos named here.", "houses": houses}, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(houses)} houses in {place}: {', '.join(f'{count} {way}' for way, count in ways.items())}")


def walls(barriers, level):
    """The barriers of a house as walls of two ends, in British National Grid, and two heights above the sea."""
    return [[*a, *b, round(level + barrier["base"], 2), round(level + barrier["height"], 2)]
            for barrier in barriers for a, b in zip(barrier["line"], barrier["line"][1:])]


def keep(hand, path):
    """Copy the script of a modeller, and the helpers of its session that it uses and that are not in tools/fronts, with the session in their
    names."""
    session, todo, texts = hand.parent.name, [hand.stem], {}
    while todo:
        stem = todo.pop()
        texts[stem] = hand.with_name(f"{stem}.py").read_text()
        for used in re.findall(r"^(?:from|import) (\w+)", texts[stem], re.M):
            file, own = hand.with_name(f"{used}.py"), TOOLS / f"{used}.py"
            if used not in texts and used != "kit" and file.exists() and not (own.exists() and own.read_bytes() == file.read_bytes()):
                todo.append(used)
    for stem, text in texts.items():
        for other in texts:
            text = text.replace(f"from {other} import", f"from {other}_{session} import").replace(f"import {other}\n", f"import {other}_{session} as {other}\n")
        (path.with_suffix(".py") if stem == hand.stem else path.with_name(f"{stem}_{session}.py")).write_text(text)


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
