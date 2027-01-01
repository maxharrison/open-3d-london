"""Make a folder for an agent that models houses by hand, with nothing in it but what MODEL.md promises.

uv run --locked overrides/tools/fronts/hand.py soho-frith one 05 09 18 23

The folder is data/fronts/soho-frith/hand/one. Give the agent its path and the task to follow MODEL.md in it."""

import argparse
import json
import shutil
from pathlib import Path

import numpy as np
from mapillary import ROOT

TOOLS = Path(__file__).resolve().parent
LOOK = """#!/bin/bash
# look.sh <key>: run <key>.py, check <key>.glb and show it beside its photos in look-<key>.jpg
cd "$(dirname "$0")" && here=$PWD && cd "{root}" && nice -n 10 uv run --locked overrides/tools/fronts/look.py "$here" "$1" 2>&1 | grep -v Warning
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="the block, as in prepare.py")
    parser.add_argument("session", help="a short name for this folder")
    parser.add_argument("houses", nargs="+", help="the keys of the houses, such as 05")
    parser.add_argument("--most", type=int, default=1500, help="the most triangles for a house")
    options = parser.parse_args()
    block = ROOT / "data/fronts" / options.name
    folder = block / "hand" / options.session
    (folder / "pictures").mkdir(parents=True)
    for house in json.loads((block / "houses.json").read_text()):
        if house["key"] not in options.houses:
            continue
        first = house["fronts"][0]
        origin = np.round(np.mean([first["left"], first["right"]], 0)).astype(int).tolist()
        (folder / f"{house['key']}.json").write_text(json.dumps({
            "key": house["key"], "most": options.most, "origin": origin, "pavement": first["pavement"], "plan": house["plan"],
            "fronts": [{key: front[key] for key in ("key", "street", "left", "right", "width", "pavement", "height", "floors", "pictures", "top")} for front in house["fronts"]],
            "roofs": [{"from_front": near, "to": far, "height": high} for near, far, high in first["roofs"]],
            "chimneys": [{"side": "left" if x < 1 else "right", "from_front": near, "to": far, "top": high} for x, near, far, high in first["chimneys"]],
            "open": house["open"], "replaces": house["id"]}, indent=1))
        for front in house["fronts"]:
            for name in front["pictures"]:
                shutil.copy(block / "pictures" / name, folder / "pictures")
    facts = (block / "facts.md").read_text().split("\n## ")
    (folder / "facts.md").write_text("\n## ".join([facts[0], *(part for part in facts[1:] if part.split(":")[0] in options.houses)]))
    (folder / "MODEL.md").write_text((TOOLS / "MODEL.md").read_text().replace("3,000", f"{options.most:,}"))
    for source in (*(TOOLS / f"{name}.py" for name in ("letters", "common", "block", "sample", "sample_corner")), TOOLS.parent / "kit.py"):
        shutil.copy(source, folder)
    (folder / "look.sh").write_text(LOOK.format(root=ROOT))
    (folder / "look.sh").chmod(0o755)
    print(folder)


if __name__ == "__main__":
    main()
