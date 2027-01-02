"""Playing together in public, with a fake Stripe and a fake email service: the switch, sign in, pay, two and three people in a room,
a friend's link, hide, report, a second tab, a block, sign out and delete. On a computer and on a phone.

npm ci --prefix viewer/server
uv run --no-project --python 3.13 --with playwright viewer/tests/together.py
It needs out/site/, from ./scripts/viewer.sh and viewer/site.py. Pictures go in data/together/. Look at them."""

import json
import os
import re
import subprocess
import time
import urllib.request
from pathlib import Path

from browser import INIT, Tester, finish

PORT = 8798
SITE, SERVE = f"http://127.0.0.1:{PORT}", Path(__file__).parents[1] / "server/tests/serve.js"
WALK = "#walk,530121,180062,6,166"
COMPUTER = {"viewport": {"width": 1280, "height": 800}}
PHONE = {"viewport": {"width": 390, "height": 844}, "has_touch": True, "is_mobile": True, "device_scale_factor": 2}
pictures, faults = Path("data/together"), []
pictures.mkdir(parents=True, exist_ok=True)


def post(path, body):
    return json.loads(urllib.request.urlopen(urllib.request.Request(SITE + path, body.encode(), {"Origin": SITE})).read() or "null")


def check(good, what):
    print("ok  " if good else "BAD ", what, flush=True)
    if not good:
        faults.append(what)


class Serve:
    def __init__(self, **settings):
        self.process = subprocess.Popen(["node", SERVE, str(PORT)], env=os.environ | settings, stdout=subprocess.PIPE, text=True)
        self.process.stdout.readline()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.process.terminate()
        self.process.wait()


class Person:
    """One browser of its own, such as another computer. The clock runs at its usual speed, because people meet in time."""

    def __init__(self, tester, name, **options):
        self.name, self.phone = name, "is_mobile" in options
        self.context = tester.browser.new_context(**options)
        self.context.add_init_script(INIT.replace("DETAIL", '"low"').replace("STEP", "33"))
        self.context.route("https://checkout.stripe.com/**", lambda route: route.fulfill(body="Stripe"))
        self.tab, self.errors, self.asked = None, [], []
        self.open_tab()

    def open_tab(self):
        self.tab = self.context.new_page()
        self.tab.on("console", lambda m: self.errors.append(m.text) if m.type == "error" else None)
        self.tab.on("request", lambda r: self.asked.append(r.url))

    def go(self, path):
        self.tab.goto("about:blank")
        self.tab.goto(path if path.startswith("http") else SITE + path)
        self.tab.wait_for_selector("body[data-ready]:not([data-arriving])", state="attached", timeout=90000)

    def menu(self):
        if self.phone:
            self.tab.locator("#open").tap()
        else:
            self.tab.evaluate("page.ui.openMenu()")

    def play(self):
        self.menu()
        self.press("Play together")
        self.tab.locator(".play").wait_for()

    def press(self, text, inside=""):
        button = self.tab.locator(f"{inside} button:visible", has_text=re.compile("^" + re.escape(text))).first
        button.tap() if self.phone else button.click()

    def see(self, text, seconds=15):
        try:
            self.tab.get_by_text(text).locator("visible=true").first.wait_for(timeout=seconds * 1000)
            return True
        except Exception:
            self.look("fault")
            return False

    def look(self, what):
        self.tab.wait_for_timeout(300)
        self.tab.screenshot(path=pictures / f"{self.name}-{what}.png")
        wide = self.tab.evaluate("[document.documentElement.scrollWidth, innerWidth]")
        if wide[0] > wide[1]:
            faults.append(f"{self.name}, {what}: {wide[0]} wide")

    def sign_in(self, email):
        self.tab.locator(".play input").fill(email)
        self.press("Email me", ".play")
        check(self.see("Look in your email"), f"{self.name}: the email is on its way")
        self.look("2-email")
        mail = [m for m in post("/fake", "{}")["mails"] if m["to"] == email][-1]
        self.tab.goto(re.search(r"http\S+", mail["text"])[0])
        self.look("3-link")
        self.press("Sign in")
        self.tab.wait_for_selector(".play hr", state="attached", timeout=90000)

    def others(self):
        return self.tab.evaluate("page.together.people.length")

    def until(self, test, seconds=20):
        for _ in range(seconds * 10):
            if self.tab.evaluate(test):
                return True
            self.tab.wait_for_timeout(100)
        self.look("fault")
        return False


