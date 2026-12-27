"""Check a pull request that adds or changes models of one place. docs/REVIEWING.md says what is left to a person.

git fetch origin pull/<number>/head
uv run --locked overrides/tools/review.py FETCH_HEAD

It works in data/review/, a copy of main without the pull request. First it only reads the change. It takes the folder
of the place and runs the scripts in the sandbox once nothing suspicious is left. Then it builds the streets around the
place and photographs the models. The last line is the result."""

import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COPY = ROOT / "data/review"
IMPORTS = {"kit", "numpy", "shapely", "scipy", "math", "sys", "json", "struct", "hashlib", "contextlib", "pathlib"}
BANNED = {"eval", "exec", "compile", "open", "input", "getattr", "setattr", "globals", "locals", "vars", "breakpoint",
          "read_text", "read_bytes", "write_text", "write_bytes", "unlink", "rename", "symlink_to", "modules", "load",
          "loadtxt", "genfromtxt", "fromfile", "memmap", "tofile", "savetxt", "ctypeslib", "load_library"}
OPEN = re.compile(r"CC0( 1\.0)?|CC BY(-SA)? [1-4]\.\d( [a-z]{2,3})?|Public domain|(OGL|Open Government Licence) v?[1-3](\.0)?", re.I)
COMMERCIAL = re.compile(r"google|goo\.gl|bing\.|apple\.|here\.com|tomtom|mapbox|esri|arcgis", re.I)
FAULT, LOOK, FINE = "FAULT", "look", "ok"
results = []


def note(state, text):
    """Report one finding. Text of a stranger is printed without control characters."""
    results.append((state, text))
    print(f"{state:>5}  {ascii(text)[1:-1]}", flush=True)


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], check=True, stdout=subprocess.PIPE).stdout


def changed(base, ref):
    """The place and its changed files, as {path: (mode, bytes)}, or None when a file lies outside."""
    names = git("diff", "--name-only", "--no-renames", "-z", f"{base}...{ref}").decode("utf-8", "replace").split("\0")[:-1]
    places = {match[1] for name in names if (match := re.match(r"overrides/places/([a-z0-9-]+)/", name))}
    outside = [name for name in names if not re.match(r"overrides/places/[a-z0-9-]+/(models\.geojson|models/[a-z0-9_-]+\.(py|glb))$", name)]
    for name in outside:
        note(FAULT, f"{name} is not a script, a GLB or models.geojson of a place")
    if len(places) != 1:
        note(FAULT, f"the change touches {len(places)} places, not one")
        return None, {}
    place, files = places.pop(), {}
    for line in git("ls-tree", "-r", "-l", "-z", ref, f"overrides/places/{place}/").decode().split("\0")[:-1]:
        (mode, kind, _, size), name = line.split("\t")[0].split(), line.split("\t")[1]
        if name not in names or name in outside:
            continue
        if mode != "100644" or kind != "blob" or int(size) > 1_000_000:
            note(FAULT, f"{name} is a link, a program or larger than 1 MB")
        else:
            files[name] = git("show", f"{ref}:{name}")
    for name in sorted({name for name in names if name.startswith(f"overrides/places/{place}/")} - set(files)):
        note(LOOK, f"{name} is deleted or was not read")
    if not outside:
        note(FINE, f"{len(files)} files, all in overrides/places/{place}/")
    return place, files


def read_script(name, source, siblings):
    """Look for anything in a script that a model does not need. The sandbox is the real barrier. This finds what to ask about."""
    try:
        text = source.decode("utf-8")
        tree = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        return note(FAULT, f"{name} is not valid Python")
    found = []
    if not text.isprintable() and (odd := [c for c in text if not c.isprintable() and c not in "\n\t"]):
        found.append((1, f"{len(odd)} hidden characters"))
    for node in ast.walk(tree):
        line = getattr(node, "lineno", 0)
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            wanted = [alias.name for alias in node.names] if isinstance(node, ast.Import) else [node.module or "."]
            found += [(line, f"imports {module}") for module in wanted if module.split(".")[0] not in IMPORTS | siblings]
        word = node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else ""
        if word in BANNED or word.startswith("__") and word not in ("__file__", "__name__"):
            found.append((line, f"uses {word}"))
        if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)) and len(node.value) > 60:
            value = node.value if isinstance(node.value, str) else node.value.decode("latin1")
            if max(map(len, value.split()), default=0) > 60:
                found.append((line, "has a long string without spaces"))
    for line, what in sorted(set(found)):
        note(FAULT, f"{name}:{line} {what}")
    if not found:
        note(FINE, f"{name}: {len(text.splitlines())} lines, nothing that a model does not need")


