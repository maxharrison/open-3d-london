"""Bundle the viewer and textures for offline use alongside out/tiles/."""

import base64
import json
import os
import shutil
import subprocess
import warnings
from pathlib import Path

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

scans = {"guide": image(Path("data/build/street-guide.png"), "png"), "sky": image(sky, "vnd.radiance")}
for path in sorted(Path("data/materials").glob("*_1k.jpg")):
    scans[path.stem.removesuffix("_1k")] = image(path, "jpeg")
# The wall and roof scans at their full 1024 pixels. materials.sh keeps them beside the smaller copies.
for path in sorted(Path("data/materials").glob("*_512.jpg")):
    name = path.stem.removesuffix("_512")
    scans[name] = image(path.with_name(name + ".jpg"), "jpeg")

# Browsers decode a whole image at once, which takes 1 GB for central London. Cut the minimap
# into 512-pixel squares and add an overview at a quarter of a pixel per metre.
warnings.simplefilter("ignore", rasterio.errors.NotGeoreferencedWarning)
squares = Path("out/minimap")
shutil.rmtree(squares, ignore_errors=True)
squares.mkdir()


def save(name, pixels):
    with rasterio.open(squares / f"{name}.webp", "w", driver="WEBP", count=3, dtype="uint8",
                       width=pixels.shape[2], height=pixels.shape[1], QUALITY=85) as image:
        image.write(pixels)


with rasterio.open("out/map.png") as src:
    save("overview", src.read(out_shape=(3, src.height // 8, src.width // 8), resampling=Resampling.average))
    for y in range(0, src.height, 512):
        row = src.read(window=Window(0, y, src.width, min(512, src.height - y)))
        for x in range(0, src.width, 512):
            save(f"{x // 512}_{y // 512}", row[:, :, x:x+512])

# Browsers refuse ES modules on file:// pages, so bundle the modules into one classic script.
# Resolve 'three' and 'three/addons/...' to the pinned package through a node_modules folder.
modules = Path("data/build/viewer/node_modules")
modules.mkdir(parents=True, exist_ok=True)
link = modules / "three"
if link.is_symlink() or link.exists():
    link.unlink()
link.symlink_to(three)
bundle = subprocess.run(["esbuild", viewer / "main.js", "--bundle", "--minify", "--format=iife", "--target=es2022",
                         "--legal-comments=none", "--log-level=warning"],
                        env=os.environ | {"NODE_PATH": str(modules.resolve())},
                        capture_output=True, text=True, check=True).stdout

with Path("out/map.html").open("w") as page:
    page.write((viewer / "index.html").read_text())
    print("<script>/*", (three / "LICENSE").read_text(), "*/", sep="\n", file=page)
    print(bundle, file=page)
    print("const scans =", json.dumps(scans), ";", file=page)
    print('</script><script src="tiles/index.js"></script>', file=page)
