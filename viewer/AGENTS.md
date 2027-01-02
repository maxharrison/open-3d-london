# Engine instructions

Read @README.md first for how this folder works.

Open and finished work is in [PROGRESS.md](PROGRESS.md).

## Instructions

- Draw what the tiles contain. Fix wrong shapes in [Generator](../generator/README.md), not here.
- The page must work offline from a `file://` URL, with no server. `build.py` bundles the modules into one script for this reason.
- Keep the building shader within 16 texture units. Above that, walls do not draw.
- Wrap hex colours in `linear(...)`.
- Let transparent materials keep the larger alpha, as in `shops.js`. The ambient occlusion reads the alpha of the picture.
- Call `prepare(object)` and wait for it before you add something new to the scene. Otherwise the page stands still while it builds the shader.
- Give back geometry and textures that leave the scene. Spread work of more than about 4 ms over several frames.
- Add a switch to `index.js` for a new kind of file, such as `"shops": true`. A page must still work with an older map, and an older page with a newer map.
- People keep old pages open in a room. Keep the 32 bytes of `state.js` and the IDs of vehicles, bikes and aircraft. Send anything new as a message of its own, which old pages ignore.
- Phones use Low. A change must not make Low slower. The goal on Medium is 60 frames a second.
- The page loads nothing from other sites and tracks nobody. It sets a cookie only when somebody signs in to play together. It counts only what its privacy text says.
- An old page can load a newer `play.js`. Keep what `together.js` and `interface.js` give it, or let both work.
- In public rooms, no message may carry words that somebody typed, an email address or the ID of an account.
- Use no brands, logos or real number plates on vehicles. Use reference photos by eye only, never as textures.

## Work with the maintainer

- Commit on a local branch. Do not push, merge or deploy unless you are asked to.
- A new look for the whole map goes live only after the maintainer has seen it. The root `AGENTS.md` says what else needs a yes. Show one sheet with the same views before and after.
- Ask the maintainer before you change the format of the tiles. Change Generator and the page together.
- Never write the secret link of a room, a key or a password into a file or a commit.
- Say what you did not check, such as a real phone, a real controller or a second person in a room.
- Run tests without a window and without sound, and close the browser at the end. Never close a browser that is not yours. Judge sounds by numbers, not over the speakers. Do not wake the display.

## Check a change

Build the page with `./scripts/viewer.sh`. It takes seconds and reuses the existing tiles. To test with another map, copy its `out/` folder with `cp -Rc`, which takes no space, and run `nix develop <repo> -c uv run --project <repo> --locked <repo>/viewer/build.py --page-only` in the folder above `out/`.

Each test is one command from the root. All need Chrome, and end with PASS or a list of faults, except `frames.py`. Put `uv run --no-project --python 3.13 --with playwright` before each:

| Test | What it does | When | Time |
| --- | --- | --- | --- |
| `viewer/tests/modes.py out/map.html` | Walks, cycles, drives and flies everything, on Medium and Low | Every change | 1 minute |
| `viewer/tests/sit.py out/map.html [way] [row]` | Rides the DLR and the Tube seated and crouched | Seats, postures, trains | 2 minutes |
| `viewer/tests/phone.py out/map.html` | Four phone sizes, a tap, a thumb and the buttons to crouch and sit. Pictures in `data/phone/` | The page, menus, touch | 1 minute |
| `viewer/tests/starts.py out/map.html` | Starts walks all over the map and finds falls | Collision, starts, new tunnels or models | 3 minutes |
| `viewer/tests/tube.py out/map.html [row ...]` | Rides each train through all stops and checks the doors | Trains, tracks, stations | 8 minutes, or 1 for a short line |
| `viewer/tests/rail.py out/map.html [way ...]` | Rides each train in the open from end to end | Trains in the open, tracks, platforms | 15 minutes |
| `viewer/tests/meet.py out/map.html` | Looks for trains in the open that run into each other, over an hour of the clock | `surface.js`, `trains.json` | 1 minute |
| `viewer/tests/reach.py out/map.html [station ...]` | Finds the platforms that one can walk to from a street | Platforms, stairs | 5 minutes |
| `viewer/tests/together.py` | Signs in, pays, meets, hides, reports and leaves, on a computer and a phone. Needs `npm ci --prefix viewer/server` and `out/site/`. Pictures in `data/together/` | Rooms, accounts, menus | 2 minutes |
| `viewer/tests/frames.py old.html new.html` | Compares frame times, one page after the other. `--detail low`, `--rounds 4` | Graphics and speed | 1.5 minutes a round |

Then do what no test does:

1. Look at the page. The tests see errors and falls, not ugliness.
2. For driving changes, drive over a kerb, into a wall and across Holborn Viaduct. Try the keyboard and a controller.
3. Once for each release, open the page in Firefox and Safari. No script here covers them.
4. For rooms, run the server on your computer as [README.md](README.md#play-together) describes, and open two pages.

For a change in `server/`, run `npm ci --prefix viewer/server && npm test --prefix viewer/server`. It takes a minute, with a fake Stripe and fake emails.

`browser.py` holds what the tests share. Inside the page, `window.page` has the parts that `map.js` passes to `testHook`. Add a part there when a test needs it. Before you trust a new test, break the page on purpose and see the test fail.

## What has misled us

- On a busy Mac the same page differs by 2 to 5 ms between rounds. Measure old and new in turn, turn the order round, and take medians of four rounds. Do not report a gain that is smaller than the spread.
- On battery Chrome draws only 30 frames a second. Measure on mains power.
- With the display off, Chrome stops sending frames and a test seems to hang. The tests here hold their own clock and go on. `frames.py` needs the display.
- A fault in a small test area is not always a fault of the small area. We once said that nobody falls through the street on the full map, and then 54 of 123 starts fell there.
- A test can skip the hard part. On 6 of 12 Tube tracks no train ever came to the first stop, and earlier tests had boarded elsewhere.
- Test data can be wrong. 5 of 8 falls in one run came from wrong heights in the list of starts. Check a fault by hand before you report it.
- Detail still loads after the first picture, so pictures taken too early differ for that reason. Wait for `data-ready`, and a few seconds more.
- Chrome as a phone has the size and the touch of a phone, but the speed and the memory of a Mac.
- Firefox builds the shaders one after another, so the first visit takes 4 to 6 seconds longer.
- Shop names in OSM can be out of date. In Lamb's Conduit Street it was 5 of 28. A wrong name is not a fault of the page.
