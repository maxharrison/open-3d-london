"""Bundle the viewer and textures for offline use alongside out/tiles/."""

import base64
import json
import os
import shutil
import subprocess
import warnings
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.windows import Window

viewer = Path(__file__).parent / "src"
three = Path(os.environ["THREE"])


def image(path, kind):
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/{kind};base64,{encoded}"


sky = Path("data/materials/canary_wharf_1k.hdr")
if not sky.exists() or not sky.stat().st_size:
    subprocess.run(["curl", "-fsSL", "--remove-on-error", "-o", sky,
                    f"https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/{sky.name}"], check=True)

scans = {"sky": image(sky, "vnd.radiance")}
for path in sorted(Path("data/materials").glob("*_1k.jpg")):
    scans[path.stem.removesuffix("_1k")] = image(path, "jpeg")
# The wall and roof scans at their full 1024 pixels. materials.sh keeps them beside the smaller copies.
for path in sorted(Path("data/materials").glob("*_512.jpg")):
    name = path.stem.removesuffix("_512")
    scans[name] = image(path.with_name(name + ".jpg"), "jpeg")

# Cut the static maps of the pieces into one picture for each cell of 768 m, at half a metre and at two metres a pixel.
# One small picture at eight metres a pixel shows the whole map.
warnings.simplefilter("ignore", rasterio.errors.NotGeoreferencedWarning)
squares = Path("out/minimap")
shutil.rmtree(squares, ignore_errors=True)
squares.mkdir()
index = Path("out/tiles/index.js").read_text()
index = json.loads(index[index.index("(") + 1:index.rindex(")")])
CELL = 768
west, north = (min(cell[axis] for cell in index["cells"]) * CELL for axis in (0, 1))
east, south = ((max(cell[axis] for cell in index["cells"]) + 1) * CELL for axis in (0, 1))
overview = np.zeros((3, (south - north) // 8, (east - west) // 8), "uint8")


def save(name, pixels):
    with rasterio.open(squares / f"{name}.webp", "w", driver="WEBP", count=3, dtype="uint8",
                       width=pixels.shape[2], height=pixels.shape[1], QUALITY=85) as image:
        image.write(pixels)


for number, piece in enumerate(index["pieces"]):
    own = [cell[:2] for cell in index["cells"] if cell[2] == number]
    left, top = (min(cell[axis] for cell in own) for axis in (0, 1))
    with rasterio.open(f"out/tiles/{piece}/map.png") as src:
        for column, row in own:
            window = Window((column - left) * 2 * CELL, (row - top) * 2 * CELL, 2 * CELL, 2 * CELL)
            for name, pixels in (("", 1536), ("_far", 384)):
                save(f"{column}_{row}{name}", src.read(window=window, out_shape=(3, pixels, pixels), resampling=Resampling.average))
            u, v = (column * CELL - west) // 8, (row * CELL - north) // 8
            overview[:, v:v+96, u:u+96] = src.read(window=window, out_shape=(3, 96, 96), resampling=Resampling.average)
save("overview", overview)

# Browsers refuse ES modules on file:// pages, so bundle the modules into one classic script.
# Resolve 'three' and 'three/addons/...' to the pinned package through a node_modules folder.
modules = Path("data/build/viewer/node_modules")
modules.mkdir(parents=True, exist_ok=True)
link = modules / "three"
if link.is_symlink() or link.exists():
    link.unlink()
link.symlink_to(three)


def bundle(entry):
    return subprocess.run(["esbuild", viewer / entry, "--bundle", "--minify", "--format=iife", "--target=es2022",
                           "--legal-comments=none", "--log-level=warning"],
                          env=os.environ | {"NODE_PATH": str(modules.resolve())},
                          capture_output=True, text=True, check=True).stdout


with Path("out/map.html").open("w") as page:
    page.write((viewer / "index.html").read_text())
    print("<script>/*", (three / "LICENSE").read_text(), "*/", sep="\n", file=page)
    # The page starts its workers from this text, because it cannot load them from a file either.
    print("const workerCode =", json.dumps(bundle("worker.js")).replace("</", "<\\/"), ";", file=page)
    print(bundle("main.js"), file=page)
    print("const scans =", json.dumps(scans), ";", file=page)
    print('</script><script src="tiles/index.js"></script>', file=page)