with Tester(SITE) as t:
    with Serve(TOGETHER="off"):
        off = Person(t, "off", **COMPUTER)
        off.go("/" + WALK)
        check(not any(re.search("/account|/play", url) for url in off.asked), "switch off: a visit asks for nothing")
        off.menu()
        off.tab.wait_for_timeout(1000)
        check(off.tab.locator("button", has_text="Play together").count() == 0, "switch off: nothing in the menu")
        off.look("menu")
        check([url for url in off.asked if re.search("/account|/play", url)] == [SITE + "/account"], "switch off: the menu asks once, and loads nothing")
        off.press("About")
        check(off.see("The page sets no cookies"), "switch off: the old text")
        check(not off.context.cookies(), "switch off: no cookie")
        off.go("/?room=abcd2345" + WALK)
        off.tab.wait_for_timeout(1000)
        check(off.tab.locator(".play").count() == 0, "switch off: a link to a room shows nothing")
        check(not off.errors, f"switch off: no errors {off.errors[:3]}")
        off.context.close()

    with Serve():
        ann = Person(t, "computer", **COMPUTER)
        ann.go("/" + WALK)
        check(not any(re.search("/account|/play", url) for url in ann.asked), "a visit without the menu asks for nothing")
        ann.menu()
        ann.tab.locator("button", has_text="Play together").wait_for()
        ann.look("0-menu")
        ann.press("Play together")
        ann.tab.locator(".play input").wait_for()
        ann.look("1-sign-in")
        check(not ann.context.cookies(), "no cookie before the sign-in")
        # The keys go into the field, and not to the map.
        ann.tab.locator(".play input").press_sequentially("1m2h@i")
        check(ann.tab.locator(".play input").input_value() == "1m2h@i" and ann.tab.evaluate("page.ui.open") == "controls", "the field keeps its keys")
        ann.press("Privacy", ".play")
        check(ann.see("Privacy when you play together"), "the privacy text")
        ann.look("privacy")
        ann.press("‹ Back")
        ann.press("Play together")
        ann.sign_in("ann@example.com")
        check("#walk" in ann.tab.url, "the email leads back to the place")
        check([(c["name"], c["httpOnly"]) for c in ann.context.cookies()] == [("london.session_token", True)], "one cookie, out of reach of scripts")
        check(ann.see("Pay £5.00"), "the price")
        ann.look("4-pay")
        ann.press("Pay £5.00", ".play")
        ann.tab.wait_for_url("https://checkout.stripe.com/**")
        post("/fake/pay", "ann@example.com")
        ann.go("/?together=paid" + WALK)
        check(ann.see("Your payment has arrived"), "back from Stripe")
        ann.look("5-paid")
        ann.press("Join a room", ".play")
        check(ann.see("Nobody else is here yet"), "alone in a room")
        ann.look("6-alone")
        ann.play()
        link = ann.tab.evaluate("page.ui.link()")
        check(re.search(r"/\?room=[a-z0-9]{8}#walk,", link), "a link for friends")
        room = re.search(r"room=(\w+)", link)[1]

        # A friend with a phone comes through the link, and is new here.
        bob = Person(t, "phone", **PHONE)
        bob.go(f"/?room={room}{WALK}")
        bob.tab.locator(".play input").wait_for()
        bob.look("1-sign-in")
        bob.sign_in("bob@example.com")
        check(f"room={room}" in bob.tab.url, "the email leads back to the room")
        bob.look("4-pay")
        post("/fake/pay", "bob@example.com")
        bob.go(f"/?together=paid&room={room}{WALK}")
        check(bob.see("Join the room of this link"), "the button for the room of a friend")
        bob.look("5-paid")
        bob.press("Join the room", ".play")
        ann.tab.keyboard.press("Escape")
        ann.tab.evaluate("page.ui.close()")
        check(ann.until("page.together.people.length === 1") and bob.until("page.together.people.length === 1"), "two people see each other")
        bob.tab.evaluate("page.ui.close()")
        names = [p.tab.evaluate("document.querySelector('#together [role]') && document.querySelector('#together div button')?.textContent") for p in (ann, bob)]
        check(all(re.fullmatch("[A-Z][a-z]+ [A-Z][a-z]+", name or "") for name in names), f"made-up names {names}")
        ann.tab.wait_for_timeout(3000)
        ann.look("7-together")
        bob.look("7-together")
        bob.menu()
        bob.press("Play together")
        bob.see("The others here")
        bob.look("8-people")
        bob.press("Report", ".play")
        bob.look("9-report")
        bob.press("Cancel", ".play")

        # A third one.
        cat = Person(t, "third", **COMPUTER)
        cat.go("/" + WALK)
        cat.play()
        cat.tab.locator(".play input").wait_for()
        cat.sign_in("cat@example.com")
        post("/fake/pay", "cat@example.com")
        cat.go("/?together=paid" + WALK)
        cat.press("Join a room", ".play")
        check(cat.until("page.together.people.length === 2") and ann.until("page.together.people.length === 2"), "three people see each other")
        cat.tab.wait_for_timeout(2000)
        cat.look("7-together")
        cat.play()
        cat.see("The others here")
        cat.look("8-people")
        cat.press("Hide", f".play .person:has-text('{names[0]}')")
        check(cat.see("You do not see each other any more") and cat.until("page.together.people.length === 1") and ann.others() == 2, "one person hidden, only for the one who wanted it")
        cat.press("Report", ".play")
        cat.look("9-report")
        cat.press("Follows me", ".play")
        check(cat.see("I look at every report") and cat.until("page.together.people.length === 0"), "one person reported")
        cat.look("10-reported")

        # A second tab of the same account, and then the account somewhere else ends.
        first = bob.tab
        bob.open_tab()
        bob.go("/" + WALK)
        bob.play()
        bob.press("Join a room", ".play")
        bob.until("page.together.joined")
        second, bob.tab = bob.tab, first
        check(bob.see("You play in another tab"), "the first tab says that there is a second one")
        bob.look("11-second-tab")
        check(not bob.tab.evaluate("page.together.joined"), "the first tab stays out")
        bob.tab = second
        check(ann.until("page.together.people.length === 1"), "the second tab is in, and the third person stays away")

        bob.play()
        bob.press("Leave the room", ".play")
        check(ann.until("page.together.people.length === 0"), "left the room")
        bob.press("Sign out", ".play")
        check(bob.see("Everybody who plays pays"), "signed out")
        check(not bob.context.cookies(), "the cookie is gone")
        cat.press("Delete my account", ".play")
        cat.look("12-delete")
        cat.press("Yes, delete it", ".play")
        check(cat.see("Your account is deleted"), "deleted the account")
        check(not cat.tab.evaluate("page.together.joined") and not cat.context.cookies(), "the deleted one is out of the room, without a cookie")
        ann.menu()
        ann.press("About")
        check(ann.see("only if you sign in to play together"), "switch on: the new text")
        for person in (ann, bob, cat):
            check(not person.errors, f"{person.name}: no errors {person.errors[:3]}")
finish(faults)
