"""Bundle the viewer and textures for offline use alongside out/tiles/."""

import base64
import json
import os
from pathlib import Path

viewer = Path(__file__).parent
three = Path(os.environ["THREE"])


def image(path, kind):
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/{kind};base64,{encoded}"


scans = {"guide": image(Path("data/build/street-guide.png"), "png")}
for path in sorted(Path("data/materials").glob("*_1k.jpg")):
    scans[path.stem.removesuffix("_1k")] = image(path, "jpeg")

with Path("out/map.html").open("w") as page:
    page.write((viewer / "index.html").read_text())
    print("<script>/*", (three / "LICENSE").read_text(), "*/", sep="\n", file=page)
    for script in (three / "build/three.min.js", three / "examples/js/controls/OrbitControls.js",
                   viewer / "materials.js", viewer / "layers.js", viewer / "controls.js",
                   viewer / "drive.js", viewer / "minimap.js", viewer / "map.js"):
        print(script.read_text(), file=page)
    print("const scans =", json.dumps(scans), ";", file=page)
    print('</script><script src="tiles/index.js"></script>', file=page)
