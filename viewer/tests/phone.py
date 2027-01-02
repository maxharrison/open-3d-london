"""The page on phones: nothing hangs over the edge, a tap starts a walk that the thumb steers, and buttons crouch and sit down in a train.

uv run --no-project --python 3.13 --with playwright viewer/tests/phone.py out/map.html
Chrome plays the phone, so this does not replace a real one. Pictures go in data/phone/. Look at them."""

import sys
from pathlib import Path

from browser import Tester, finish

file = sys.argv[1] if len(sys.argv) > 1 else "out/map.html"
SIZES = {"folded": (280, 653), "small": (360, 640), "tall": (390, 844), "sideways": (844, 390)}
# What can be tapped and lies partly outside the screen, unless a list scrolls it in.
OUTSIDE = """[...document.querySelectorAll('button, a, input')].filter(e => e.checkVisibility({ opacityProperty: true, visibilityProperty: true })).filter(e => {
  for (let p = e.parentElement; p; p = p.parentElement) if (/auto|scroll/.test(getComputedStyle(p).overflow)) return false;
  const r = e.getBoundingClientRect(); return r.width && (r.left < -1 || r.top < -1 || r.right > innerWidth + 1 || r.bottom > innerHeight + 1);
}).map(e => e.textContent.trim() || e.id)"""
pictures, faults = Path("data/phone"), []
pictures.mkdir(parents=True, exist_ok=True)

for name, (width, height) in SIZES.items():
    with Tester(file, "low", viewport={"width": width, "height": height}, has_touch=True, is_mobile=True, device_scale_factor=2) as t:
        t.open()

        def look(what):
            t.tab.screenshot(path=pictures / f"{name}-{what}.png")
            if outside := t.run(OUTSIDE):
                faults.append(f"{name}, {what}: outside the screen {outside[:5]}")
            if (wide := t.run("document.documentElement.scrollWidth")) > width:
                faults.append(f"{name}, {what}: {wide} wide")

        look("start")
        t.tab.locator(".row > button:visible").first.tap()
        t.do("await pass(60);")
        look("chosen")
        if not t.run("mode() ?? ''"):
            t.tab.locator("button:visible", has_text="Walk").first.tap()
        if not t.do("return until(() => mode() === 'walk', 6000);"):
            faults.append(f"{name}: no walk after the tap")
            continue
        look("walk")
        # The left thumb drags up, which goes ahead.
        session, x, y = t.tab.context.new_cdp_session(t.tab), width * .2, height * .7
        before = t.run("here()")
        session.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
        session.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y - 60}]})
        t.do("await pass(60);")
        session.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        after = t.run("here()")
        if abs(before[0] - after[0]) + abs(before[1] - after[1]) < 1:
            faults.append(f"{name}: the thumb does not move the person")
        # One button crouches and stands up. In a train another one shows at a seat.
        for want in ("crouch", "stand"):
            t.tab.locator("#low").tap()
            t.do("await pass(20);")
            if (pose := t.run("page.roaming.pose")) != want:
                faults.append(f"{name}: {pose} after the tap to {want}")
        if t.do("""await until(() => page.surface?.rows.length, 2000); const row = page.surface?.rows[0], T = page.trains; if (!row) return false; let none;
            T.share(() => 1.8e9); page.roaming.join(() => ({ row: row.id, number: Math.floor((1.8e9 - row.start) / row.every) - 1 & 255, car: 2, x: 0, y: 0, z: 0, facing: 0 }), () => none = true);
            await until(() => none || T.rider); await pass(60); return Boolean(T.rider);"""):
            for want in ("sit", "stand"):
                t.tab.locator("#act").tap()
                t.do("await pass(20);")
                if (pose := t.run("page.roaming.pose")) != want:
                    faults.append(f"{name}: {pose} after the tap to {want} in the train")
                look(want)
        t.do("page.ui.openMenu(); await pass(20);")
        look("menu")
        if t.errors:
            faults.append(f"{name}: {t.errors[:3]}")
    print(name, "done", flush=True)
finish(faults)