def read_entries(place, files, base):
    """Check the entries that are new or changed, and return them."""
    path = f"overrides/places/{place}/models.geojson"
    try:
        before = {entry["id"]: entry for entry in json.loads(git("show", f"{base}:{path}"))["features"]} if git("ls-tree", base, path) else {}
        doc = json.loads(files[path]) if path in files else {"features": []}
        entries = [entry for entry in doc["features"] if before.get(entry["id"]) != entry]
        gone = set(before) - {entry["id"] for entry in doc["features"]} if path in files else ()
        for key in gone:
            note(LOOK, f"{key} is taken out")
        if not entries:
            note(FAULT, "models.geojson has no new or changed entry")
        others = {entry["id"] for file in (ROOT / "overrides/places").glob("*/models.geojson") if file.parent.name != place
                  for entry in json.loads(file.read_text())["features"]}
        for entry in entries:
            count = len(results)
            read_entry(entry, others)
            if not any(state == FAULT for state, _ in results[count:]):
                note(FINE, f"{entry['id']}: the entry is complete, with {len(entry['properties']['photos'])} photos")
        return entries
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        note(FAULT, f"models.geojson cannot be read: {type(error).__name__} {error}")
        return []


def read_entry(entry, others):
    name, props = entry["id"], entry["properties"]
    if not re.fullmatch(r"local:model-[a-z0-9-]+", name) or name in others:
        note(FAULT, f"{name} is not a new ID of the form local:model-<name>")
    for key in ("file", "far"):
        if key in props and not re.fullmatch(r"models/[a-z0-9_-]+\.glb", props[key]) or key not in props and key == "file":
            note(FAULT, f"{name}: {key} is not a GLB in models/")
    for key in ("source", "reason"):
        if not str(props.get(key, "")).strip():
            note(FAULT, f"{name}: {key} is missing")
    if COMMERCIAL.search(json.dumps([props.get("source"), props.get("photos")])):
        note(FAULT, f"{name}: names a commercial map as a source")
    if not props.get("photos"):
        note(FAULT, f"{name}: lists no photo")
    for photo in props.get("photos", []):
        page = str(photo.get("page", ""))
        if not re.match(r"https://[^\s/]+/\S", page) or not all(str(photo.get(key, "")).strip() for key in ("author", "date")):
            note(FAULT, f"{name}: a photo has no page, author or date: {page[:120]}")
        if not OPEN.fullmatch(str(photo.get("licence", "")).strip()):
            note(FAULT, f"{name}: no open licence for {page[:120]}: {str(photo.get('licence', 'none'))[:40]}")
    if props.get("landmark") or "bridge" in props or "alone" in props and "replaces" in props:
        note(LOOK, f"{name}: landmark, bridge, or alone with replaces. The build does not check its fit, or allows it a higher limit")


def fresh_copy(base, files):
    """Put main and the files of the pull request into data/review/. Its downloads and its Python stay from the last review."""
    COPY.mkdir(parents=True, exist_ok=True)
    for path in COPY.iterdir():
        if path.name not in ("data", ".venv"):
            shutil.rmtree(path) if path.is_dir() else path.unlink()
    subprocess.run(["tar", "-x", "-C", COPY], input=git("archive", base), check=True)
    for name, content in files.items():
        (COPY / name).parent.mkdir(parents=True, exist_ok=True)
        (COPY / name).write_bytes(content)


def run_scripts(place, files):
    """Make the GLBs again in the sandbox and compare them."""
    sys.path.insert(0, str(COPY / "overrides/tools"))
    import preview
    folder = COPY / "overrides/places" / place
    made = {name: COPY / name for name in files if name.endswith(".glb")}
    for path in made.values():
        path.unlink()
    for name in sorted(files):
        if not name.endswith(".py"):
            continue
        try:
            run = subprocess.run([*preview.sandbox(folder), sys.executable, COPY / name], cwd=COPY / "overrides", timeout=120,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                 env={"PYTHONPATH": str(COPY / "overrides/tools"), "PYTHONDONTWRITEBYTECODE": "1"})
        except subprocess.TimeoutExpired:
            note(FAULT, f"{name} runs for more than two minutes")
            continue
        if run.returncode:
            last = run.stderr.decode("utf-8", "replace").strip().splitlines()[-1:]
            note(FAULT, f"{name} stops in the sandbox: {''.join(last)[:200]}")
    for name, path in made.items():
        if not path.exists():
            note(FAULT, f"no script makes {name}")
        elif path.read_bytes() != files[name]:
            note(LOOK, f"{name} differs from what its script makes here. Ask which computer made it")
        else:
            note(FINE, f"{name} is exactly what its script makes")
        path.write_bytes(files[name])


