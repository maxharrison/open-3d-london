# Engine

Make the map look good, run fast and drive well. This stream owns `viewer/`.

The page works offline from a `file://` URL. It draws the tiles that the generator writes to `out/tiles/`.

## Files

`build.py` bundles the modules in `src/` with esbuild into `out/map.html`. It also writes the pictures for materials to `out/textures/`, in two sizes. `minimap.py` writes the small map to `out/minimap/`, and `horizon.py` the simplest level of the map to `out/horizon/`. Keep all three folders beside the page.

| File in `src/` | Contents |
| --- | --- |
| `index.html` | The page, and the messages for browsers that cannot draw it |
| `about.js` | The credits, the page that invites people to help, and the addresses of the source code and the article |
| `places.js` | The places on the start screen |
| `updates.js`, `consent.js` | The card for updates by email with the list of what is planned, the privacy text, and the words that people agree to |
| `search.js` | Finds streets and places by what people type |
| `sources.js` | The names of the sites that links can come from |
| `visits.js` | Counts in which squares people are, for the totals of each day |
| `together.js`, `state.js` | Other people in the same room, and the 32 bytes that say where one is |
| `play.js`, `guests.js` | The pages to sign in, pay and go into a public room, in a file of their own, and what the server has to know too |
| `preview.jpg` | The picture that other sites show with a link to the page |
| `main.js` | Entry point |
| `map.js` | Rendering and the start of everything else |
| `detail.js` | The settings Low, Medium and High, and which one suits the computer |
| `pace.js` | Notices when frames stay slow, or are fast again |
| `speed.js` | The speed test |
| `stream.js` | What to load, show and drop, by distance |
| `read.js` | Reads a file as a script, which also works from disk |
| `worker.js` | Unpacks files and builds shapes, away from the page |
| `format.js` | Reads the files that the generator writes |
| `lamps.js` | Finds the windows and shops in packs that are lit at dusk, and turns the felt on their roofs |
| `ground.js`, `buildings.js` | The shapes of the ground and of the generated buildings |
| `far.js` | The simple blocks that stand for distant buildings |
| `horizon.js`, `horizon-shape.js` | All that lies more than 5 km away |
| `grid.js`, `list.js`, `parts.js` | Squares for collisions, growing lists, and boxes for close detail |
| `earth.js` | The free view: moving, turning and zooming by touch, mouse, trackpad and keys |
| `controls.js` | The names of things, the coordinates to copy and the fixed views |
| `interface.js` | Figures, buttons, warnings, the picker and the menu |
| `touch.js` | Walking with two thumbs |
| `pad.js` | Reading a controller, its button names and turning the camera |
| `drive.js` | Driving |
| `cycle.js` | Riding a bike |
| `sound.js` | Opens the sound, or a silent stand-in |
| `bikes/` | The two bike models |
| `vehicles.js` | Vehicle models, handling and engine settings |
| `roam.js`, `person.js` | Walking, the free camera and changing between car, bike, person and plane. `person.js` also seats the person on a bike. |
| `plane.js`, `aircraft.js` | Flight, landing and the two plane models |
| `plane-sound.js` | Propeller, turbine, wind and landing sounds |
| `helicopter.js`, `helicopter-shape.js`, `rotor-sound.js` | Helicopter flight, model and sound |
| `landing.js` | The landing places on the minimap |
| `collide.js` | Ground heights, walls, roofs and the camera's line of sight |
| `models.js` | Hand-made 3D models |
| `trains.js`, `timetable.js`, `train-shape.js`, `train-sound.js` | Trains between underground stations, where they are at any time, their tunnels, and the shapes and sounds of them |
| `rails.js` | Places along a track, for all trains |
| `emu.js` | The electric trains that people can only look at: one builder, and a list of what differs |
| `surface.js`, `surface-shape.js` | Trains in the open: where they are, their shapes, and the tunnels and mouths on their way. `generator/PIECES.md` has the file. |
| `stocks.js` | The measures of each train that people can ride: its cars, doors, seats and walls |
| `minimap.js` | The minimap |
| `names.js` | The name of the road, path or park at the top |
| `street.js`, `furniture.js` | Lamps, signals, benches and all else that stands in the streets, and its models |
| `copies.js` | Draws many copies of a few shapes, with a simpler one from afar |
| `tracks.js` | Rails and sleepers of the railways |
| `sites.js`, `site-parts.js` | Construction sites: hoardings, gates, cabins and machines, and their models |
| `frames.js` | Unfinished buildings: pits, bare floors, columns, cores and scaffolding |
| `cranes.js` | Tower cranes |
| `materials.js` | Shaders and lighting |
| `layers.js`, `roofs.js` | Materials of buildings, roofs and trees |
| `doors.js`, `trims.js`, `squares.js` | Doors, shopfronts, ledges, window surrounds, dormers and chimney pots near the camera |
| `light.js` | The three lights in the Light menu |
| `occlusion.js` | Ambient occlusion, sky, haze and tone |
| `glass.js`, `water.js` | Sky, windows and water shaders |

## Levels of detail

The map is cut into cells of 768 m, and each cell into 16 tiles. [`generator/PIECES.md`](../generator/PIECES.md) describes the files.

| Distance from the camera | Ground | Buildings and trees |
| --- | --- | --- |
| Up to 320 m, or 200 m on Low | Tiles in steps of 1 m, with the street guide | Full, with doors and trims up to 260 m |
| Up to 950 m, 750 m on Medium or 400 m on Low | Tiles in steps of 8 m | Full |
| Up to 5 km, 4 km on Medium or 2 km on Low | The far file of the cell | Simple blocks and one crown for each tree |
| Beyond | The horizon: a point every 64 m, with a picture from above of 8 m a pixel | The blocks that reach 30 m, and a box for each other one that reaches 12 m. Others are in the picture. |

