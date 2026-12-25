"""The last step of a build: list what the pieces of the map hold in index.js and models.js."""

import json

from cells import ORIGIN, OUT


def main():
    folders = sorted(path.parent for path in OUT.glob("*/piece.json"))
    pieces = [json.loads((folder / "piece.json").read_text()) for folder in folders]
    cells = sorted([col, row, i, *rest] for i, piece in enumerate(pieces) for col, row, *rest in piece["cells"])
    size = [max(cell[axis] for cell in cells) + 1 for axis in (0, 1)]
    index = {"format": 2, "name": pieces[0]["name"], "origin": ORIGIN.tolist(), "size": size,
             "kinds": pieces[0]["kinds"], "pieces": [folder.name for folder in folders], "cells": cells}
    models = [model for piece in pieces for model in piece["models"]]
    for name, call, value in (("index", "showMap", index), ("models", "document.currentScript.loadLayer", models)):
        text = json.dumps(value, separators=(",", ":"), allow_nan=False)
        (OUT / f"{name}.js").write_text(f"{call}({text})\n")


if __name__ == "__main__":
    main()
