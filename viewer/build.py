"""Bundle the viewer and textures for offline use alongside out/tiles/."""

import base64
import json
import os
import subprocess
from pathlib import Path

viewer = Path(__file__).parent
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

with Path("out/map.html").open("w") as page:
    page.write((viewer / "index.html").read_text())
    print("<script>/*", (three / "LICENSE").read_text(), "*/", sep="\n", file=page)
    for script in (three / "build/three.min.js", three / "examples/js/controls/OrbitControls.js",
                   three / "examples/js/loaders/RGBELoader.js", three / "examples/js/shaders/SAOShader.js",
                   three / "examples/js/postprocessing/Pass.js", viewer / "occlusion.js",
                   viewer / "materials.js", viewer / "roofs.js", viewer / "layers.js", viewer / "controls.js",
                   viewer / "drive.js", viewer / "race.js", viewer / "minimap.js", viewer / "map.js"):
        print(script.read_text(), file=page)
    print("const scans =", json.dumps(scans), ";", file=page)
    print('</script><script src="tiles/index.js"></script>', file=page)
