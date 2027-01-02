"""Bundle the offline viewer. Use --page-only to reuse existing textures, horizon and minimap."""

import json
import os
import subprocess
import sys
from pathlib import Path

viewer = Path(__file__).parent / "src"
three = Path(os.environ["THREE"])

if sys.argv[1:] != ["--page-only"]:
    subprocess.run([sys.executable, viewer.parent / "assets.py"], check=True)

# Browsers refuse ES modules on file:// pages, so bundle the modules into one classic script.
# Resolve 'three' and 'three/addons/...' to the pinned package through a node_modules folder.
modules = Path("data/build/viewer/node_modules")
modules.mkdir(parents=True, exist_ok=True)
link = modules / "three"
if link.is_symlink() or link.exists():
    link.unlink()
link.symlink_to(three)


# The published map has the data of the contribution map.
contribute = sys.argv[1:] == ["--page-only"] or Path("out/contribute/index.js").is_file()

# The page shows the prompt for AI agents from the contributing guide.
prompt = (viewer.parents[1] / "CONTRIBUTING.md").read_text().split("```text\n")[1].split("\n```")[0]


def bundle(entry, form="iife"):
    return subprocess.run(["esbuild", viewer / entry, "--bundle", "--minify", f"--format={form}", "--target=es2022",
                           "--legal-comments=none", "--log-level=warning", f"--define:PROMPT={json.dumps(prompt)}",
                           f"--define:CONTRIBUTE={json.dumps(contribute)}"],
                          env=os.environ | {"NODE_PATH": str(modules.resolve())},
                          capture_output=True, text=True, check=True).stdout


Path("out").mkdir(exist_ok=True)
with Path("out/map.html").open("w") as page:
    page.write((viewer / "index.html").read_text())
    print("<script>/*", (three / "LICENSE").read_text(), "*/", sep="\n", file=page)
    # The page starts its workers from this text, because it cannot load them from a file either.
    print("const workerCode =", json.dumps(bundle("worker.js")).replace("</", "<\\/"), ";", file=page)
    print(bundle("main.js"), file=page)
    print('</script><script src="tiles/index.js"></script>', file=page)
# The pages for playing together are for the website only, and load when somebody opens them.
Path("out/play.js").write_text(bundle("play.js", "esm"))
if contribute:
    folder = Path("out/contribute")
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text((viewer.parent / "contribute/index.html").read_text())
    (folder / "app.js").write_text(bundle("../contribute/map.js"))
