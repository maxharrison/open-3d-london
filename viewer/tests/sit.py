"""Ride a train in the open and a Tube train, seated and then crouched, and look whether the person stays that way until the door.

uv run --no-project --python 3.13 --with playwright viewer/tests/sit.py out/map.html [way of the DLR] [row of the Tube]
It sits down, rides to the next stop, crouches, rides on, gets up and walks out of the door. Takes about two minutes."""

import sys

from browser import Tester, finish

file, way, row, *_ = [*sys.argv[1:], *["out/map.html", "10", "6"][len(sys.argv) - 1:]]
# A train on its way to its second stop.
JOIN = """await page.trains.load(); const T = page.trains, r = T.rows.find(r => r.id === ID), at = r.course.arrivals[0] + 25, begin = Date.now() / 1000; let none;
T.share(() => START + Date.now() / 1000 - begin); const n = Math.round((START - (r.open ? r.start : 0) - at) / r.every); const from = (r.open ? r.start : 0) + n * r.every + at - 1;
T.share(() => from + Date.now() / 1000 - begin); page.travel.stop(); page.ui.close?.();
page.roaming.join(() => ({ row: r.id, number: n & 255, car: 1, x: 0, y: 0, z: 0, facing: 0 }), () => none = true); await until(() => none || T.rider); await pass(40);
return T.rider ? r.stops.length : 0;"""
STOP = "const T = page.trains, k = T.rider.train.stop; await until(() => !T.rider || T.rider.train.stop > k || T.rider.train.standing && T.rider.train.doors === 1, 20000); return [Boolean(T.rider), page.roaming.pose];"
faults = []
for name, number in (("DLR", 128 + int(way)), ("Tube", int(row))):
    with Tester(file, "low", viewport={"width": 600, "height": 400}) as t:
        t.open()
        t.run("until(() => page.surface?.rows.length, 300)")
        if not t.do(JOIN.replace("ID", str(number)).replace("START", "1.8e9")):
            faults.append(f"{name}: no train")
            continue
        for key, pose in (("KeyF", "sit"), ("KeyX", "crouch")):
            t.do(f"key('{key}'); await pass(20);")
            now, text = t.run("page.roaming.pose"), t.run("document.getElementById('act').textContent")
            if now != pose:
                faults.append(f"{name}: {now} after {key}")
            aboard, now = t.do(STOP)
            if not aboard or now != pose:
                faults.append(f"{name}: {now} at the next stop instead of {pose}, aboard: {aboard}")
            print(name, pose, "to the next stop, the button says", text, flush=True)
            t.do("await until(() => !page.trains.rider || !page.trains.rider.train.standing, 9000);") if pose == "sit" else None
        t.do("key('KeyX'); await pass(10);")
        # Out of the nearest open door.
        t.do("""const T = page.trains, { train, car } = T.rider, side = -train.row.stops[train.stop].doors || 1, [door] = train.row.stock.doors(train.row, car); T.rider.x = .5 * side; T.rider.z = door.z;
          await pass(5); T.walk(1.6 * side, 0, 0) ; await pass(5);""")
        pose = t.run("page.roaming.pose")
        if pose != "stand":
            faults.append(f"{name}: {pose} at the door")
        if t.errors:
            faults.append(f"{name}: {t.errors[:3]}")
finish(faults)
