"""Bundle the viewer and textures for offline use alongside out/tiles/."""

import base64
import json
import os
import subprocess
from pathlib import Path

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
for path in sorted(Path("data/materials").glob("*_512.jpg")):
    scans[path.stem.removesuffix("_512")] = image(path, "jpeg")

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