Lamps, benches and the like show up to 350 m from the camera, with fine models up to 60 m. Rails and sleepers show up to 900 m. Up to 100 m the rails are real, and farther off they are painted on the ballast.

Construction sites show up to 700 m, with fine models up to 70 m. A bare frame shows while its cell shows the full version. The far file has a block of concrete in its place. The cranes of the whole map load at the start, because they belong to the skyline. Up to 400 m they are models. Farther off each is a few lines that are never thinner than a pixel and fade instead.

A cell shows its far file until all of its full version is there, and drops the full version again 14% farther out than it loads it. It drops the far file 10% farther out. The horizon stays loaded for the whole map, in squares of 8 by 8 cells, and leaves out the cells that show something better. `horizon.py` makes it from the far files, so the generator does not need to know of it. Its colours of the ground are averages of those in `materials.js`, so change both together. Two workers unpack the files and build all shapes, so that frames do not wait for them.

One material draws all distant ground, except water and structures. It finds the kind of ground in the alpha of the colours. This keeps a tile at one or two draw calls instead of ten.

The depth buffer is reversed and holds floating-point numbers. It keeps surfaces half a metre apart in order at 6 km, while the camera also sees what is 15 cm away. In your own shaders, a larger depth is nearer.

A hand-made model replaces its generated building when the camera comes within 250 m plus four times the model's radius, and goes again 20% farther out. Where a model has a simple file, that one shows beyond this distance, and it is always the solid shape. The walls and roofs of the generated building then count for nothing but the free camera, which stays above them. Without a simple file, the generated building shows from afar, and its walls stop people and vehicles, along with any barriers the model lists. The format is in [`overrides/docs/MODELS.md`](../overrides/docs/MODELS.md).

The houses of ordinary streets come in packs, all those of a square of 96 m in one mesh and one more for clear glass. Each stands for the houses that it holds up to 150 m from the camera on Low, 250 m on Medium and 350 m on High, and goes again 20% farther out. `packs` in `detail.js` has the distances. A worker unpacks them, and `lamps.js` finds out from their shape which panes are one window and what is the room of a shop. So at dusk some windows and all shops are lit, and nothing in the files says so. It writes this into numbers of `finish` that these parts do not need, and `modelMaterial()` reads it only for packs. Beyond that, and for walls and roofs, the generated buildings count, which have the height, colours and windows of the real ones. The page leaves a building out by moving the others together in the list of corners, so that a part of a cell stays one draw call. A plain house has no model at all. Three numbers for each front say where its windows stand, and `wallRuns` in `buildings.js` turns them into bays for the walls, doors, window surrounds and dormers.

A model can have parts that turn, such as the London Eye. `asset.extras.turn` in its GLB file gives a `point` and the direction of the `axis`, the `seconds` of a turn and how many `riders` there are. Materials whose names begin with `turn-` turn with the wheel. Those with `ride-` are the riders, one after the other and all alike. They move along the circle and stay upright, and their glass has no lamps behind it at dusk. The angle follows the clock, so everybody sees the same. Close to such a model the page draws on at rest, more often the nearer it is. The solid shape stands still. A material named `water` keeps its base colour and gets waves and reflections. It has to be flat and level.

## Below ground

A person can walk from the street into a model such as a Tube station. The ground tiles have no triangles where the stairs are, and people walk on the simple file of the model, which has ramps in place of steps. `asset.extras.underground` in both GLB files says that a model goes below ground. Its height 0 is the street.

- A few steps down, daylight gives way to a light of its own, the same at any time of day. A material named `lamp` shines.
- A file that lies wholly below the street, such as a platform, loads when somebody is on the stairs, and shows only to those below ground. The rest of the station loads within 100 m.
- Beside a platform edge, a jump is high enough to climb up from the track.
- Bikes and cars stop at the top of the stairs.

In `models.js`, a simple file with the mark 2 loads only within 1.5 km, so that the stations do not all load at the start.

### Trains

With `"lines": true` in `index.js`, the page loads `tiles/lines.js` when somebody goes below ground. It has one row for each track, in the direction of travel:

```js
[line, direction, [x, y, z, ...], [[from, to], ...], [[station, stop, doors], ...]]
```

- The points are the top of the rails, in metres from the origin of the map, like the places in `models.js`.
- `from`, `to` and `stop` are metres along the track. The page makes the tunnel everywhere but in the gaps between `from` and `to`, where a station has its own. The middle of the train stands at `stop`.
- `doors` is 1 for the right side, -1 for the left and 0 for both.

