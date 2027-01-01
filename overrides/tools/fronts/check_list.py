"""Check what an agent read from the pictures, before anything is built from it.

uv run --locked overrides/tools/fronts/check_list.py soho-frith data/fronts/soho-frith/lists/plain.json

It compares each front with the plan of OSM and the height survey, and looks for what readers often miss. The agent corrects its list
once. What is still wrong then needs a person."""

import argparse
import json
from pathlib import Path

import numpy as np
from mapillary import ROOT
from prepare import likely_floors

NEEDED = {"key", "place", "wall", "base", "top", "material", "colour", "floors", "bands", "ground", "railings", "unsure"}


def problems(read, front, house):
    """What does not fit in the list of one front, as sentences."""
    found = []
    if read.get("place") in ("wrong house", "several"):
        return []
    if missing := NEEDED - set(read):
        return [f"these are missing: {', '.join(sorted(missing))}"]
    left, right = read["wall"]
    wide, high = right - left, read["top"] - read["base"]
    ground, windows = read["ground"], [window for floor in read["floors"] for window in floor["windows"]]
    boxes = [*windows, *ground["windows"], *(door[:4] for door in ground["doors"])]
    if any(box[0] >= box[1] or box[2] >= box[3] for box in boxes) or wide <= 0 or high <= 0:
        return ["a rectangle is not [left, right, bottom, top]"]
    if not .75 < wide / front["width"] < 1.3:
        found.append(f"the wall is {wide:.1f} m wide, and the map has {front['width']:.1f} m. Is it one house?")
    if abs((left + right) / 2 - 2 - front["width"] / 2) > .9 and read["place"] == "right":
        found.append(f"the house is {abs((left + right) / 2 - 2 - front['width'] / 2):.1f} m beside its place, so place is \"shifted\" or \"wrong house\"")

    # Floors, by the height of the survey. A picture can be a little too small or too large, and its width says by how much.
    scale = front["width"] / wide if .8 < front["width"] / wide < 1.25 else 1
    steep = any("mansard" in note.lower() for note in read["unsure"])
    sills = [np.mean([window[2] for window in floor["windows"]]) for floor in read["floors"] if floor["windows"]]
    step = float(np.median(np.diff(sills))) * scale if len(sills) > 1 else 3.05
    above = front["height"] - (max((window[3] for window in windows), default=read["base"] + 3.2) - read["base"]) * scale
    if not steep and above > step + .7:
        found.append(f"the survey has {above:.1f} m of wall above the last window, enough for another floor. Is one hidden by leaves or above the picture?")
    elif not steep and abs(len(read["floors"]) - likely_floors(front["height"])) > 1:
        found.append(f"{len(read['floors'])} floors above the ground floor, and the height of {front['height']:.1f} m makes {likely_floors(front['height'])} likely")

    for box in boxes:
        if box[0] < left - .4 or box[1] > right + .4:
            found.append(f"{box} is beside the wall")
    for floor in read["floors"]:
        rows = sorted(floor["windows"])
        if any(one[1] > two[0] + .05 and one[3] > two[2] + .05 and two[3] > one[2] + .05 for one, two in zip(rows, rows[1:])):
            found.append("two windows of one floor overlap")
    lowest = min((window[2] for window in windows), default=99)
    signs = ground["sign"] if isinstance(ground["sign"], list) else [ground["sign"]] if ground["sign"] else []
    for sign in signs:
        if sign["box"][3] > lowest + .15:
            found.append("the board reaches over the windows of the first floor")

    # Doors
    kinds = [door[5] if len(door) > 5 else None for door in ground["doors"]]
    if not ground["doors"]:
        found.append("there is no door. Look beside and between the windows, and say in unsure why there is none")
    elif signs and "shop" not in kinds:
        found.append("a shop has a board and no door with \"shop\"")
    for door in ground["doors"]:
        if door[2] > read["base"] + 1.2 or not 1.7 < (door[3] - door[2]) * scale < 4.2 or not .6 < (door[1] - door[0]) * scale < 3.5:
            found.append(f"the door {door[:4]} has no likely size or hangs above the pavement")
        for window in ground["windows"]:
            over = max(0, min(door[1], window[1]) - max(door[0], window[0])) * max(0, min(door[3], window[3]) - max(door[2], window[2]))
            if over > .25 * (door[1] - door[0]) * (door[3] - door[2]):
                found.append(f"the door {door[:4]} lies under the window {window}")
    if house["names"] and not signs:
        found.append(f"OpenStreetMap has {', '.join(name['name'] for name in house['names'])} here, and the list has no board")
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="the block, as in prepare.py")
    parser.add_argument("list", type=Path)
    options = parser.parse_args()
    houses = json.loads((ROOT / "data/fronts" / options.name / "houses.json").read_text())
    fronts = {front["key"]: (front, house) for house in houses for front in house["fronts"]}
    bad = 0
    for read in json.loads(options.list.read_text()):
        if read.get("key") not in fronts:
            print(f"{read.get('key')}: no such front")
            bad += 1
            continue
        found = problems(read, *fronts[read["key"]])
        bad += bool(found)
        for line in found:
            print(f"{read['key']}: {line}")
    print("Nothing to correct" if not bad else f"{bad} fronts to look at again. Correct what is wrong, and leave what you see clearly.")


if __name__ == "__main__":
    main()
