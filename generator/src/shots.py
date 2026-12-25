"""Build each small test area and photograph it from fixed views, to compare before and after a change.

Run it with "before", make the change, then run it with "after"."""

import os
import subprocess
import sys
import tempfile
import warnings
from pathlib import Path

import rasterio
from rasterio.errors import NotGeoreferencedWarning

SHOTS = Path("data/shots")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
# The target's easting, northing and height, then the camera's offset from it to the east, up and to the south.
VIEWS = {
    "bank": {"above": "532700,181125,12,-60,260,330", "junction": "532705,181116,14,-28,60,42"},
    "tower-bridge": {"above": "533675,180270,8,-260,170,330", "deck": "533712,180363,3,9,9,-23"},
    "westway": {"above": "525550,181720,25,-200,170,330", "road": "525771,181633,25,-26,9,2"},
    "viaduct": {"above": "532600,180180,6,-120,210,300", "street": "532540,180143,5,-26,8,2"},
    "terrace": {"above": "531000,177450,4,-120,210,300", "street": "530827,177293,5,22,8,12"},
    "park": {"above": "529580,179890,5,-200,300,440", "lake": "529600,179830,3,60,45,-60"},
}
# Hide the controls, and say when the terrain, trees and buildings have loaded.
EXTRA = """<style>body > :not(canvas) { display: none !important }</style>
<script>
// Chrome's clock skips idle time, but the worker that reads the tiles needs real time.
setInterval(() => { let sum = 0; for (let i = 0; i < 2e7; i++) sum += Math.sqrt(i); globalThis.kept = sum; }, 100);
setTimeout(() => console.log(document.body.dataset.ready === 'true' ? 'shot: ready' : 'shot: still loading'), 25000);
</script>"""


def photograph(view, path):
    """Save the built map from one view. Chrome skips idle time, so this takes about two seconds."""
    page = Path("out/shot.html").resolve()
    page.write_text(Path("out/map.html").read_text() + EXTRA)
    try:
        # A busy machine can fall behind Chrome's clock before the map has loaded, so try again.
        for _ in range(10):
            with tempfile.TemporaryDirectory() as profile:
                log = subprocess.run([CHROME, "--headless=new", f"--user-data-dir={profile}", "--no-first-run",
                                      "--window-size=1400,1000", "--hide-scrollbars", "--enable-logging=stderr",
                                      "--virtual-time-budget=30000", f"--screenshot={path.resolve()}",
                                      f"{page.as_uri()}#{view}"], capture_output=True, text=True).stderr
            # Chrome can exit with an error after saving a good screenshot, so go by what it logged.
            if "shot: ready" in log and "written to file" in log:
                return
    finally:
        page.unlink()
    sys.exit(f"{path}: the map did not load\n{log}")


def changed(before, after):
    """Share of pixels that differ visibly."""
    warnings.simplefilter("ignore", NotGeoreferencedWarning)
    a, b = (rasterio.open(path).read().astype(int) for path in (before, after))
    return (abs(a - b).max(axis=0) > 16).mean()


def main(name):
    folder = SHOTS / name
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    for area, views in VIEWS.items():
        subprocess.run(["./scripts/build.sh"], env=os.environ | {"AREA": area}, check=True, capture_output=True)
        for view, camera in views.items():
            shot = f"{area}-{view}.png"
            photograph(camera, folder / shot)
            before = SHOTS / "before" / shot
            if name == "after" and before.exists():
                share = changed(before, folder / shot)
                print(f"{share:7.2%} changed in {area}, {view}")
                rows.append(f"<h2>{area}, {view}: {share:.2%} changed</h2>"
                            f'<img src="before/{shot}"><img src="after/{shot}">')
    if rows:
        page = SHOTS / "compare.html"
        page.write_text("<!doctype html><title>Before and after</title><style>img { width: 50% }</style>"
                        + "".join(rows))
        print(f"Open {page} to compare")


if __name__ == "__main__":
    if sys.argv[1:] not in (["before"], ["after"]):
        sys.exit("Run it with before or after")
    main(sys.argv[1])
