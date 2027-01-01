"""Walk, cycle, drive every vehicle, fly every aircraft and get out, on Medium and Low.

uv run --no-project --python 3.13 --with playwright viewer/tests/modes.py out/map.html [E,N,height,bearing]
Takes about a minute. The place needs a road: the default is Whitehall."""

import sys

from browser import Tester, finish

file = sys.argv[1] if len(sys.argv) > 1 else "out/map.html"
place = sys.argv[2] if len(sys.argv) > 2 else "530121,180062,6,166"
NAMES = {"Digit2": "cycle", "Digit3": "drive", "Digit4": "fly"}
# Go ahead for three seconds and return how far that was.
GO = "const a = here(); key('KeyW', true); await pass(90); key('KeyW', false); const b = here(); return Math.hypot(a[0] - b[0], a[1] - b[1]);"
faults = []

for detail in ("medium", "low"):
    with Tester(file, detail) as t:
        t.open("walk," + place)

        def check(what, fine, found=""):
            print(detail, what, "ok" if fine else "FAULT", found, flush=True)
            if not fine:
                faults.append(f"{detail}: {what} {found}")

        check("walk", (gone := t.do(GO)) > 2, f"{gone:.0f} m")
        for code, mode in NAMES.items():
            seen = []
            check(f"start to {mode}", t.do(f"key('{code}'); return until(() => mode() === '{mode}', 3000);"))
            while True:
                name = t.run(f"page.{ {'cycle': 'cycling', 'drive': 'driving', 'fly': 'roaming'}[mode] }.kind")
                if name in seen:
                    break
                seen.append(name)
                gone = t.do(GO)
                check(name, gone > (0 if name == "Air Ambulance" else 2), f"{gone:.0f} m")
                t.do("key('KeyE'); await pass(30);")
            if mode != "fly":
                check(f"get out after {mode}", t.do("key('KeyS', true); await pass(60); key('KeyS', false); key('KeyF'); return until(() => mode() === 'walk', 600);"))
        check("jump with the parachute", t.do("key('KeyF'); return until(() => mode() === 'walk', 600);"))
        check("menu opens", t.do("key('Escape'); return until(() => page.ui.open === 'menu', 300);"))
        check("no errors", not t.errors, t.errors[:3] or "")
finish(faults)