The place of each train follows from the time alone, as `timetable.js` says. One leaves every 90 seconds, and the doors stay open for 15. Only the trains within 400 m of a person exist. Alone, the page sets its clock so that a train stands at the platform about 25 seconds after somebody comes, and the clock stops in the menu. On a platform the page says where the next train goes and in how many seconds it comes. People who [play together](#play-together) use the time of the server, so they get the same trains, which go on in the menu.

A person walks in through an open door, about in the car, and out again at any station. The place of the person is kept in the frame of the car, so the car carries the person along, and walls, seats and poles are solid there. `train-shape.js` lists them. The doors between the cars stay shut, as in the real trains of the Northern line. **F** or Triangle sits down at a seat, and any step gets up again. A label in large letters says so wherever a seat is in reach, and on a touch screen it is a button. Whoever sits or crouches looks out through their own eyes, at the height of the windows. In each end of a DLR car, two seats look ahead through the windscreen.

Friends in a room see who sits and who crouches. `state.js` packs that into its 32 bytes, so that an older page shows the person standing.

`train-sound.js` makes the sounds of the loudest train: wheels, motors, brakes, and the doors. They are silent in the menu, with the sound off and where there is no sound device. A material named `cap` closes the end of a tunnel in a station. The page takes it away where a track goes on, and leaves it elsewhere.

The trains in the open run at all times, also in the menu. Alone they follow the clock of the computer, and in a room that of the server. `surface.js` draws them, and `trains.js` lets people ride those whose stock in `stocks.js` has an inside. That is the DLR so far. At the end of its line a train goes back, and whoever is in it stays in. Where it goes on into a siding, or to a station that nobody has built yet, the person gets out first. One walks from one body of a car to the other, but not from car to car.

The page draws on while such a train is in view: every frame within 400 m, and less often farther away. On Low and on phones it is 15 pictures a second at most while nothing else moves. It rests when no train is in view or the page is hidden.

The roof of the Tube train is as high as the tunnel allows, so its doors are lower than a person. Whoever goes through one ducks a little.

The doors do not wait. Whoever stands in one goes to the nearer side when it closes. At the end of the line the train says so, and after 27 seconds it puts out who is still in it. It does not stop for a person on the track, who goes back to the platform just before it comes. Trains run only while somebody is on foot below ground, and only the tunnel near the camera exists. A track with stops at only one station, such as a loop, has no trains.

#### Measures of the train

The [TfL 1995 Tube Stock fact sheet, fourth edition](https://foi.tfl.gov.uk/FOI-0838-2122/1995ts%20%28Northern%29%20Fact%20Sheet%20-%204th%20Edition.pdf) gives the 17.77 m body, 250 mm gap, 2.63 m width, 2.875 m height, 11.124 m bogie centres, 770 mm wheels and 703 mm door leaves. Doors hang outside and slide along the sides. A driving car has one single and two double doors per side. Other cars have two of each.

The model keeps the test platform's 980 mm floor above the rails and raises the roof to 3.08 m for headroom. Door positions, window and cab shapes, colours and furnishings are estimates. The shared car has fixed single doors with the cab covering the outermost one. The seat pattern is original.

These Wikimedia Commons photos were visual references only.

- [95 Tube Stock Finchley Central](https://commons.wikimedia.org/wiki/File:95_Tube_Stock_Finchley_Central.jpg), PeterSkuce, 15 September 2012, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- [London Underground 1995 Stock DM interior](https://commons.wikimedia.org/wiki/File:London_Underground_1995_Stock_DM_interior.jpg), Elshad, 18 October 2018, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Settings

**Detail** in the menu has **Low**, **Medium**, **High** and **Auto**. The page remembers a choice. `detail.js` lists what each one draws. Low also draws half the trees, no ambient occlusion and a simpler wall shader, without the rooms and streets in windows. It takes one sample for each pixel in place of four, and smooths the edges in the last pass. Its shadows move only every third frame.

**Auto** starts from the name of the graphics chip. Once all has loaded, it times a few frames, and goes down one setting if they take over 20 ms three times in 10 seconds. After that, eight slow seconds in a row turn off ambient occlusion first, then lower the resolution, and then the setting. If frames take far too long, it begins with the setting. On **Low** the resolution then follows the time of a frame: down to half the pixels each way while a frame takes over 30 ms, and back up in steps when there is room. Text and menus stay sharp. A setting chosen by hand keeps at least one pixel for each point of the screen. If it takes over 50 ms a frame, the page says once that there is **Auto**. After 20 fast seconds all of it comes back, at most twice, so a computer that was only busy does not stay low. Both time the work of a frame. The time between frames says little, because a browser may draw only 30 a second to save power.

## Phones, and when something goes wrong

Without a mouse or trackpad, the page starts on Low with a shorter view, and offers to [walk by touch](#walk) or to look around. A key or a controller brings **Cycle**, **Drive** and **Fly**. The page draws up to the edges of the screen, and `--top`, `--right`, `--bottom` and `--left` in `index.html` keep the buttons clear of the camera and the rounded corners.

`problem()` in `index.html` puts a message over the page, with a button to load it again. It says so when the browser has no WebGL 2, when the page does not start, when its first files are missing and when the browser takes the graphics chip away. After the last one, the page starts again on Low by itself, once. A file that does not load is tried again, less and less often, for as long as it is needed.

## Contribution map

Build it from existing tiles and the OSM extract they were built from. This reuses the minimap and leaves the tiles alone.

```sh
nix develop -c uv run --locked viewer/contribute/build.py
```

Open `out/contribute/index.html` from disk. Click building outlines or model markers, or draw a box to select buildings with centres inside it. Choose one place from the selection to inspect its details and copy a modelling prompt.

The map shows OpenStreetMap footprints within the built cells. Green outlines use the OSM IDs in the model entries. A green marker shows the position of a built model, including structures and models without a matching footprint. Credit comes from the Git author who added the model script or asset. The catalog matches each built model's hash to its source before showing credit and references.

To include open modelling issues, pass a snapshot from the public tracker:

```sh
gh issue list --repo maxharrison/open-3d-london --state open --limit 1000 --json body,url,assignees > /tmp/london-modelling-issues.json
nix develop -c uv run --locked viewer/contribute/build.py --issues /tmp/london-modelling-issues.json
```

Then run `nix develop -c ./scripts/viewer.sh`, which writes the page itself and adds inspection links to the 3D viewer. Online, the page is at `/contribute/` and deploys with the viewer, and its data deploys with the map. Rebuild the contribution catalog when the tiles, OSM extract or issue snapshot change.

## Put the map online

Cloudflare Workers Builds deploys the application from [the public repository](https://github.com/maxharrison/open-3d-london).
Use the repository root, production branch `main`, build command
`bash viewer/cloudflare.sh` and deploy command
`npx wrangler@4.177.0 deploy --config viewer/wrangler.jsonc`. Leave branch previews off.
The build verifies the map version, bundles the page with esbuild and packages
only the HTML, `play.js`, preview picture and security headers. It needs no map download.
It also installs the packages in `server/package-lock.json`, which the deploy command bundles into the Worker.
The existing Worker keeps the email list, visits and multiplayer bindings.

To check a release, match the commit on `main` to the production build in
Cloudflare. Open the live map and start walking. In the network panel, check
that the response for `/v-…/tiles/index.js` includes `X-London-Map: static`.
That header confirms the separate map Worker served the file.

The separate `open-3d-london-maps` Worker serves `/v-*` on the same host.
Its files are immutable for a year. The page selects one version through its
base URL. Keep the current version in `out/maps/` on the Mac so the old page
keeps working during an update. Before publishing a third version, move the
oldest one outside that folder. Pages still using it will need to reload.

For a map change, build or patch the tiles on the Mac and check the result.
Run these commands from the repository root.

```sh
./scripts/viewer.sh
bash viewer/publish-map.sh
```

The script packages the full map with `site.py`, publishes the map Worker and
compares the hosted tile index with the local one. Only then does it change
`viewer/map-version.txt`. Include that file with the map change on `main`.
To roll back, restore the previous version string while its files are still served.
A push alone never regenerates map data.

A new map makes every visitor load its files again. Collect several places for
one release. A change of the page alone needs no new map.

### Release, step by step

1. Merge the finished branches into one branch from `origin/main`. Conflicts are
   almost always in a `PROGRESS.md`: keep both entries.
2. For a new map, copy the changed files over `out/tiles/` and `built.json` over
   the one in `out/`. Write the data of the [contribution map](#contribution-map)
   with the OSM extract of these tiles and fresh issues. Run `./scripts/viewer.sh`.
3. Run `modes.py`, `phone.py` and `starts.py` from [the tests](AGENTS.md#check-a-change),
   and `tube.py` after a change of tracks or stations. Compare a few places with
   the live site by eye, at the same spot. Anything that looks wrong there may be
   wrong on the live site too, so look at both before you blame the change.
4. Look through the commits for keys, private addresses and photos.
5. For a new map, run `bash viewer/publish-map.sh` and commit `map-version.txt`.
6. Push to `main`. Wait for the check "Workers Builds" on the commit.
7. Open the live site on a computer and at phone size, ride one train, open the
   contribution map, and look for errors in the console. Files that are missing in
   the first minute after a new map usually come by themselves.
8. Tell the maintainer in a few plain sentences what is new, with a picture, and
   what is still wrong.

For a local preview of the combined site, run `uv run --locked viewer/site.py`
after the viewer build. Serve `out/site/` locally. The other two commands,
`python3 viewer/build.py --page-only` and `python3 viewer/site.py --page-only`,
build the application against the published map instead.

## Email list

`server/updates.js` is the code on the server, with `server/visits.js` for the [visits](#visits) and the rest for people who [play together](#play-together). Cloudflare runs it for `/updates`, `/updates/leave`, `/visits`, `/play` and `/account`, and also for addresses without a file, which get a 404. It serves the files without it.

The list is in a D1 database. Do this once before the next deploy. The jurisdiction cannot change later, and the privacy text names it.

1. Run `npx wrangler@4.177.0 d1 create open-3d-london-updates --jurisdiction eu`. If it offers to change the settings, say no.
2. Put the `database_id` that it prints in `wrangler.jsonc`.
3. Run `npx wrangler@4.177.0 d1 migrations apply open-3d-london-updates --remote --config viewer/wrangler.jsonc`.

Each row has the address, the choice about multiplayer, the time, the version of the text in `consent.js`, a random token, and whether the address is confirmed. A second sign-up only changes the choice. The rate limit counts by IP address, which the database never gets.

To read the list, or to delete someone who asks:

```sh
npx wrangler@4.177.0 d1 execute open-3d-london-updates --remote --config viewer/wrangler.jsonc --command "SELECT email, multiplayer, time, confirmed FROM updates"
npx wrangler@4.177.0 d1 execute open-3d-london-updates --remote --config viewer/wrangler.jsonc --command "DELETE FROM updates WHERE email = 'ann@example.com'"
```

To try it, run `npx wrangler@4.177.0 d1 migrations apply open-3d-london-updates --local --config viewer/wrangler.jsonc`, then `wrangler dev --local` with the same config. `wrangler dev` watches every file and fails with `spawn EBADF` on the big map, so point `assets.directory` at a smaller copy.

Nothing sends email yet. All rows have `confirmed` 0, because anyone can type any address. Before the first update:

1. Set up a service that sends email, such as Cloudflare Email Service. It needs the paid plan and DNS records for the domain, and a `send_email` binding in `wrangler.jsonc`.
2. Add a page `/updates/confirm?token=…` with a button that sets `confirmed` to 1 by POST, like the page to leave.
3. Send each address one email with that link. Delete the rows that nobody confirms.
4. Send updates only to confirmed addresses. Put `/updates/leave?token=…` in each one, and also in the headers `List-Unsubscribe` and `List-Unsubscribe-Post`, which that page already understands.

## Play together

There are two ways. A [secret link](#the-test-room-with-a-secret-link) leads to a test room. [Public rooms](#public-rooms) are for anybody with an account who has paid once, and are hidden for now.

### The test room with a secret link

This is a test for whoever has the secret link, `https://open-3d-london.maxharrison.me/?play=<secret>`. Without `play` in the address, the page shows nothing of it and opens no connection. From disk it does not work.

The page asks for a name, says what the others will see, and connects to `/play`. All people are in one room, a Durable Object, which takes 32 at most. Ten times a second each page says where its own person is, in the 32 bytes of `state.js`. The room sends everybody one message with the news of the others. Whoever changes the outfit says so once, and the room tells the others, also those who come later. It keeps nothing when they have gone.

`together.js` draws the others 0.18 seconds in the past, between two places that it knows, so that they move smoothly. Their names stand above them and as dots on the small map. **Tab**, or a click on a name, goes to that person. In a room, the row of the menu that copies a link to this place also adds `play`, and says so. A friend then starts at the same spot. The report of a fault never contains it. Each page decides where its own person is. The room only checks that the numbers lie on the map and do not come too fast.

A person in a train says where in which car that is, instead of a direction. The others put them there in their own copy of the train, so friends stand still beside each other at 58 km/h. The page asks the server for the time every ten seconds and trusts the quickest answer. Whoever joins during a trip changes to that clock after getting out. After an update that changes `lines.js`, pages that are still open have other trains until they load again.

Put the secret in place once, after the first deploy with the room. Without it, nobody can play.

```sh
openssl rand -hex 16 | tee /dev/tty | npx wrangler@4.177.0 secret put PLAY_KEY --config viewer/wrangler.jsonc
```

Run it again to end the old link. To switch it all off, run `npx wrangler@4.177.0 secret delete PLAY_KEY --config viewer/wrangler.jsonc`. New people cannot come in from then on, and Cloudflare restarts the room within [about five minutes](https://developers.cloudflare.com/changelog/post/2026-10-30-durable-objects-deferred-code-updates/), which ends it for everybody else. Do not roll back to a version from before the room, because Cloudflare refuses that. To try it on this computer, follow [Email list](#email-list), with `PLAY_KEY=test` in the file `.dev.vars` beside the settings.

### Public rooms

`TOGETHER` in `wrangler.jsonc` is the switch. While it is `off`, the page shows nothing, sends nothing before somebody opens the menu, and then gets an empty answer from `/account`. To see it online anyway, open `/account/preview?key=<PREVIEW_KEY>` once in a browser. A cookie keeps it visible there for 30 days. A new `PREVIEW_KEY` ends that for all browsers.

| File in `server/` | Job |
| --- | --- |
| `switch.js` | Who sees public rooms, and the one condition for who may play |
| `accounts.js` | Sign in with a link in an email, sign out, delete the account. It uses [Better Auth](https://better-auth.com), but none of its routes are open. `send()` is the one place that sends email, with [Cloudflare Email Service](https://developers.cloudflare.com/email-service/). |
| `payments.js` | Stripe Checkout with Managed Payments, and the signed messages from Stripe at `/account/stripe` |
| `lobby.js`, `room.js`, `names.js` | The way into a room, the rooms, and the made-up names |
| `tidy.js` | Deletes old reports, blocks and sign-ins every night |
| `moderate.sh` | Lists reports, and blocks an account |

`lobby.js` checks the sign-in, the payment and the block before it opens a connection. It tries the room in the link of a friend, then the fullest rooms with a place, and then opens a new one. The table `seats` says who is where. A new seat of the same account ends the old one. Each room looks twice a minute whether its people may still be there, so a block or a refund ends a visit within half a minute.

After each message, `payments.js` reads the payment at Stripe again and writes only whether it is good. So messages can come twice or late. A full refund closes the rooms. So does a dispute, until it is won. A payment in test mode opens nothing in live mode. Without all settings of Stripe, nobody can pay and nobody new can play, and all else works.

Whoever hides a person does not see them any more, and the other way round, in every room. A report also hides. To read the reports and to block somebody:

```sh
./viewer/server/moderate.sh reports
./viewer/server/moderate.sh block <the code in the column about>
```

Nothing tells you about a new report, so look often. These secrets are not in the settings: `AUTH_SECRET` with at least 32 characters, `PREVIEW_KEY`, `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET`. Set each with `npx wrangler@4.177.0 secret put <NAME> --config viewer/wrangler.jsonc`. A new `AUTH_SECRET` signs everybody out and forgets the blocks of deleted accounts. Change the other settings in `wrangler.jsonc` only, because each deploy writes them again.

To try it all on this computer, with a fake Stripe and fake emails, build the site and run `node viewer/server/tests/serve.js`.

## Visits

The page counts in which cells of 768 m people are, for how many seconds, and how they travel. `visits.js` keeps the numbers in memory and sends them to `/visits` when the page is hidden. The server adds them to the totals of the day in the table `visits`. No row says anything about one person or one trip.

- `starts` are trips that began in a square, such as at a place of the start screen. They are apart from `visits`, which count only who came in from another square.
- A square counts after a second in it. Nothing counts in the menu, from more than 1.5 km above the map, or after a minute without any change of the view.
- A page from disk and a browser that a program drives (`navigator.webdriver`) send nothing. If a message fails, its numbers are lost and nobody notices.
- The server takes only squares of the map and known ways to travel, and caps every number. Change `COLUMNS` and `ROWS` in `server/visits.js` when the map grows.

Run the migration before the deploy, as for the email list. To read the totals of the last 30 days:

```sh
npx wrangler@4.177.0 d1 execute open-3d-london-updates --remote --config viewer/wrangler.jsonc --command "SELECT square, way, SUM(starts) AS starts, SUM(visits) AS visits, SUM(seconds) AS seconds FROM visits WHERE day >= date('now', '-30 days') GROUP BY square, way ORDER BY seconds DESC"
```

A link such as `https://open-3d-london.maxharrison.me/?from=hn` counts a visit from that site, in the table `sources`. Only the names in `sources.js` count, so add a new one there and deploy before the link goes out. The visit goes in a message of its own, and nothing ties it to the squares. A reload does not count again. To read the totals of the last 30 days:

```sh
npx wrangler@4.177.0 d1 execute open-3d-london-updates --remote --config viewer/wrangler.jsonc --command "SELECT source, SUM(visits) AS visits FROM sources WHERE day >= date('now', '-30 days') GROUP BY source ORDER BY visits DESC"
```

## Test another computer

1. Copy `map.html` with `tiles/`, `horizon/`, `textures/` and `minimap/` to the computer, or open the hosted page.
2. Plug the computer in, and close other programs and tabs.
3. Open `map.html#speed` in a new window of full size. Leave it in front until the table appears, which takes one or two minutes. It shows the time of a frame, those of the page and of the graphics chip alone, and what the files of a view wait for.
4. Press **Copy** and paste the text into a message. The page sends nothing itself.
5. Open the page again without `#speed`. Walk, cycle, drive and fly for a minute each.
6. Look up the memory of the page: in Chrome or Edge under **More tools**, then **Task manager**. Note the figures of the tab and of the GPU process.
7. Write down what you saw: black or missing parts, flicker, stripes, long pauses, and whether the setting that the page chose felt right.

The most useful computers are a Windows laptop with Intel graphics, a Mac with 8 GB of memory, and a computer with an older NVIDIA or AMD card.

## What loads first

The page shows nothing but **Loading…** until the small pictures of 512 pixels are there. Shaders build in the background, and nothing shows before its shader is ready, so the page never stands still for them. Firefox cannot do this. It builds its 28 or so shaders one after another, and the page says **Preparing the graphics** and stands still for about 3 seconds on the first visit. The horizon comes first, because it is small and shows the whole city. Then the files come from near to far, and all those in sight before the rest. **Loading…** goes away once everything within 2.5 km is there. Simple blocks beyond that replace the horizon a moment later. A trip can start as soon as the full cells in sight are complete, while the distance still loads.

From a server, the workers fetch the tiles and cells themselves. As scripts, the page would keep their text for long, which took up to 0.9 GB in a fast flight. From disk, only scripts can read the files.

While a trip waits for its place, the page says **Loading** with the share of the files that are there. It starts once all that is near is there and has been drawn a few times, because the first picture can take seconds on a slow computer. A request that brings no byte for 15 seconds is stopped and asked again.

Three things wait until the first view is complete: the large pictures of 1,024 pixels, the full hand-made models farther away than 400 m plus their radius, and the small map, which waits for a trip.

## Open at a fixed view

Add a camera position to the address to open the page there, such as `map.html#532705,181116,14,-28,60,42`. The numbers are the target's easting, northing and height, then the camera's offset from it in metres to the east, up and to the south. The view settles onto the ground or bridge nearest that height. A location name also works, such as `map.html#bank`, or `map.html#city` for the whole map. All of these skip the start screen.

**Copy a link to this place** in the menu copies such an address. On foot, on a bike and in a car it starts the same trip at the same spot, looking the same way: `map.html#walk,529515,175333,0.8,63,-3` has the easting, northing and height of the feet, the bearing, and how far a walker looks up or down. `#cycle` and `#drive` have no last number. On a phone they walk. From a plane and the free camera, the link opens only the view. In a train there is none. The address is always that of the website, also from a page on disk.

## Light

The menu has three lights: **Clear day**, **Golden hour** and **Dusk**, when about a third of the windows light up. The page starts on **Clear day**, and the start screen has a button for each. `light.js` holds the sun, sky, haze and window lamps for each.

## Interface

`interface.js` draws everything on the page but the picture and the small map.

The number at the top left is how many frames a second the browser shows. The page draws only when something moves, so the number stands still while nothing does. While a place loads, it waits.

The page opens with the start screen, over Tower Bridge. It asks where to go, then how, then with which vehicle. The picture shows the place while you choose, and the ground where a trip would start loads in the meantime. **Enter** twice walks at Tower Bridge. **Esc** goes back one step, and from the list of places to the map with its buttons **Walk**, **Cycle**, **Drive** and **Fly**. With only a touch screen, it offers **Walk** and **Look around freely**.

Beside the list of places is a card that asks people to help. In a narrow window it stands below the list. The right arrow key goes to it, and the left one back. **Show prompt** makes the card grow and show a prompt for an AI coding agent, and the same button then copies it. The card stays open until the page loads again. If the browser does not let the page copy, the prompt is selected instead. The card also links to GitHub and to the article about the map. The menu shows the same card. In its rows with values, such as **Light**, the right arrow key changes the value instead. The build takes the prompt from `CONTRIBUTING.md`, and `about.js` holds the text of the card and both addresses. While `SOURCE` or `ARTICLE` is empty, what needs it does not show.

At the top right is a card for updates by email. In a low window it is one line that opens, and in a narrow one it stands below the card that asks for help. **Tab** reaches it. While it has the focus, the keys belong to it, and **Esc** gives them back. From disk it has no form. `PLANNED` in `updates.js` is the list of what is planned, and has to agree with `ROADMAP.md`.

`places.js` holds the places, with a view and a start for each way to travel. A place that lies outside the map does not show. One with `tube` shows only on a map with trains, and one with `dlr` only where the DLR runs. To add one, start there in every way and look where it puts you.

Above the list of places, and in the menu, is a field to search for a street or a place. What it finds takes the place of the rows below. It works offline. With `"search": true` in `index.js`, the page loads `tiles/search.js` the first time that somebody uses the field, and without it there is no field. `search.js` in `src/` knows short forms such as Rd and Gdns, and does not mind apostrophes, accents or a house number. Words of the district and the kind count too, as in "park road wembley" or "clapham common station". If nothing fits, it allows one wrong letter in a word of four or five letters and two in a longer one, and asks "Did you mean one of these?". The first letter has to be right. The file has no postcodes, and the page says so. On a street, a trip starts at its middle and looks along it, and a walk on a bridge starts on its deck. Elsewhere it starts on the nearest road, or for a walk on the nearest open ground. A search from the menu ends the trip once a place is chosen.

While you travel, the page shows the speed in km/h, the height when flying, and the small map. On the ground it also shows the name of the road, path, square or park at the top. A new name has to last a second, and a crossing keeps the road that you follow. A line at the foot names the main controls. It turns paler seven seconds after the place has loaded, and is clear again after a change. Where the window has no room, the last ones go. A warning shows only while you need it.

**Esc** or Options opens the menu with the whole map, light, camera, sound, all controls and **Back to home**, which ends the trip and opens the start screen. D-pad down opens the picker for **Walk**, **Cycle**, **Drive** and **Fly**. Both work with the pad, the keys and the mouse, and everything stands still while they are open.

While you do not travel, you are in the [free view](#free-view).

Scripts can wait for `document.body.dataset.ready === 'true'`. It is set while the trees, the buildings and all ground for the view are loaded.

## Free view

The free view works like Google Earth.

| Action | Touch | Mouse and trackpad | Keys |
| --- | --- | --- | --- |
| Move | Drag with one finger | Drag | Arrow keys |
| Zoom | Pinch, or double-tap, hold and drag up or down | Scroll, or pinch on a trackpad | **+** and **-** |
| Zoom in at a point | Double-tap | Double-click | |
| Zoom out | Tap with two fingers | | |
| Turn | Twist two fingers | Right-drag to the side | **Shift** and **←** or **→** |
| Tilt | Slide two fingers up or down | Right-drag up or down | **Shift** and **↑** or **↓** |
| Turn north to the top | Tap the compass | Click the compass | **N** |
| North to the top, and look straight down | | | **R** |
| Name what is there | Tap | Click | |
| Copy the coordinates | | Right-click | |

The middle button, or **Ctrl** or **Shift** with a drag, does the same as the right button.

What you take hold of stays under the finger or the pointer. The page looks once, at the start of a gesture, what is there. After that it moves the camera over a level plane at the height of that point. Near the horizon this plane runs away, so a drag goes no farther than 14 times the height of the camera above it. If you take hold of the sky, of a far block or of a tower above the camera, the map moves as if you held a nearer point of the ground.

The camera stays 2 m above the ground and the roofs. A drag that would end in a building takes it over the roof. Zooming in stops before a building. A hand-made model counts as large as the generated building that it replaces.

`earth.js` runs once for each frame that the page draws, and asks for another one only while something moves.

## Controls

The controls follow GTA V. A controller also works, including a PS5 DualSense connected to a Mac by USB or Bluetooth. Press any button after the page loads so the browser can see it. The page names the buttons of what you used last, a PlayStation or Xbox controller or the keys.

These work everywhere:

| Action | Keyboard and mouse | PlayStation | Xbox |
| --- | --- | --- | --- |
| Walk, cycle, drive or fly | **1**, **2**, **3**, **4** | D-pad down | D-pad down |
| Menu | **Esc** | Options | Menu |
| Look around | Mouse, or drag while driving | Right stick | Right stick |
| Look behind | Hold **C** | Hold R3 | Hold RS |
| Change the camera distance | **V** | Create | View |
| Get in, get out, sit or parachute | **F** | Triangle | Y |
| Show the line of controls clearly | **H** | Open and close the picker | Open and close the picker |
| Sound on or off | **M** | In the menu | In the menu |
| Report a fault on GitHub, with the place filled in | **I**, or click the line at the top left | | |

The right stick sets how fast the camera turns, up to 126° a second. The camera slides back behind you after three seconds without input. On foot it does so only while you walk.

## Walk

Choose **Walk** to start on the nearest road, or on the nearest open ground if no road is within 60 m.

**Outfit** in the menu changes your clothes, hair and skin tone. The same outfit carries over to both bikes, the vehicles and the Tube, and friends in a room see it.

| Action | Keyboard | PlayStation | Xbox |
| --- | --- | --- | --- |
| Walk, or steer the parachute | **WASD** or the arrow keys | Left stick | Left stick |
| Run | Hold **Shift** | Hold Cross | Hold A |
| Crouch, and stand up again | **X** | Circle | B |
| Sit down in a train, and stand up again | **F** | Triangle | Y |
| Jump | **Space** | Square | X |
| Free camera, and back | **T** | In the menu, Triangle to go back | In the menu, Y to go back |

On a touch screen, two thumbs walk:

| Action | Touch |
| --- | --- |
| Walk | Put the left thumb anywhere in the left half, and push. Farther is faster. |
| Run | Push past the ring. The knob turns orange. |
| Crouch, and stand up again | Tap **Crouch** |
| Sit down in a train, and stand up again | Tap **Sit down**, which shows at a seat |
| Look around | Drag in the right half |
| Jump | **Jump** |
| Menu, and back to the map | **☰** and **Leave** at the top |

Held upright, the camera sees more above and below, so that the picture is not too narrow.

Choose **Fly** or press **4** to start a flight. **F**, Triangle or Y enters a vehicle if you stand beside it. In the free camera, **E** and **Q** go up and down.

Footsteps follow the pace and sound different on paving, grass, gravel and asphalt. You can also hear your steps in a Tube carriage and the wind under a parachute.

## Cycle

The **Hire bike** has a motor. It starts quickly and rides at 25 km/h. The **Folding bike** has none. It rides at 20 km/h, climbs more slowly and turns tighter.

| Action | Keyboard | PlayStation | Xbox |
| --- | --- | --- | --- |
| Steer | **A** and **D** | Left stick | Left stick |
| Pedal | **W** | R2 | RT |
| Brake, then roll back | **S** | L2 | LT |
| Stop hard | **Space** | R1 | RB |
| Get off, and on again beside the bike | **F** | Triangle | Y |
| Change the bike | **Q** and **E** | D-pad left and right | D-pad left and right |
| Start again | **R** | D-pad up | D-pad up |

The arrow keys also ride. The bike goes over kerbs, pavements, paths and grass. It stops before stairs, water, walls and steep banks. Held up there, it turns on the spot while you steer and pedal. A person who walks and then chooses **Cycle** gets the bike where they stand.

`cycle.js` lists how each bike rides. The legs and arms bend so that the feet are on the pedals and the hands on the bar, wherever a model has them. `bikes/shapes.js` says which parts and points a model needs.

## Drive

Choose a **Small car**, **London bus** or **Grand tourer**, then **Drive** to start on a nearby road.

| Action | Keyboard | PlayStation | Xbox |
| --- | --- | --- | --- |
| Steer | **A** and **D** | Left stick | Left stick |
| Accelerate | **W** | R2 | RT |
| Brake and reverse | **S** | L2 | LT |
| Handbrake | **Space** | R1 | RB |
| Change the vehicle | **Q** and **E** | D-pad left and right | D-pad left and right |
| Start again | **R** | D-pad up | D-pad up |

The arrow keys also drive. The next vehicle appears on the spot. If it does not fit, you keep the current one. The bus needs 4.4 m of headroom and takes wider turns.

Get out, walk back beside the vehicle and press the same button to get in. The vehicle can leave the road and cross pavements, grass and bare ground at the selected level. Open `map.html#holborn` or `map.html#farringdon` and choose **Drive** to drive above or below the same junction.

The handbrake starts a drift, which holds under power until you straighten up. Kerbs slow the car, and pavements and grass drag more than the road. Bridge parapets and piers stop it. Buildings stop the car, and a glancing hit turns it along the wall. Water and the map edge also stop it. The camera moves in when a wall is in its way. Driving mode does not simulate traffic.

While driving, the view reaches 1.6 km. If frames slow down, the map turns off ambient occlusion and then lowers the resolution until driving is smooth again.

## Fly

Choose a plane, then **Fly** to start in level flight above the view. The **Trainer** has a high wing and fixed wheels for slower flights and shorter landings. The **Business jet** cruises faster and needs a longer approach, such as at London City Airport. The [Air Ambulance](#fly-the-helicopter) is in the same list.

The Trainer has a propeller note and the business jet has a turbine note. As either plane picks up speed you hear more air, and on landing you hear the wheels. **M** or **Sound** in the menu mutes all vehicles.

| Action | Keyboard | PlayStation | Xbox |
| --- | --- | --- | --- |
| Dive and climb | **↑** and **↓**, or numpad **8** and **5** | Left stick forward and back | Left stick forward and back |
| Roll | **←** and **→**, or numpad **4** and **6** | Left stick left and right | Left stick left and right |
| Rudder | **A** and **D** | L1 and R1 | LB and RB |
| Faster | **W** | R2 | RT |
| Slower. Brake and reverse on the ground | **S** | L2 | LT |
| Wheels down, up, then automatic | **G** | L3 | LS |
| Flaps: 0°, 15°, 30°, then automatic | **B** | Circle | B |
| Change the plane | **Q** and **E** | D-pad left and right | D-pad left and right |
| Start again in the air | **R** | D-pad up | D-pad up |
| Free camera, and back | **T** | In the menu, Triangle to go back | In the menu, Y to go back |

Let go of everything and the plane flies level and holds its speed. Bank to turn, and pull back to turn tighter. Tight turns and climbs cost speed, and dives gain it. If the stall warning appears, push forward and add power.

The planes roll, loop and fly upside down. Hold the stick to one side for a roll. Pull back at full power for a loop. The trainer and the jet loop best after a dive, and the jet stalls at the top without one. Upside down, push the stick forward a little to hold height, and let go of it to roll back upright.

The large numbers are the speed in km/h and the height above the ground in metres, with an arrow when you climb or sink. They turn orange when you sink too fast near the ground.

To land:

1. Pick a landing place. The small map marks long parks, roads and a bridge in yellow, and names the nearest one. Any long, clear stretch works.
2. Line up with it from about a kilometre away and hold **S** or L2. The plane slows down to the landing speed, which shows below the numbers. In automatic mode the flaps and wheels come out on approach. The jet puts its wheels away again as it climbs.
3. Steer the soft shadow below the plane onto the strip. Ease the nose up a little just above the ground.
4. Keep holding **S** or L2 to brake.

A firm landing bounces. Only a very hard or steep one, a wall or the river ends the flight, and a new one starts overhead.

After a stop, get out and walk around. The same plane waits for you. To take off, hold **W** or R2 and steer with the left stick or the rudder. Pull back gently once the plane is fast enough. To turn round, taxi slowly with the stick to one side. A new press of **S** or L2 after a stop backs up.

## Fly the helicopter

Choose **Fly**, then **Air Ambulance**. The helicopter is based on the Airbus H135, with a four-blade main rotor, an enclosed tail fan and rear medical doors. It starts on the nearest level ground clear of walls, lamps and trees.

| Action | Keyboard | PlayStation | Xbox |
| --- | --- | --- | --- |
| Up and down | **Space** and **Shift** | R2 and L2 | RT and LT |
| Forward and back | **W** and **S**, or **↑** and **↓** | Left stick forward and back | Left stick forward and back |
| Sideways | **←** and **→** | Left stick left and right | Left stick left and right |
| Turn on the spot | **A** and **D** | L1 and R1 | LB and RB |
| Landing view and back | **L** | Circle | B |
| Change the aircraft | **Q** and **E** | D-pad left and right | D-pad left and right |
| Start again | **R** | D-pad up | D-pad up |

The rotor disk tilts to accelerate, bank and brake. Let go and the helicopter carries its momentum before easing into a hover. Use the left and right arrows to move slowly sideways. On a controller, the left stick banks into a turn at speed. Look down with the mouse or the right stick to see what lies below.

Hold **Space**, R2 or RT to spin up and lift slowly off the skids. To land, slow down over a clear spot and hold **Shift**, L2 or LT. The helicopter passes through a low hover and settles as it slows and levels out. Choose a dry, level spot on a street, park, beach, roof or helipad.

Turn on **Landing view** for a steeper view. Near a dry landing spot, two yellow marks show where the skids will rest.

**F**, Triangle or Y gets out on the ground and opens the parachute in the air.

## Small map

The small map shows the static map round you and turns with you, so that ahead is at the top. **N** marks north. On the ground it stays close, and you can scroll over it to zoom. In the air it shows more of the city the higher and faster you fly, with the landing places. Click it to drive from the nearest road to that point.

`minimap.py` cuts the static map of each piece into pictures of each cell, in `out/minimap/`. Keep that folder beside `out/map.html`. It draws the buildings and trees of the finished near files into them, with landmarks in a warmer colour. Nothing covers a road but a light shade of the trees. The far pictures leave out the edges of buildings. The overview also leaves out the trees, and its buildings are fainter.