def build(entries):
    """Build the streets around the models, and see whether the build takes the models."""
    points = [point[:2] for entry in entries for point in entry["properties"].get("places") or [entry["geometry"]["coordinates"]]]
    low, high = (tuple(edge(axis) for axis in zip(*points)) for edge in (min, max))
    size = round(max(b - a for a, b in zip(low, high)) + 600)
    area = "{:.0f},{:.0f},{}".format(*((a + b) / 2 for a, b in zip(low, high)), size)
    env, log = os.environ | {"AREA": area}, COPY / "data/build.log"
    corners = {(int(e // 3000 * 3000), int(n // 3000 * 3000)) for e in (low[0] - 300, high[0] + 300) for n in (low[1] - 300, high[1] + 300)}
    raw = COPY / "data/raw"
    needed = [raw / "london.osm.pbf", *(raw / f"lidar-tiles/{kind}_{e}_{n}.tif" for kind in ("dtm", "dsm") for e, n in corners)]
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("wb") as file:
        steps = [["./scripts/download.sh"]] * (not all(path.exists() for path in needed)) + [["./scripts/build.sh"]]
        for step in steps:
            if subprocess.run(step, cwd=COPY, env=env, stdin=subprocess.DEVNULL, stdout=file, stderr=file).returncode:
                last = [line for line in log.read_text(errors="replace").splitlines() if line.strip()][-1:]
                return note(FAULT, f"{step[0]} stops with AREA={area}: {''.join(last)[:300]}. See {log}")
    listed = (COPY / "out/tiles/models.js").read_text()
    lines = log.read_text(errors="replace").splitlines()
    for entry in entries:
        name = entry["id"].removeprefix("local:model-")
        said = "; ".join(line.strip() for line in lines if entry["id"] in line)
        if re.search(rf'\["{name}(-\d+)?"', listed):
            note(FINE, f"the build takes {name}{': ' + said if said else ''}")
        else:
            note(FAULT, f"the build leaves {name} out{': ' + said if said else ''}. See {log}")


def photograph(place, files, front):
    for name in sorted(files):
        if name.endswith(".py"):
            run = subprocess.run([sys.executable, "overrides/tools/preview.py", name, "--map", ".", "--front", str(front)], cwd=COPY,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if not run.returncode:
                print(f"       pictures: {COPY / 'data/preview' / Path(name).stem / 'sheet.jpg'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ref", help="the commit of the pull request, such as FETCH_HEAD")
    parser.add_argument("--base", default="main", help="the branch that it goes into")
    parser.add_argument("--front", type=float, default=180, help="where the front looks, in degrees clockwise from north")
    options = parser.parse_args()
    base, ref = (git("rev-parse", "--verify", "--end-of-options", f"{name}^{{commit}}").decode().strip() for name in (options.base, options.ref))
    os.nice(10)
    place, files = changed(base, ref)
    scripts = {Path(name).stem: name for name in files if name.endswith(".py")}
    for name in scripts.values():
        read_script(name, files[name], set(scripts))
    for name in set(scripts) & (set(sys.stdlib_module_names) | IMPORTS):
        note(FAULT, f"{scripts[name]} has the name of a library")
    entries = read_entries(place, files, base) if place else []
    stopped = any(state == FAULT for state, _ in results)
    if stopped:
        print("       Nothing of the pull request was run.")
    elif sys.platform != "darwin":
        note(FAULT, "only macOS has the sandbox. Go on in a virtual machine, by hand")
    else:
        fresh_copy(base, files)
        run_scripts(place, files)
        if not any(state == FAULT for state, _ in results):
            build(entries)
            photograph(place, files, options.front)
    faults, looks = (sum(state == kind for state, _ in results) for kind in (FAULT, LOOK))
    if faults:
        sys.exit(f"\nRESULT: NOT READY. {faults} fault{'s' * (faults > 1)}.")
    print("\nOnly you can check:")
    for page in dict.fromkeys(photo["page"] for entry in entries for photo in entry["properties"]["photos"]):
        print(f"  - the author and the licence on {ascii(page)[1:-1]}, and that it shows this place")
    print("  - every line of the scripts, the pictures beside the photos, and that there are no logos or names")
    print(f"  - a walk past the models, in {COPY / 'out/map.html'}\n  - the ticked box about the licences in the pull request")
    print(f"\nRESULT: THE CHECKS PASS. {looks} thing{'s' * (looks != 1)} to look at above, and the list for you.")


if __name__ == "__main__":
    main()
