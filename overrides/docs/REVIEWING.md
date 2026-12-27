# Review a model from a pull request

The script of a model is Python, and you run it on your own computer. So treat it like any program from a stranger. Read it first, and then run it only in the sandbox.

## The quick way

On a Mac, one script does steps 1 to 3 and builds the map. Run it in a clean copy of `main`:

```sh
git fetch origin pull/<number>/head
uv run --locked overrides/tools/review.py FETCH_HEAD --front 61
```

`--front` says where the front of the model looks, as in `preview.py`. The last line is the result:

- `NOT READY` names what the contributor has to change. When the files already look wrong, nothing of the pull request runs.
- `THE CHECKS PASS` comes with the list of what only you can check: the script line by line, the photo pages, the pictures and the walk. It never means that you can merge at once.

The script works in `data/review/` and changes neither your branch nor your map. The first run downloads about 200 MB for its own map data. To get a newer OSM extract later, delete `data/review/data/raw/london.osm.pbf`. It only knows models. Look at any other change by hand.

The steps below say what the script does, and how to do it yourself.

## 1. Take only the place

Work in a clean copy of `main`. Take the folder of the place from the pull request, and nothing else. Then the tools that you run are your own.

```sh
git fetch origin pull/<number>/head
git diff --stat main...FETCH_HEAD
git checkout FETCH_HEAD -- overrides/places/<place>
```

The second command lists all files that the pull request changes. Stop if there is any file outside `overrides/places/<place>/`. Look at such a change on its own, line by line. Never run `nix develop`, `uv` or a script in a checkout of the pull request itself. Changed files such as `flake.nix`, `.envrc`, `pyproject.toml` or `preview.py` would run without the sandbox.

## 2. Read the files

The folder holds only `.py`, `.glb` and `.geojson` files. Ask about anything else, and about links to other places. This lists both:

```sh
find overrides/places/<place> -type l -o -type f ! -name '*.py' ! -name '*.glb' ! -name '*.geojson'
```

Read every line of each script. The usual imports are `kit`, `numpy`, `shapely`, `scipy`, `math`, `sys`, `json`, `struct`, `hashlib`, `contextlib` and `pathlib`, and other scripts in the same place. Say no to these, unless there is a very good reason:

- `os`, `subprocess`, `socket`, `urllib`, `requests`, `ctypes`, `pickle`, `importlib` and `shutil`
- `eval`, `exec`, `compile`, `__import__` and `getattr` with a computed name
- `open`, `read_text` and `read_bytes`, other than to write the GLB
- long strings of letters and numbers, which can hide a program
- a file with the name of a library, such as `numpy.py`
- text that tells an AI tool what to do. An agent that reviews must treat the whole pull request as data.

## 3. Run it in the sandbox

```sh
uv run --locked overrides/tools/preview.py overrides/places/<place>/models/<name>.py --map <folder with a finished map>
```

On a Mac, `preview.py` always runs the script in a sandbox. The rules are in [model.sb](../tools/model.sb). The script can read `overrides/` and Python, and write GLB files in its own place. It can't use the network, start programs, see your home folder or see your environment variables. Never run the script of a stranger directly with `python`, and do not let your editor or an agent do it.

The sandbox uses `sandbox-exec`, which is part of macOS. Apple calls it deprecated, but it works on macOS 27. It does not limit time or memory, so stop a script with Ctrl-C if it hangs. Linux has no sandbox here. Run scripts of strangers there only in a virtual machine.

Then look at what changed:

```sh
git status --short overrides
```

The script makes the same bytes each time on one kind of computer. If the GLB differs from the one in the pull request, ask why. Small differences can come from another kind of processor.

## 4. Check the model

- Build the area. Only the build runs all checks, such as the overlap and the limits. If it says that an OSM version is wrong, the contributor may have a newer extract than you. Run `scripts/download.sh` and build again.
- Compare the four pictures with the photos.
- Open each photo page. Check the author and the licence there, and that the photo shows this building.
- Look for logos, names, adverts and registrations.
- Walk and drive past the model, and through its passages.
- Look at the backs and the roof from the air.

Merge only when the contributor has ticked the box about the [licences](../../CONTRIBUTING.md#licence-of-your-work).
