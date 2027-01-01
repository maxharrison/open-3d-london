"""Bundle the viewer, its textures and the small map for offline use alongside out/tiles/."""

import base64
import json
import os
import shutil
import subprocess
import sys
import warnings
from pathlib import Path

import rasterio
from rasterio.enums import Resampling
from rasterio.io import MemoryFile

viewer = Path(__file__).parent / "src"
three = Path(os.environ["THREE"])


sky = Path("data/materials/canary_wharf_1k.hdr")
if not sky.exists() or not sky.stat().st_size:
    subprocess.run(["curl", "-fsSL", "--remove-on-error", "-o", sky,
                    f"https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/{sky.name}"], check=True)

# Pictures for WebGL have to be scripts as well, because a page opened from disk may not read image files into it.
textures = Path("out/textures")
shutil.rmtree(textures, ignore_errors=True)


def script(name, content):
    path = textures / f"{name}.js"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'document.currentScript.picture("{base64.b64encode(content).decode("ascii")}")')


warnings.simplefilter("ignore", rasterio.errors.NotGeoreferencedWarning)
script("sky", sky.read_bytes())
# The wall and roof scans are 1024 pixels wide as well. materials.sh keeps smaller copies beside them.
walls = [path.with_name(path.name.replace("_512", "")) for path in Path("data/materials").glob("*_512.jpg")]
for path in [*Path("data/materials").glob("*_1k.jpg"), *walls]:
    with rasterio.open(path) as src:
        for size in (512, 1024):
            pixels = src.read(out_shape=(3, size, size), resampling=Resampling.average)
            with MemoryFile() as file:
                with file.open(driver="WEBP", count=3, dtype="uint8", width=size, height=size, QUALITY=85) as picture:
                    picture.write(pixels)
                script(f"{size}/{path.stem.removesuffix('_1k')}", file.read())

# The simplest level of the map, for all that is far away.
subprocess.run([sys.executable, viewer.parent / "horizon.py"], check=True)

# The small map, with the buildings and trees.
subprocess.run([sys.executable, viewer.parent / "minimap.py"], check=True)

# Browsers refuse ES modules on file:// pages, so bundle the modules into one classic script.
# Resolve 'three' and 'three/addons/...' to the pinned package through a node_modules folder.
modules = Path("data/build/viewer/node_modules")
modules.mkdir(parents=True, exist_ok=True)
link = modules / "three"
if link.is_symlink() or link.exists():
    link.unlink()
link.symlink_to(three)


contribute = Path("out/contribute/index.html").is_file()

# The page shows the prompt for AI agents from the contributing guide.
prompt = (viewer.parents[1] / "CONTRIBUTING.md").read_text().split("```text\n")[1].split("\n```")[0]


def bundle(entry):
    return subprocess.run(["esbuild", viewer / entry, "--bundle", "--minify", "--format=iife", "--target=es2022",
                           "--legal-comments=none", "--log-level=warning", f"--define:PROMPT={json.dumps(prompt)}",
                           f"--define:CONTRIBUTE={json.dumps(contribute)}"],
                          env=os.environ | {"NODE_PATH": str(modules.resolve())},
                          capture_output=True, text=True, check=True).stdout


with Path("out/map.html").open("w") as page:
    page.write((viewer / "index.html").read_text())
    print("<script>/*", (three / "LICENSE").read_text(), "*/", sep="\n", file=page)
    # The page starts its workers from this text, because it cannot load them from a file either.
    print("const workerCode =", json.dumps(bundle("worker.js")).replace("</", "<\\/"), ";", file=page)
    print(bundle("main.js"), file=page)
    print('</script><script src="tiles/index.js"></script>', file=page)
