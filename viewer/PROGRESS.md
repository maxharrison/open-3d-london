# Engine: progress

The next task is first.

- [ ] Draw steps 4 and 5 of the building styles: glass types, then bay windows, balconies, gables, canopies and pilasters. Do not loop over floors in the wall shader. That cost 11 ms. Build close detail in small squares near the camera, with `squares.js`.
- [ ] Draw the styles for tall buildings, once Generator agrees. "Near and far" in `overrides/docs/FACADES.md` on `modeller-towers` has the plan. Start with a trial of balconies and panels in the wall shader, and measure a frame at Canary Wharf.
- [ ] Show a simpler version of a tower with thin ribs in the middle distance, where the ribs shimmer: Euston Tower, and 8 and 100 Bishopsgate. Wider or fewer ribs did not help enough. Modeller can write a third GLB from the same script.
- [ ] Close the gap in the walls of `collide.js`. A rise of 0.5 to 0.6 m neither stops a person nor can be climbed, and the top strip of a sloping wall is missing over part of its length, so the wall is up to 0.35 m too low there. Whoever walks against such an edge ends up below the floor. Modeller found it at King's Cross and cured it in the models of the stations.
- [ ] Look at the final river banks on Generator's tiles for central.
- [ ] Improve materials and trees. Show the maintainer the same views side by side.
- [ ] Compare the frame times of the leafy trees (variant C on the branch `engine-trees2`), the lumps (A) and today's trees on a quiet Mac on mains power, in St James's Park and along The Mall. The maintainer keeps today's trees until the numbers are there, and then chooses.
- [ ] Compare engines. Load the same tiles in WebGPU and in a small prototype outside the browser, and measure frame time, memory and load time. The maintainer decides whether to switch.
- [ ] Lower the peak of memory in a fast, low flight. From disk it reaches 3.6 GB on High, 3.2 GB on Medium and 2.4 GB on Low, and the goals are 3.5, 3 and 2 GB. From a server it is 2.7 GB on High and 1.6 GB on Low. Most of the excess is memory that Chrome gives back only after a rest of ten seconds. It grows with the triangles in a frame and with the arrays that pass through the page.
- [ ] Test every control on a real DualSense, including vibration. The maintainer has only judged the steering.
- [ ] Let the lamps light the ground at dusk. Today only their glass shines.

### Transport models and fleet

- [ ] Consider a black cab with an upright body, an amber taxi lamp, a tall passenger compartment and a tight turning circle.
- [ ] Try a small Thames river bus as the first boat. Use the early Hydrocat as a reference for a low twin-hull boat with a glazed cabin, a rear deck and its own livery. Start with a boat the player steers from Tower Pier, with a visible wake and slow handling near piers. Check clearance under bridges and against banks and piers. Add scheduled passenger trips as a later task if the boat works well.
- [ ] Consider an electric cargo bike, a compact delivery van or a passenger ride on the DLR once its stations and tracks are ready. Each offers a different way to see or move through the city.

### Controls and audio follow-ups

- [ ] Give touch players a way to sit on the Tube. Add controller pan, orbit and zoom to the free map view. Keep the map buttons usable with the same controller.
- [ ] Explain the difference between the free map view and the free camera that returns to a trip.
- [ ] Compare vehicle loudness by ear in the normal follow camera.

### Later ideas for the look

The maintainer chose five changes from two reviews on 2026-12-27. These are the rest, for after the launch.

- Parked cars.
- Light from lamps and shops on the pavement.
- Leafy trees near the camera, after a test of their speed.
- Shop windows and rooms.
- People and parked bikes.
- Garden hedges, fences and bins.
- Larger, calmer paving on squares.
- A sharp shadow map near the camera.
- A calmer river. The two reviews disagree on this one.
- Models of homes with warm single windows. Today all glass in models burns like an office, because the files do not say what a building is for.
- The ornate lamps of The Mall.

## Done

Newest first.

### 2027-01-01: Link a shop to OpenStreetMap, and credit Mapillary

A click or a tap on a shop shows a link to its element on openstreetmap.org, below the link to the contribution map. The About page and the README credit Mapillary for the fronts read from street photos, with the official logo as an inline SVG, made from the white PDF in their press kit.

### 2027-01-01: Write shop names on the fronts

`shops.js` draws the 33,762 names from Generator's `shops_` files on the boards, and a board where the building has none. The letters come from the bold sans-serif font of the device and lie in one picture as distances to their edge, so they stay sharp close up. They fade out towards 150 m, and 60 m on Low. The signs of a cell are cut into squares of 192 m, one draw for each, because a whole cell of Soho cost more on Low. A click on a shop says its name. A map without `"shops": true` loads and draws nothing new.

Checked Oxford Street, Shaftesbury Avenue and Lamb's Conduit Street on Medium and Low, a click, and an older map. Firefox and WebKit loaded the page and drew the signs without errors. Moving 3 cm at a time along Oxford Street, the signs added no flicker. Chrome M5 Metal at 1280 × 800, four rounds in turn on a busy Mac, without and with names: Shaftesbury Avenue 7.0 to 6.6 ms on Low, 9.3 to 9.8 on Medium, 11.0 to 11.1 on High. Oxford Street 7.7 to 6.4, 7.4 to 9.5 and 10.9 to 9.9. Single rounds differ by 2 to 3 ms. Not measured on a phone. The font differs a little between devices.


### 2027-01-01: Open the cockpits and seat a pilot

The Trainer, the Business jet and the Air Ambulance have clear glass, seats, an instrument panel and a pilot in the picked outfit. Friends have one too. The jet and the trainer also have door and panel joints, and all three have a clearer paint. On Low, and for friends more than 60 m away, the glass is dark and the pilot is not drawn. Seats and panels belong to the body of the aircraft and stay in the drawing. The bikes stay as they are.

Checked close views, all three in turn on Medium and Low, the outfit, a jump with the parachute, and friends' aircraft made in the page. No console errors. Landed the helicopter, got out, got in and took off again. Frame times in the air, old against new, four rounds in turn: Low 7.3 to 7.0 ms (Trainer), 7.6 to 7.7 (jet) and 6.0 to 6.7 (Air Ambulance). Medium 11.9 to 12.4, 12.0 to 11.8 and 11.1 to 10.8. The Air Ambulance can be a little slower on Low.

### 2027-01-01: Seat a driver and finish the bus and the tourer

Each vehicle has clear glass, an inside and a driver in the outfit that the player picked, with hands that turn with the wheel. Friends in a room have one too. The driver has no legs and no rucksack, which nobody can see. All parts of an inside make one mesh. On Low, and for friends more than 60 m away, the glass is dark and the inside is not drawn. Plates are blank. Handling, IDs and sounds are the same.

Checked close views of all three, getting out and in, the next vehicle, the outfit, and Detail changed to Low and back while driving. Friends' vehicles were made and posed in the page, without a room server. Frame times at one place on Whitehall, old against new, four rounds in turn on a busy Mac: Low 9.2 to 8.0 ms (Small car), 8.5 to 7.9 (bus) and 9.6 to 7.6 (tourer). Medium 10.1 to 10.8, 10.9 to 9.9 and 10.5 to 10.1. Single rounds differ by up to 5 ms, so this shows no slowdown and proves no gain. Triangles on Low went from 5,500 to 8,100 up to 13,000 to 18,300.

### 2027-01-01: Model one Small car for review

Kept the 3.05 m body, wheelbase and handling. Added clear-coated green paint, an ivory roof, transparent glass, seats, a right-hand steering wheel, seals, panel gaps, mirrors, lights and dished wheels. Blank plates. Chrome counted 14 draws and 13,984 triangles for the sample against 12 and 5,526. The bus and tourer kept their counts. The rest of the fleet awaits review.

Checked the offline build and console, five settled views and three close-ups. Drove across Holborn Viaduct and up the Ebury Street kerb into a wall. A simulated pad drove onto Tower Bridge. No real controller.

Paired Chrome M5 Metal at 1280 × 800, four drives and an aerial turn. Median route times on Low / Medium / High in ms were 9.0 / 11.6 / 11.3 with the existing car and 9.9 / 11.4 / 12.5 with the sample. Median p95 went from 14.6 / 15.9 / 14.9 to 14.6 / 14.7 / 15.8. Reversing the Low visits gave 9.1 to 9.4 ms, p95 13.6 to 14.4. Low parity unconfirmed. Some detail streamed during movement. The separate Medium whole-city turn, with no car on screen, varied from 6.1 to 9.1 ms and from 8.1 to 10.9 on the reverse run. No sustained 60 fps claim.

### 2027-01-01: Give raised kerbs a granite top

From the detailed tile's paired faces, make a 22 cm cap with a bevel, mitred corners, 90 cm joints and a dark gutter. Skip drops below 4 cm and stair risers. Slabs use the existing guide's full angle. Sharp bends and sudden changes of guide direction at junctions remain with Generator. Joint spacing restarts at tile boundaries.

Checked six street views and the Bank junction from above. In 64 detailed tiles the collision arrays matched exactly. On Ebury Street a walk and a turning drive up the kerb gave matching positions before and after. Offline build and Chrome console clean. The stone top sits 1 cm above the pavement with a depth offset. Local slopes can still cut into it.

Alternating Chrome M5 Metal at 1280 × 800 on two walks, two drives and a whole-city turn gave median route times in ms of 8.7 / 9.9 / 10.4 before and 9.0 / 9.5 / 11.7 after on Low / Medium / High. Median p95 changed from 12.0 / 14.2 / 13.1 to 11.8 / 15.0 / 14.9. Some detail loaded during movement. Low parity unconfirmed and High slower. Across 64 tiles with three timed passes, median worker shaping rose from 5.32 to 6.30 ms and p95 from 9.57 to 10.04. Mean retained ground buffers per tile after upload changed from 981 to 955 KiB CPU and 1375 to 1546 KiB GPU, by array size. One additional draw per detailed tile with stonework.

### 2027-01-01: Soften the Thames at a distance

On top of Clear day and roads, fade fine waves as their size falls below a few pixels. Reflect more sky at shallow angles, tint the silt brown-green and confine the bright band to the direction of the sun. The wave scale and reflection changes also affect still water.

Checked seven settled views including Tower Bridge on foot and two aerial directions. In two 60-frame camera moves above Westminster, no green-channel sample in the 128 × 64 water crops exceeded all four neighbours by 18 levels. The largest change between frames was 8 out of 255. This samples two parts of the river only. The offline page matched the benchmark build and had no console errors.

Alternated Low visits on the five daylight routes plus Tower Bridge on foot. Median route p50 / p95 / p99 in ms changed from 9.75 / 13.30 / 16.00 to 8.20 / 12.70 / 16.55. Whole-city Medium varied with visit order. Three pairs gave 7.2 to 10.2, 9.1 to 5.9 and 7.7 to 11.2 ms. No reliable speed gain. Some fine detail loaded during movement.

### 2027-01-01: Model one Small car for review

Kept the 3.05 m body, wheelbase and handling. Added clear-coated green paint, an ivory roof, transparent glass, seats, a right-hand steering wheel, seals, panel gaps, mirrors, lights and dished wheels. Blank plates. Chrome counted 14 draws and 13,984 triangles for the sample against 12 and 5,526. The bus and tourer kept their counts. The rest of the fleet awaits review.

Checked the offline build and console, five settled views and three close-ups. Drove across Holborn Viaduct and up the Ebury Street kerb into a wall. A simulated pad drove onto Tower Bridge. No real controller.

Paired Chrome M5 Metal at 1280 × 800, four drives and an aerial turn. Median route times on Low / Medium / High in ms were 9.0 / 11.6 / 11.3 with the existing car and 9.9 / 11.4 / 12.5 with the sample. Median p95 went from 14.6 / 15.9 / 14.9 to 14.6 / 14.7 / 15.8. Reversing the Low visits gave 9.1 to 9.4 ms, p95 13.6 to 14.4. Low parity unconfirmed. Some detail streamed during movement. The separate Medium whole-city turn, with no car on screen, varied from 6.1 to 9.1 ms and from 8.1 to 10.9 on the reverse run. No sustained 60 fps claim.


### 2027-01-01: Give roads more surface detail

Built on the approved Clear day preset. Reused the earlier street work for stone grain, repairs, wheel wear, worn paint, kerbs and paving. Darkened sunlit asphalt. Removed the trial river highlights after review because they looked like isolated white points. No tile or collision changes.

Compared Golden hour, Clear day and the combined changes including the trial highlights at the five daylight viewpoints below. On the same Mac and routes, median frame times in ms changed from 8.3 / 12.7 / 12.2 to 8.5 / 11.4 / 12.3 on Low / Medium / High. Alternating Low visits gave median p95 of 13.3 to 13.5 ms and p99 of 17.4 to 16.4 ms. Low parity remains unconfirmed. Medium p95 reached 19.3 ms on the bridge. Whole-city Medium went from 8.1 to 9.2 ms. Some detail streamed while moving. Pictures waited for loading to finish. No console errors.

### 2027-01-01: Start in clear daylight

Compared clear sun and softer daylight against Golden hour from Westminster Bridge, Whitehall, Chester Square, Bank and above Westminster. Clear day keeps more shadow contrast and is the approved default. Golden hour and Dusk remain available. The softer variant is for comparison only.

Offline Chrome on M5 Metal at 1280 × 800, four drives and an aerial turn, 20 warm-up steps then 120 measured steps including GPU readback. Median of route medians in ms on Low, Medium and High was 8.5 / 12.7 / 12.2 before, 9.2 / 11.1 / 12.6 clear and 9.7 / 12.3 / 11.4 soft. Clear day on Medium had p95 of 12.9 to 16.4 ms. The Medium whole-city turn went from 9.8 to 8.6 ms. A second Low run alternating order gave 8.7 to 9.0 ms, with median p95 down from 14.5 to 13.5 ms. No sustained 60 fps claim or confirmed Low parity. Some fine detail was still loading during movement. The pictures waited for the queue to empty. No console errors.

### 2027-01-01: Show the destination as soon as a train stops

At Bank the sign went from “To Waterloo in 1 s” to “To Waterloo in 90 s” until the doors were halfway open. Check for the train standing at this stop before showing the next countdown. A train missing from the scene still does not count.

In offline Chrome the solo sign at Bank went straight from 1 s to the destination. With a held shared clock, ten checks at each of 62 departing platforms passed from approach through departure. Sampled departure at 17.25 s after arrival because rounding at exactly 17 s sometimes adds a second.

- 2026-12-31. Split asset generation from the page bundle for deployment. `python3 viewer/build.py --page-only` reuses the existing map, horizon, minimap and textures. Checked a one-cell build, the central London assets with two workers, identical page HTML and an offline Chrome walk with no page errors. Published the existing map as a separate Worker at /v-*. Six hosted assets matched their originals. The Cloudflare build command reproduced the live HTML and headers from a clean folder. The GitHub connection still needs verification.

### 2027-01-01: Friends see each other's outfit

Whoever changes the outfit says so once, in a message of its own. The room keeps it while the person is there, and tells it to those who come later. The 32 bytes of `state.js` stay as they are.

Checked in Chrome on a local room server: two new pages and the page that was live on that day, in one room. Walking, on a bike, for somebody who comes late, and after a lost line, the others wear what they picked. On the older page everybody wears the navy outfit, as before, and its own person does on the new pages. The older room ignores the new message.

### 2027-01-01: Carry walkers across the gap at open train doors

Checked all 74 stops. At 1.62 m from the car centre, 37 passenger doors faced a gap. On the Bakerloo there were seven at Charing Cross, four at Waterloo and four at Embankment. On the Northern there were eleven at Euston, three at Warren Street and two each at Charing Cross, Mornington Crescent, Old Street and Borough. The Jubilee's 88 doors at London Bridge and Waterloo faced raised, fixed screens.

Walking straight through four narrow doorways could drop a person onto the track at Charing Cross, Embankment or Euston. The screens blocked boarding. Extend the open doorway floor to 2.15 m and put a person who turns off the sill clear of the gap. The screens still look closed.

Offline Chrome passed 724 walk and run round trips at 30 and 20 steps per second across all 125 affected doors and all 56 Waterloo & City door positions. Turning either way on each affected sill passed 250 times. All 1,596 closed doors and 1,596 wrong sides refused boarding. All 74 checks of a door closing on a walker left them clear.

### 2027-01-01: Run four cars on the Waterloo & City line

Use the length of each train for the timetable, car positions, doors, collision and platform signs. Keep six cars on every other line. Ignore a request to board a car that no longer exists.

Offline Chrome completed Bank to Waterloo, Waterloo to Bank and London Bridge to Waterloo on the Jubilee line without errors. At both Waterloo & City stops in both directions, the centre and both edges of every passenger doorway faced the platform at the existing stopping point. Across all running lines, 136 simulated friend positions and 136 joins used the right car at rest and in motion. Checked the shared state and viewer locally without a room server.

### 2027-01-01: Keep walks from the Thames off the platforms below Embankment

When looking for dry ground from the river, skip a floor more than 3 m below the target if a street lies above it. Starts with a known platform still use their own height.

In offline Chrome the menu and key 1 both put all three river starts on dry ground instead of a platform. All five Battersea and Warren Street checks passed with the corrected street heights. All 916 starts over tunnels and stations passed with a short run. Four runs descended more than 2.5 m after starting. All four did the same before the change and ended on dry floors.

### 2027-01-01: Bring trains to lone walkers at short first stops

Show a train as its trip begins even within 150 m of a lone walker. Set the solo clock once for the nearest platform and let it run between trains. With a held clock, two trains served each of 74 platforms. The longest first wait for open doors was 27.1 s. Two clients agreed at all 666 samples of a shared clock.

In offline Chrome all 12 rides reached all 74 stops and let the rider off without errors. Ten passed the platform checks apart from small gaps at some sills. Both Waterloo & City rides failed the door check twice. The first and last cars extend past the platforms at Bank and Waterloo, as does one more door at Waterloo. The middle cars worked. Train length and platforms are unchanged.

### 2026-12-31: Draw each step on foot and in flight and load fine ground ahead

The walk and flight loops queued the next step before the draw. That step often found a draw pending and skipped the next picture. Queue the draw first. Ask for visible fine ground half a second ahead, capped at 80 m. Decode Base64 natively where available and send 16-bit indices for meshes below 65,536 vertices. On 168 meshes the indices fell from 7,729,548 to 3,864,774 bytes with identical values and collision data.

Run [frames.py](frames.py) on two offline pages as described at the top of the file. On London, Chrome 159, Apple M5, Medium, 1280 × 800, four visits each in both orders against 49f4ce14 gave these averages. Each visit measures actual draws over 240 moving steps after 20 warm-up steps. Frame cost includes GPU readback. The interval counts time between draws. Memory sums renderer and GPU RSS at the end of the route.

| View | Frame p50 / p95 / p99 before → after (ms) | Interval p50 / p95 / p99 before → after (ms) | First view (ms) | Memory (MiB) |
|---|---|---|---|---|
| Walk | 15.1 / 19.7 / 21.6 → 12.2 / 14.1 / 14.7 | 33.0 / 34.5 / 39.6 → 16.5 / 17.9 / 20.0 | 592 → 462 | 1793 → 1731 |
| Drive | 12.0 / 14.4 / 16.6 → 11.6 / 13.9 / 16.9 | 16.5 / 19.6 / 27.0 → 16.6 / 18.5 / 23.0 | 716 → 540 | 1809 → 1777 |
| Fly | 14.9 / 17.2 / 18.2 → 12.5 / 14.2 / 15.2 | 33.3 / 34.4 / 35.9 → 16.5 / 18.0 / 20.9 | 924 → 698 | 1939 → 1923 |
| Whole map | 9.9 / 12.4 / 13.6 → 10.9 / 13.2 / 14.2 | 16.6 / 17.7 / 17.9 → 16.6 / 17.8 / 18.1 | 417 → 313 | 1035 → 984 |

The whole map cost about 1 ms more per draw. Driving p99 cost rose 0.3 ms. No interval exceeded 50 ms in the paired baseline or final runs. Draws waiting for detail fell from 25.5 to 13.5 while driving and from 27 to 15.2 in flight, even as flight drew 240 pictures instead of 125. A separate check of 1,038 draws found no uncovered cells or missing ground underfoot. Checked 12 pictures, the console and pause and resume on the browser clock. The full offline build matched the tested page byte for byte.

Left out occlusion queries, weaker WebP quality, less frequent shadows, shorter ranges for small objects and skipping checks on distant tiles. None gave a consistent gain worth the cost or visual change.

### 2026-12-31: Bring the contribution map into the viewer

Added a menu link, camera return link, full-screen map, street search, selection panel and mobile bottom sheet. The prompt stays folded until opened. The footprint total comes from the catalogue build.

Rebuilt the viewer and bundled the contribution page against the existing catalogue. Checked the footprint count from distinct IDs. Tested offline in Brave at desktop and phone widths, including search, drawing an area, credit, copy, removing places and returning to the same view of St Paul's. Checked an automatically generated building too. Local preview only.

### 2026-12-31: Add the local contribution map and building inspection

The contribution map uses the existing minimap, 542,217 OSM footprints, and 502 built model entries with verified source files and Git credit. Click buildings or box-select an area, choose one place, then copy a prompt with its OSM IDs, British National Grid coordinates and the contribution rules. Both pages link to the same place. The catalog reads requested and in-progress states from open modelling issues. The public snapshot contained none.

Rebuilt with `nix develop -c ./scripts/viewer.sh`. Checked offline Chrome for selecting and removing buildings, drawing an area, copying the prompt, mobile layout, and opening the right place from clicks on St Paul's and a generated building in the 3D viewer. Checked the locally packaged `/contribute/` route with its content security policy and exercised the issue parser with sample requests and claims.

Borough progress is a follow-up. Count distinct building footprints within the map's coverage and show the covered denominator for each borough.

### 2026-12-30: Name the helicopter Air Ambulance

The Fly picker and guides use Air Ambulance. The red model carries only generic markings.

Rechecked the Small car on Holborn Viaduct, over a 15 cm kerb and against a wall. A simulated Xbox pad drove on Tower Bridge Road and flew the helicopter. In two 100-frame samples per build, the whole-city median was 1.7 to 1.9 ms before the transport changes and 1.8 ms after. While driving it was 3.7 to 4.2 ms before and 4.0 to 4.2 ms after.

### 2026-12-30: Model the air ambulance and improve helicopter flight

The Air Ambulance replaces the four helicopters in the Fly picker. The H135 model has a curved windscreen, four main blades, an enclosed tail fan, rear doors and reflective bands. It uses our own red livery. Older helicopter IDs in a room show the air ambulance.

Rotor tilt now drives horizontal thrust. The helicopter carries momentum and uses opposing tilt to settle into a hover. Lift changes with rotor angle, height near the ground and forward speed. Takeoff and landing pass through a low hover. The landing view marks the model's skid contact points. In flight the blade beat stays steady while its sound responds to load.

Checked in offline Chrome with a Whitechapel rooftop approach, a low hover, skid touchdown and reboarding. Checked aircraft switching and the keyboard controls. A simulated Xbox pad took off and opened the landing view. The Web Audio check measured a steady 26.5 Hz blade beat in hover and climb, with more rotor sound under load and silence when muted or paused. A physical controller and a listening pass are still open.

In two 100-frame samples per build, median CPU frame time went from 2.7 to 2.9 ms before to 1.6 to 2.5 ms after in the whole-city view. While driving the Small car it was 2.7 to 2.8 ms before and 2.7 to 2.9 ms after.

### 2026-12-30: Add three helicopter models

The Fly picker adds the blue and ivory Executive, the yellow Urban utility and the red Rescue alongside the original bubble-cabin helicopter. All four share the same handling, landing guides and rotor sound. Switching between them keeps the current position.

In offline Chrome, picked each model, took off, landed with the skid guides and got back in after walking. Also switched models on the ground and in the air. The console had no errors.

In two 100-frame samples per build, median CPU frame time was 1.6 ms at the worktree base and 1.7 to 2.2 ms with the transport changes in the whole-city view. While driving the Small car it was 3.5 to 3.6 ms at the base and 3.5 to 3.8 ms with the changes.

### 2026-12-30: Simplify helicopter controls and finish the audio pass

**W/S** moves the helicopter forward and back, **A/D** turns, **Space/Shift** rises and descends, and the left and right arrows move it sideways. The first takeoff teaches auto-hover. **F** and its controller equivalent are for boarding, getting out, parachuting and sitting. **4** or the Fly menu starts a flight.

Footsteps respond to the ground and work inside the Tube. The parachute adds wind. The folding bike tyre and Tube door warning are louder. Checked the keyboard layout, contextual **F** and Web Audio in offline Chrome. The simulated Xbox pad drove the car, lifted the helicopter and opened its landing view. The loudness check used Web Audio measurements. A physical controller and a listening pass are still open.

### 2026-12-30: Remove the sports car and add plane audio

The Small car is the default. Drive also offers the London bus and Grand tourer. The remaining vehicle IDs stay fixed for rooms with an older viewer. The Small car has a painted rear window surround and rubber seal. Both bikes have mounted rear lamps, both planes have bands on their wings, and the rucksack has dark binding.

The Trainer has a propeller note and the Business jet has a turbine note. Both add wind and landing sounds. On an aircraft switch the outgoing sound fades, and all vehicles pause audio in the menu, when muted and while the tab is hidden. The silent stand-in no longer tries to resume.

Checked in offline Chrome by cycling the road fleet and viewing the updated models from behind. Drove the Small car along Tower Bridge Road, across the upper deck of Holborn Viaduct, over a 15 cm kerb and into a wall. Measured Web Audio while travelling, muting, pausing and switching between the helicopter and plane in both directions. Forced the audio device to be unavailable. A simulated Xbox pad drove the Small car with RT, lifted the helicopter and opened its landing view with B. Physical Xbox controllers and vibration were not tested.

One matched pair of 100-frame CPU samples against the worktree base gave a whole-city median of 1.5 ms before and 1.4 ms after, and 2.8 ms in both runs while driving the Small car.

### 2026-12-30: Audit travel controls and audio

Read the bindings for the keyboard, mouse, controller and touch in each mode. Checked travel switching, driving with a simulated DualSense, both bikes, flight actions, walking and jumping, the free camera and the map controls in offline Chrome. On an emulated phone, two thumbs walk and look, Jump lifts the walker, and a pinch zooms the free view. In the free map view the controller selects travel modes but its sticks do not move the camera.

Measured the Web Audio output during car and bike travel, hovering and a Tube ride. The car, both bikes, helicopter and train fade in the menu and when muted. Switching straight from the helicopter to the Trainer leaves the rotor audible. The silent audio fallback for the car and bikes produces an unhandled rejection. The two planes, walker, parachute and free views produce no audio on their own. See the follow-ups above. The checks used a simulated controller and an emulated phone.

### 2026-12-30: Refine the people and vehicles

The London bus sets the style with a curved roof, recesses around the glass, folding door seams, amber displays and a rear number plate. The cars have satin paint, rounded matte tyres and deeper lamp housings. The sports car is burgundy and has a lower rear wing. The hire bike has a braced basket, mudguards and a hire number.

The player's folded hood, straps and fabric folds show from the following view. **Outfit** offers three jackets, hairstyles and skin tones on one skeleton. The choice carries between walking, riding in the Tube and cycling. Other players in a room saw the navy outfit until 2027-01-01.

**Fly** offers the Trainer, Business jet and helicopter. The jet uses automatic flaps and wheels unless the pilot chooses a setting. The helicopter has finer cabin frames, visible seats, a more detailed hub and rounded skids. **L** or Circle opens a downward view with marks for the skids over dry ground.

The controller check found that the street search cache hid the button-label function. Renaming the cache restored the controller labels and let driving continue when a pad was connected.

Checked the offline build in Chrome with both bikes mounted, all three outfits, a change inside a Tube carriage with a held clock, the bus from the follow camera in daylight and at dusk, the flight picker and manual gear and flaps, and a helicopter takeoff and landing using the skid guides. Drove on Tower Bridge Road and the upper deck of Holborn Viaduct, over a 15 cm kerb and into a wall. The car stopped at the wall and stayed outside it. A simulated DualSense drove 59 m on Tower Bridge Road. No physical controller was available. The console had no errors on the checked paths after the fix.

In two pairs of 100-frame CPU samples, the whole-city median was 2.1 to 2.4 ms before and 2.3 to 2.4 ms after. While driving the bus, it was 5.1 to 5.5 ms before and 5.3 to 5.8 ms after.

### 2026-12-29: A wider tunnel in tight curves

The page makes its tunnel up to 35 cm wider on each side where a track turns more than about 90 m of radius allow, as in version D between Embankment and Charing Cross with 52 m. A collar round each end of it hides a slit where the tunnel of a station lies a little beside it.

Checked by numbers along all 12 tracks with trains in version D: a car stays at least 22 mm clear of every wall that the page makes, but for four places right beside a station, where the curve begins at its mouth. There the station has to end its own tunnel sooner. A ride through the tightest curve shows no wall in the car.

Between two tracks, the line on the platform says where a train goes on: "Trains end here · Euston: other side". The start at Clapham Common leads along the side where trains end.

Checked with the shared trains on the tiles of version C: the whole line both ways with a held clock, all 13 stations each way with a floor at every open door. Four stops in WebKit and three in Firefox, and a ride on an emulated phone.

One large picture that does not come no longer keeps the others small.

### 2026-12-29: Ride the same train together

The place of each train now follows from a timetable and the clock. In a room the clock is that of the server, so two people get into the same train, stand beside each other and get out together. **Tab** to somebody in a train goes into the same car. Doors no longer wait, and trains no longer stop for a person on the track. See **Trains** and **Play together** in the README.

Checked in Chrome, with two pages on a local server:

- Both clocks differ by 16 ms, and both pages show the same trains. At 58 km/h the other person stays at the same place in the car to the millimetre.
- All 13 stations both ways: the car carries the person there, the doors open towards the platform, and there is a floor.
- Doors that close on a person, a person on the track, the end of the line, the menu during a ride, a lost line, a clock that jumps, and somebody who was away for longer than the trip.
- Ten others in one car, at 60 frames a second on an M5.
- The timetable of all 12 tracks with trains in version D of the tiles. Trains are at least 289 m apart.

Not checked: Firefox and Safari, a phone, a controller, the sounds by ear, a real network, and a ride on the tiles of version D.

Left over: a person who sits is seen standing, and people do not bump into each other. Alone, a second train at the same station can take 90 seconds instead of 20, so on a platform the page counts down to the next one.

### 2026-12-29: Phones with Android, and one test of all that is new

- The way back of a phone, such as a swipe from the edge, left the page in the middle of a walk. It now opens the menu, goes on to the start screen, and only from there off the page.
- The keyboard covers the lower half of the screen, so a tap on the search field gives the field and what it finds the whole screen. The panel of a room makes way.

Checked together: the phone, the link, the search with the file of the generator, the sources and the rooms, on the live tiles of version C.

- In Chrome, eight views as on the live site. 200 streets from the search, where each walk starts in the street and runs along it. 492 starts and returns above the tunnels without a fall. 15 links there and back.
- An emulated phone at 360 by 640, 412 by 915 and 800 by 360 points: the way back at each step, the search on the start screen and in the menu, and in a room.
- In Firefox and WebKit, the search, the start at the Tube and the link. One of each in the same room, each with a search and a walk.
- The checks of the server for the email list, the visits and the sources.
- With a held clock, walks to 239 other streets from the search. In 238 the person stands on the street, with no roof overhead, no wall in the way and nothing of the Tube. In Lombard Court a building stands over the alley. In 232 the person looks along the street to 15 degrees, and in all 239 they can run on.

Open: no real phone was tested. If one of the large pictures fails six times, the rest of them stay small until the page loads again.

### 2026-12-29: Count which sites visitors come from

A link such as `/?from=hn` counts one visit from that site in the new table `sources`: day, source and visits, and nothing else. Only the names in `sources.js` count. README.md says how to read the totals, under "Visits". The page about the map tells people.

Checked with `wrangler dev --local`: 16 messages, of which only the known names count, the limits, and all earlier checks of the visits and the email list. In Chrome, Firefox and WebKit a link counts once and the name leaves the address. A reload, an unknown name, a driven browser and a page from disk count nothing.

### 2026-12-29: Play together with a secret link

Whoever opens the page with the secret link can give a name and see up to 31 other people walk, cycle, drive and fly. See **Play together** in the README. Without the link nothing changes.

Checked with `wrangler dev` and Chrome, with two windows and 30 pretended people in one room:

- 60 frames a second on an M5, at 1100 × 700.
- Others are 1.8 m behind on foot, 0.8 m on a bike, 5 m in a car and 10 m in a plane, which is the 0.18 seconds.
- The room refuses a wrong secret, another site, the 33rd person, numbers off the map and a flood of messages.
- A person of an unknown kind does not break the page of the others.
- Going to somebody works from the start screen, while walking and while flying, and on a page the size of a phone.
- Without the link the page opens no connection, and from disk it shows nothing. When the line breaks, the trip goes on alone, and the page connects again by itself.
- In WebKit, with the security headers of the site, four others show. The email list and the visits work as before.

Not checked: a real phone, a controller, Firefox, walking in Safari, a slow line, and the live server.

Left over: everybody looks the same, and a car disappears for the others when its driver gets out.

### 2026-12-29: Search for a street or place

A field on the start screen and in the menu finds 39,000 streets, squares, parks, stations, sights, pubs and areas by name, without any other service. README.md says how under "Interface". The generator writes the names to `tiles/search.js`, and a map without that file shows no field.

Checked on the tiles from Clapham Common to Euston: 55 ways to type a name, 3 to 8 ms for each key. 31 trips from the search, on foot, by bike, by car and by plane. The keys, the mouse, the menu during a walk, postcodes, a file that does not come, and a map without the file. The start screen still fits in a window of 620 pixels. It works in Chrome, Firefox and WebKit.

Also 28 names with a mistake, such as "tottenam court road" and "claphan comon", in at most 44 ms, and ten bridges. Then with the first file of the generator: the same names, and 40 streets drawn from those with the least certain bearing. In 39 the person starts in the street and runs along it. The other one is a short close.

Open: no real phone was tested, only its size and touch in Chrome. A word that only sounds alike, such as Gloster for Gloucester, finds the wrong street. A walk to Hungerford Bridge, which carries only trains, starts on one of its piers.

### 2026-12-29: A link to this place

**Copy a link to this place** in the menu copies a link that opens the page at the same spot with the same view, and starts the same trip on foot, on a bike or in a car. README.md has the form under "Open at a fixed view".

Checked: 21 links there and back, nine of them in streets above the Tube line and seven below ground, on foot, by bike, by car and from above. Spot, height and view are the same to 10 cm. Links with missing or wrong numbers show the whole map. A second link in the same tab opens too. On a phone a link to a car walks. Copying works in Chrome, Firefox and WebKit.

Open: the link does not say which car or bike it was. From a plane it opens the view and no flight.

### 2026-12-29: A better first minute on a phone

- On a small phone, such as one of 375 by 667 points, **☰** opened the menu and closed it at once, because the click after the touch hit **Continue** below. It stays open now.
- Upright, the start screen shows five places in place of three. The paragraph about the goal is left out there, as in low windows.
- The first lines say that cycling, driving and flying need a computer.
- The line about the two thumbs stays until somebody has touched the screen, and not only for seven seconds.
- While the place of a trip loads, the buttons and hints of the map are gone. Sideways, "Loading 96%" lay on the button **Walk**. This is so on a computer too.

Checked with an emulated phone in Chrome, at 360 by 640, 375 by 667, 390 by 844 and 667 by 375 points: the start, a walk with the thumbs, the menu and **Leave**, also with the other thumb down. On slow lines, a walk begins 17 seconds after the page opens at 4 Mbit/s, and 45 seconds at 1.5 Mbit/s.

Open: no real phone was tested.

### 2026-12-29: Start at the Tube in sight of the trains

A walk from **Tube at Clapham Common** began on the pavement, and straight on led down the steps and up again to the other side. It now begins below, in front of the last stairs. The tracks are in sight, and **W** alone leads down to the platform and along it, beside the benches.

Checked: in Chrome from disk and at 20 Mbit/s, where it starts after 2 seconds and the full station comes 15 seconds later, and in Firefox and WebKit. A train comes. The helicopter still starts in the street above.

### 2026-12-29: Nobody falls through the street into the Tube

Modeller saw people fall from Oxford Street into the tunnel at the start of a walk. For a moment the ground of the street was gone, and the tunnel was the only floor left. Three things took the ground away.

- On a small map, the page moves to a view of all of it once everything is there. It did so even while a trip was starting. Now it waits.
- Coming back from the free camera far away, and a change of **Detail**, load the square under the person again. On the full map, 54 of 123 people above a tunnel fell after the first, and 32 of 123 after the second.

While the ground is missing, nothing lower than a step counts as a floor, so a person stays where they are. A trip starts only once its ground is there. Somebody just under the street is put back on it.

Checked on the tiles from Clapham Common to Euston, at 489 spots every 50 m along both tracks and at 723 spots above halls and platforms. Nobody fell through the street in any of these:

- 1,701 starts from the start screen, each with a short run, on High and Low.
- 1,212 starts with **1**, **2** and **3** after looking around, with getting out of the car or off the bike, and 189 from an address.
- 723 returns from the free camera, 558 of them while the ground was missing, and 723 changes of **Detail**.
- 246 starts with four frames a second and a slow processor. 200 starts at 20 Mbit/s and 63 at 4 Mbit/s.
- 175 starts below ground stay there. Modeller's own case holds in 30 of 30.

In 25 of these tries nothing started. In 19 no road was near, which the page says, and at 4 Mbit/s 6 were not done after 30 to 40 seconds. With more time, the slow spots started in 8 to 22 seconds.

The full ride both ways in Chrome, 13 stations each way, once with a held clock and once in real time, with a floor at every open door. Four doors at Old Street and Borough have a gap to the platform that the sill covers. Street to street in Firefox and WebKit. From the pavement to a platform and back at Bank, Moorgate, Angel, Euston and Clapham Common. On Low, a picture in the street takes up to 0.5 ms more than on the live map at Bank junction and at most 0.2 ms elsewhere, and 4.3 to 4.8 ms on the platforms.

Open: beside the open stair at Euston, E529536 N182713, a person can run over the edge and drops 3.4 m onto the steps. A real controller and a real phone are not tested.

### 2026-12-29: No standing still after choosing Walk

A visitor wrote that the page froze when they chose Walk, and that loading it again helped. Which browser it was is not known. Four causes were found, by visiting the page as a new person with slow lines, slow graphics and requests without an answer.

- One request without an answer held the page up for ever, if it was the list of models, the sky or one of the 29 first pictures. Those of the tiles took two minutes. Now each is asked again after 15 seconds, and the trip starts after 16 to 18 seconds.
- On slow graphics (Chrome in software) the person appeared, and then the page stood still for 7 to 16 seconds for the first picture of the place. That time now passes before the trip starts. What is left after the start is 3 seconds at most.
- During the wait the page said only "Loading…" in small letters over a still picture. Now it shows a share that grows, in the middle, and says after 15 seconds that this can take a minute.
- After a wait of more than about five seconds, the browser refuses to lock the mouse, and moving it does nothing. The page now says "Click to look round with the mouse".

A controller with a stuck button also stopped the page for ever, and after using a controller the first click on the start screen was lost. Going back to the start screen during the wait now cancels the trip.

Checked in Chrome with 50, 10, 4 and 1.5 Mbit/s, with a processor six times slower, with software graphics, lost graphics and a tab that sleeps, and as a new visitor in Firefox and WebKit. All starts but Battersea on foot, which was so before, are as they were. Not checked: a real Windows computer.

### 2026-12-29: Walk about in the train

A person walks into the train from the platform and about in the car, stands or sits, and walks out at any of the nine stations from Clapham Common to Bank. The train has the shape of the real ones, from `northern-train`. It starts at **Tube at Clapham Common** on the start screen, which shows only on a map with `lines.js`. The maintainer has agreed to `lines.js` and to the mark 2.

Checked: the whole way there and back, with a floor at every open door of every car at all stops, on both sides, and at least 9 m of platform beyond the train. The trip from street to street in Chrome, Firefox and WebKit. At 20 frames a second the person stays at the same place in the car to the millimetre. Against walls, seats, poles, doors and ends, and jumping, at 58 km/h. Holding the doors, staying on to the end, a line with doors on both sides, the free camera, the menu and leaving by every key. A picture takes 2.4 ms on High at Stockwell. In curves the tunnel lies a little farther out, and with passengers a car stays clear of the wall, if only by 6 mm in the tightest one of 95 m near Borough.

The doors are lower than a person, and the tunnel leaves no room for a higher roof, so people duck in the door. The windows have glass, and the train has sounds, which are also silent where they have to be: in the menu, in the air, with the sound off, and without a sound device. At the last stop the page says that the train ends there, beside the doors and inside. A fake controller walks in, sits down and looks round.

Open: a real controller and a real phone are not tested. In the loop at Kennington, a curve of 65 m, a car would touch the wall by 8 cm, so no train may run there before the tunnel is wider in curves. Trains cannot start at a platform yet, as a line that ends in a station needs.

### 2026-12-29: A first train ride, as a trial

On the test tiles of the generator, a person takes the Northern line from Clapham Common to Clapham North and back. README.md has the form under "Trains".

Checked in the test area: the whole trip from street to street in Chrome, Firefox and WebKit, 64 seconds in the train, without errors. The way back, getting out before the doors close, the menu during a ride, a person on the track, and leaving by every key work too. A picture takes 2.9 ms on a platform with two trains and 2.7 ms in the tunnel on High. The starts on foot and by car on the full map are as before.

Open: there is no sound, no glass in the windows and nobody else. A real controller is not tested. A train appears 230 m before its stop, in the dark of the tunnel. The tracks come from a test script. The generator has to write them, and `overrides/` has to leave out the black ends of the tunnels.

### 2026-12-28: Walk into a Tube station, as a trial

At Clapham Common a person walks from the street to the platform and back, on the test tiles of the generator. README.md has the form under "Below ground". Nothing of it is on the live map.

Checked in a test area: down through all three doors, and up again. On both sides, a person who falls onto the track climbs back. The camera stays inside the rooms in seven narrow places. The platform looks alike by day, at golden hour and at dusk. A picture takes 2.1 ms on the platform and 2.8 ms in the street on High. It works in WebKit too. The starts on foot and by car on the full map are as before.

Open: the model has a hole beside the last stairs and open ends of the tunnels. Every simple file loads at the start, which is too much for all stations. Bikes and cars stop at all three doors, and Firefox works too.

### 2026-12-29: Count where people go

The page counts in memory in which cells people are and for how long, by way of travel, and sends it to `/visits` when it is hidden. The database keeps only the totals of each day. README.md has the rules under "Visits", and the page about the map tells people. The email list is unchanged.

Checked with `wrangler dev --local`: 24 kinds of bad messages are refused and leave nothing in the database, numbers are capped, and all of the email list works as before. In Chrome, Firefox and WebKit the totals are what was walked, driven and looked at. Nothing counts twice when the page is hidden again or closed. A driven browser and a page from disk send nothing, and without a server the page goes on.

Open: the free camera counts as the way that it was opened from.

### 2026-12-28: Models with a wheel and with water

`models.js` turns the parts of a model that its file marks, for the London Eye, and draws a material named `water` like the lakes. [README.md](README.md#levels-of-detail) has the form. Models without these names look as before, to the pixel.

Checked with the first files of the Eye: after 56.25 seconds, which is one capsule farther, the picture is the same again, and the capsules stay upright. At rest the page draws 11 pictures a second from 60 m, 3 from 150 m, one from 400 m and none from 900 m. A pool with a wall shows waves and mirrors the building behind it.

### 2026-12-28: A helicopter

**Fly** also offers a light helicopter. `helicopter.js` has the same functions as `plane.js`, so `roam.js` changes between them. The keys ask for a speed and not for a force. So it hovers when nobody touches them, and nobody has to learn to balance it. The rotor counts as round for walls, and what lies in the streets does not stop it.

Checked at the 14 places of the start screen: it stood on open ground at each, took off, stopped by itself and came down softly. It landed on flat roofs, the helipad of the Royal London Hospital, a street and the beach at Bankside, and a person got out and in again. It refused the roof of St Paul's, the edge of a roof and the river. It slid along a slanted row of houses, and a hard hit started it again above. A flight of 40 seconds at 220 km/h had no frame over 50 ms on High and Low. The three planes start as before.

It also flew in Firefox and WebKit, without a sound device and with the sound off. Phones and tablets do not offer it. The maintainer has flown it. The controller was a simulated one.

### 2026-12-28: Six styles for towers

The wall shader draws the six styles for tall buildings of [FACADES.md](../overrides/docs/FACADES.md): bands, stacks, frame, panels, fins and sheet. A facade gets a ninth value for it, `tower`: `[style, colour, every, share]`. Without it nothing changes, so today's map looks the same. The style goes for all floors above the ground floor and for all sides that have windows. It counts in bays of about 3 m, whatever the bays of the building are. The glass of a tower also has its own colour, light or dark, and not only a tint.

Checked in a copy of the map with the 63 towers of Modeller, by day, at dusk, close up, from 900 m and on Low. Places without towers are the same to the pixel. With the styles on and off in turns in one page, on the real tiles, they take up to 0.2 ms a frame on High and on Low.

Beyond about 1 km the blocks of the far files show the colours of the towers, but not the pattern. The colour of a block has to be the average of the style, or a tower changes as one comes closer. The generator writes these averages. Its tiles agree with the test map in all 121 parts of the 62 towers that both have.

### 2026-12-28: Loading goes on after a dropped line or a lost worker

A file that failed four times was never asked for again, so after a line that dropped for ten seconds a place stayed empty and no walk could start there. Now the page goes on trying, less and less often, also for hand-made models. It says "Trying again…" meanwhile.

The browser can end a worker without a word when memory runs out. Then nothing loaded any more, and the page said "Loading…" for ever. Now the page asks its workers for a sign of life every 5 seconds while something waits. After about 20 seconds without one, it starts a new worker and asks for the files again. Modeller found this in a long test.

Checked with a server that failed for 30 seconds: the place is complete within 5 seconds after that. After the end of either worker, a walk starts within 27 seconds. A line of 0.8 Mbit/s does not count as a lost worker.

In a very long test by Modeller, with hundreds of jumps in one page, loading stopped although both workers lived. So no job may take more than two minutes now. After that the file is asked for again. Checked by swallowing the answers of eight jobs: before, no walk ever started, and now one does after 124 seconds.

Problems left: what hung in that long test is not known yet, nor whether a phone ends workers.

### 2026-12-27: Walk on phones and tablets

`touch.js` gives the left thumb a stick where it lands, and lets the right one look around. **Jump** is at the lower right. The menu, **Leave** and the small map stand at the top, clear of both thumbs. The start screen offers **Walk** and **Look around freely**, and says that the rest is for computers. A key or a controller brings the rest at once.

Checked in Chrome with real touches of two fingers at five sizes of phones and tablets, upright and sideways, and in WebKit without pointer lock, as on an iPhone, with single pointer events. Turning the phone during a walk works. Over five minutes and 1.1 km of running, the memory stayed level. The page holds about 110 MB of textures and up to 150 MB of shapes on the graphics chip. The desktop looks and works as before.

Problems left: no real phone has tried it. Only one can show the frame rate, the heat, the edges of the screen, the swipe at the left edge with which Safari goes back, and whether the memory is enough.

### 2026-12-27: Slow graphics chips

The first Windows laptop, with Intel Iris Xe and 2,139 by 1,201 points, drew only 10 to 12 frames a second on Low. Four changes help it:

- In Auto, the resolution follows the time of a frame, down to half each way. `pace.js` measures only after the graphics chip has done all older frames, and also works where one frame takes over a second.
- Low takes one sample for each pixel and smooths the edges in the last pass, moves its shadows every third frame, and reaches less far. All settings draw near surfaces first.
- Files that arrive cause at most one frame each 100 ms.
- Whoever chose a setting by hand that takes over 50 ms a frame reads once that there is Auto.

The speed test now also shows the pixels, the page and the graphics chip apart, half the resolution, and what the files wait for.

Checked on a Mac, which takes 23 to 37% less time on Low at that size, and in SwiftShader, where a frame at Bank went from about 4.5 s to 0.6 s. A chip slowed down by drawing the last pass many times goes to half within seconds, holds there and comes back.

Problems left: not yet tested on that laptop. Its views took 5 to 36 s to load, which no test here repeats.

### 2026-12-27: Nets on scaffolding that one can see through

The nets on unfinished buildings looked like solid white and green walls. Now the frame and the scaffolding show faintly through them. They hang in sheets of 2.4 by 4 m with seams, and most cover only a part of a side. They are one see-through mesh for each cell, blended like the glass of models, so the same look holds at all distances.

Checked at Canning Town and in the City, close and far, by day, at golden hour and at dusk, and in Firefox and WebKit.

A net that fills a screen of 2400 by 1370 pixels costs 0.6 ms a frame on High, and one at 180 m 0.1 ms.

### 2026-12-27: Construction sites and tower cranes

`sites.js` draws hoardings, gates, cabins, diggers, lorries, materials and heaps from the new files `sites_<col>_<row>.js`, with the parts that Modeller made. `frames.js` builds what is not finished from the outline: a pit, bare floors, columns, a core, scaffolding and nets. Finished floors are ordinary buildings. `cranes.js` draws all cranes of the map from `cranes.js` in the tiles. Older tiles without these files still work.

Hoardings, frames and cranes are solid. The gates are shut, so a person gets in only where a line of hoardings stops short, as it did 1 m from a house at Canning Town. Generator has repaired that.

Checked on Generator's first areas at Canning Town, in the City and at the Euston works, by day, at golden hour and at dusk, and in Firefox and WebKit. The hoardings stop a person at 7,486 of 7,488 points. A frame costs at most 0.5 ms more on High and 0.2 ms on Low, which is within the noise. That holds with 595 cranes too, as many as the whole map has, spread by chance round Canning Town. All starts with the older tiles work as before.

Checked on the whole map london-7b too, with 593 cranes, 48 km of driving after 81 km on london-7, and flights right across it without a slow frame. Sites, cranes and tracks together cost at most 0.5 ms.

White cranes were lost before a bright sky, so from afar they are 60% darker.

Problems left: the hoist on a frame is only a plain shape. Nothing moves.

### 2026-12-27: Railway tracks

`tracks.js` draws rails and sleepers from the new files `tracks_<col>_<row>.js` of the generator. A flat band on the ballast has them painted on it, and its shader knows how much of a pixel each one covers, so they do not flicker from afar. Within 100 m real rails stand on it. In a road only the rails show. Ballast and platforms are two new surfaces of the ground. Older tiles without them still work.

Checked on Generator's first areas at Bollo Lane and Waterloo: plain tracks, switches, a level crossing, a viaduct, platforms and the approach to the station. A person and a car cross them.

Sleepers are half as bright again since the page starts at golden hour. In the shade they looked the same as the ballast.

Problems left: the Underground has no third and fourth rail yet, and there are no signals, fences or overhead lines.

### 2026-12-27: Models are solid as they look

The simple file of every model is now its solid shape, as the guide for models says. Before, only bridges and models that stand on their own did so. In the others, such as King's Cross, Euston and Paddington, people walked among the walls of the generated building that the model replaces, and sank into the platforms. Those walls and roofs are now left out.

At 14 stations a person can now walk where the model is open: 25,000 m2 at Paddington in place of 104, 52,000 in place of 6,000 at Waterloo and 21,000 in place of 1,800 at King's Cross.

A walk now also waits for the simple models near its start, which load before all else there. At 5 Mbit/s it could begin before them, and put a person below the floor at Paddington. The wait adds no time that shows, and the first view comes as fast as before.

Where no road is near, a walk now starts on the floor of a model. Before, it could start on the ground below a floor at Liverpool Street and Victoria, or find no ground at all in the middle of Liverpool Street. Checked with Modeller's repaired stations: 686 starts over 14 stations, none below a floor and none without ground. Starts in parks and at the water are as before.

### 2026-12-27: Roads, clouds, dusk and The Mall

Five changes to the look, after two reviews and open photos. Only the page and the horizon change, not the tiles.

- Asphalt is a neutral mid grey and too dry to mirror the low sun. Shade is less blue, paving is greyer.
- The clouds of the background have crisp bright tops and grey undersides. Windows and water keep the plain ones.
- At dusk offices light up in cool rows of three to eight bays, homes in warm single windows. The glass of models lights up like an office.
- The Mall is red up to Admiralty Arch, round the Victoria Memorial, and on Spur Road down to Birdcage Walk. `mall.json` holds the outline, for the shader and for `horizon.py`. OSM has no colour for it, so the limits come from open photos.
- Dusk has a deep blue sky with a narrow warm band in the west, and darker walls.

Checked by eye in 30 views, and in Firefox and WebKit at dusk. Each step was compared with the one before in one tab, in 40 pairs of short bursts, on High and Low, in a street, at the river, from a plane and at dusk. No change cost more than 0.4 ms, which is within the noise of a busy Mac. Dusk on Low was not measured. A fast flight of 5,373 frames had none over 20 ms.

### 2026-12-27: Walk from anywhere

**Walk** in the free view said "No road nearby" where no road lies within 60 m. Now the person stands on the nearest dry, open ground up to 150 m away, and looks where the camera looked.

Checked at 15 places, such as Serpentine Road, the lake beside it, the middle of the Thames, a dock and Euston, and with all 14 starts on foot.

### 2026-12-27: The free view works like Google Earth

One finger or the left button moves the map, and what one holds stays below it. Two fingers zoom, turn and tilt. The wheel, a double tap and a pinch zoom at their point. A compass shows north. `earth.js` replaces OrbitControls. The README has all controls, under **Free view**.

- While the view moves, the page looks for the ground below its middle at most seven times a second. A frame of a drag over the City takes 2 ms of work instead of 6 to 7 ms.
- The middle of the view now also finds ground that is higher than 100 m, such as at Crystal Palace.
- A tower close to the camera is no longer cut open.

Checked in headless Chrome with real mouse, wheel, key and touch events, in a window of 1600 by 913 and on an imitated phone. What one holds stayed below the finger in 34 of 35 drags and pinches, straight down and tilted, to within a hundredth of a pixel. The other was a block 1.2 km away near the horizon, where the map moves as if one held a nearer point. The camera did not move when a finger came or went, and nothing was drawn at rest.

Problems left: the camera can get into the towers of Tower Bridge and into other models without a generated building. Zooming in at a hand-made tower that is slimmer than its generated building stops early. Drags, pinches and the wheel give the same result in Firefox and WebKit. Not tried on a real phone or a real trackpad.

### 2026-12-27: What stands in the streets

`street.js` draws lamps, traffic lights, beacons, bus stops and shelters, phone boxes, post boxes, benches, bollards, bins, cycle stands and the stairs to the Underground. The positions come from the new files `street_<col>_<row>.js` of the generator, and the models from `furniture.js`. A person, a bike and a car stop at them, and the camera passes them. A click names them, and says which lamps are estimated.

Checked on Generator's `london-4`: a picture of each kind by day and most at dusk, the sides of each kind against a person and a car, and all 56 starts. The nearest thing to a start is 4.3 m away. In 45 seconds of riding at three places, on High 1 of 2,706 frames took longer than 20 ms, and none on Low. Of 661,568 doors, 788 have something in their first metre. Rides in Firefox and WebKit show no errors.

Problems left:

- The stairs to the Underground are only painted, because the ground has no hole there.
- At a traffic light on the right kerb or on an island, the head for people on foot faces the wrong way.
- Lamps do not light the ground.

### 2026-12-27: All ways to travel joined

The order is now walk, cycle, drive and fly, with the keys **1** to **4**. The start screen, the menu, the controls, the road names and the report of a fault know the bike.

Checked on Generator's `london-3`: all 56 starts, every change from one way to another, the menu with keys and a made-up controller, typing an email address, windows from 1600 to 700 pixels, and a ride in Firefox and in WebKit. In 45 seconds of riding at three places, no frame took longer than 20 ms.

### 2026-12-27: Riding a bike

There are two bikes to ride, a hire bike with a motor and a folding bike. `cycle.js` holds the riding, and the models are in `bikes/`. The person sits on the saddle, pedals, steers, leans into curves and puts a foot on the ground to wait. **F** gets off and leaves the bike there. All 14 places have a start for it. The ground now knows which surfaces are stairs, because they stop a bike.

Checked with key events in headless Chrome on the map of London, on both bikes: speed on the flat and on slopes, kerbs, grass, walls, stairs, a lake, Tower Bridge and Holborn Viaduct. Each of the 14 starts was ridden for 5 seconds. In 880,000 frames of random riding at six places, no wheel stood on stairs or in water, and no bike ended in a wall. An imitated controller works.

Problems left:

- In a few narrow corners between walls, such as one in the Barbican, the bike can turn in and only gets out by steering the other way.
- Not tested with a real controller, and nobody has listened to the sound.

### 2026-12-27: Buildings and trees on the small map

`minimap.py` draws the buildings and trees of the finished near files into the pictures of the small map. Landmarks are warmer, and no building covers a road.

For all of London the folder grows from 188 to 233 MB, and the step takes 2 to 4 minutes on a busy Mac. Checked at Bank, in Hyde Park, at Kew and from a plane, at both sharpnesses, over 60 random lines between cells, and with areas of 100 m and 400 m. From a plane the change is small. Ships and foot bridges that are models count as buildings. Not checked with the default build of the City.

### 2026-12-27: The names of the roads

On foot and in a car, the top of the page shows the road, path, square or park where one is. The names come from the new files `names_<col>_<row>.js` of the generator, which load within 100 m.

Checked in 13 places with Generator's first files, such as on the M4 and on the Great West Road below it, at Bank, over Tower Bridge and in Hyde Park. A drive across Whitehall kept the name of the street it came from.

### 2026-12-27: Report a fault from the map

**See something wrong? Fix it on GitHub** stands beside the frame rate, and **I** does the same. It opens the form **Report a fault** with the place, the height, the way of travel, the direction of view and a link to the same view.

Checked in the free view, on foot, in a car and in a plane. The links opened the same views again. The form itself was not opened, because the repository was not public yet.

### 2026-12-27: The menu, the controls and the frame rate

- The order is walk, drive and fly everywhere, with the keys **1**, **2** and **3**. **Enter** twice walks at Tower Bridge.
- The menu shows the card with the prompt. **Back to home** ends the trip and opens the start screen. It replaces **Places** and **Back to the map**.
- A line at the foot names the main controls of what you do. It is clear until seven seconds after the place has loaded, and then stays, paler.
- The top left corner shows the frames per second. It counts only while the page draws, and waits while a place loads.
- **Walk**, **Drive** and **Fly** work from the untouched view of a place whose middle lies in the river. Where no road is near, driving starts at the start of a place within 400 m.

Checked with keys and a made-up controller in windows from 1600 to 700 pixels, and the first trip also on lines of 6 and 20 Mbit/s. From all 42 starts, a person, a car and a plane moved off. The frame rate was compared with a separate count, also while the page was made slow.
### 2026-12-27: Updates by email

The start screen has a card with what is planned and a form for updates by email. A small Worker keeps the list in a database. The database does not exist yet, and nothing sends email. The README says how to do both, under **Email list**.

Checked with a local Worker and database: sign up, sign up twice, a bad address, the hidden field, another origin, too many tries, a server that does not answer, and leaving. In Chrome, checked keys, windows of 1440 by 810 and 1280 by 621, an imitated phone and the page from disk. Not checked on Cloudflare itself, with a screen reader, in Firefox or in Safari.

### 2026-12-26: Tiny areas

`horizon.py` no longer stops where a cell has no ground at any of its points every 64 m. A cell without buildings and trees no longer writes an error to the console.

A small map opens close enough to fill most of the window. The page measures its ground once all of it has come.

Checked with squares of 100 m and 400 m, on foot and in the air. The big map opens as before. The horizon of the big map is the same as before, byte for byte.

### 2026-12-26: The card shows and copies the prompt

**Show prompt** on the start screen makes the card grow and show the prompt for AI agents. The button then says **Copy prompt**. The card stays open for the rest of the visit.

Checked with keys and clicks in windows of 1600 by 913, 1280 by 621 and 800 by 800 and on an imitated phone, also with copying refused.

### 2026-12-26: A card for people who want to help

The links below the list of places are now a card over the picture. The arrow keys and a controller reach it to the right of the list. **Enter** three times still drives.

Checked with the mouse, keys and a made-up controller in windows from 1600 by 913 to 800 by 800, and on an imitated phone, where the card stands below the list. It covers neither the list nor the credits.

### 2026-12-26: The big map is tested

Tested on the first join of all 20 pieces, with 805 cells.

- Three flights right across the map on High, 65 km in all at 90 m above the ground: 1 of 26,622 frames took longer than 20 ms. At double sharpness, none of 6,913 did. No ground was missing at any moment.
- From a server, the most memory in a fast flight is 2.5 GB on High and 1.8 GB on Low.
- On a line of 20 Mbit/s, the first view is complete after 8.9 to 10.2 s and 21 MB. **Enter** three times drives after 5.4 s and 11 MB. An imitated phone needs 5.1 s and 11 MB.
- A car drove over 60 of the longest road bridges. No bridge stopped it.
- On the lines between the pieces, 4 of 73,312 points have no ground.
- All 42 starts work, and all three planes land at City Airport.

One hole was found, the water of the marina at Gallions Reach. The start of the flight at Crystal Palace moved to the west, away from the mast.

### 2026-12-26: An invitation to help

- The start screen says that you can drive, walk or fly. With only a touch screen it says that this needs a computer.
- Below the places and in the menu are **How it was built** and **Help build it**. The start screen also links to GitHub. They show once `ARTICLE` and `SOURCE` in `about.js` have an address.
- **Help build it** has a prompt for an AI coding agent, with a button that copies it. The build takes the prompt from `CONTRIBUTING.md`.
- Wembley and Crystal Palace are on the start screen.

Checked with both addresses set and with both empty. With 14 places, all of it fits without scrolling on five sizes from 1280 by 621 to 1920 by 1080. On an imitated phone the links are at the end of the list. Copying, selecting by hand, **Esc** and **Enter** on a link work.

### 2026-12-26: Kew Gardens on the start screen

- Kew Gardens is the twelfth place. It shows once the map holds it.
- The rows of the start screen move closer together on low screens, so that all places and the keys fit from 620 pixels.
- When the start screen closes, the picture moves back to the middle at once. **1**, **2** and **3** start a trip there also while a place still loads.
- The **About** page says that houses are missing where OpenStreetMap has none.

Checked on a map of 757 cells, mixed from the new outer pieces and the middle of today. From all 42 starts, with those of Wembley and Crystal Palace, a car, a person and a plane moved off. At Battersea the person faces the river wall and has to turn.

### 2026-12-26: The start screen

- The page opens over Tower Bridge and asks where to go, how and with which vehicle. It has 11 places, each with a start in the lane, on foot in sight of the place, and in the air.
- On phones, the page no longer shows **Loading…** forever near the ground.

Checked by going through the screen with keys, a made-up controller, the mouse and touch. From all 33 starts, a car, a person and a plane moved off without a hit. On a line of 20 Mbit/s, pressing **Enter** three times at once drives after 4.7 s and 10 MB. The first view is complete after 6.7 s and 16 MB, and on an imitated phone after 3.6 s and 8 MB.

Also checked from a local server in Firefox 162 and in WebKit, the engine of Safari, both on a Mac and without a window on the screen. The start screen, driving, walking and flying work in both, without errors. The first view is complete after about 1.5 s. The first visit with Firefox takes 4 to 6 s longer than later ones, because it builds the shaders one after another. A message says so now. **Loading…** also moved out of the shade of the start screen.

Not checked: Safari itself, and Firefox on Windows.

### 2026-12-26: Ready for strangers

- Clear messages say what is wrong when the page cannot draw, start or load, or when the graphics stop. Missing tiles are tried again.
- On phones and tablets, people can look around by touch.
- The menu has an **About** page with all sources. The page has a description, a preview picture and an icon.
- `site.py` gathers the public page with its cache rules.

Checked from a local server with the same headers, gzip and 20 Mbit/s, in Chrome on a Mac. The start view is complete after 2.4 s and 5 MB, and Bank after 5.8 s and 13 MB. The page loads nothing from other sites. Eight faults were made on purpose, and each showed its message or went away by itself. Touch was tried with a phone of 390 by 760 points that Chrome plays.

Not checked: a real phone or tablet, Windows, and Cloudflare itself.

### 2026-12-26: Ready for all of London on the web

- From a server, the workers fetch the tiles themselves. The page no longer piles up the text of files.
- All that is in sight loads first, and simple blocks beyond 2.5 km no longer hold up the view.
- **Auto** waits eight slow seconds before it takes something away, and brings it back after 20 fast ones, at most twice.

Measured on a line of 20 Mbit/s with gzip, on a fake map of 805 cells made from copies:

| | Before | Now |
| --- | --- | --- |
| View at Bank | 14.4 s, 35 MB | 6.5 s, 15 MB |
| A trip at Bank can start | 8.9 s, 21 MB | 4.9 s, 11 MB |
| Whole map | 3.7 s, 9 MB | 3.7 s, 8 MB |

| Most memory in a fast flight, from a server | Before | Now |
| --- | --- | --- |
| Low, 288 cells | 2.5 GB | 1.6 GB |
| Low, 805 cells | | 1.7 GB |
| High, 288 cells | | 2.7 GB |

The automatic setting was tested with made-up frame times: short and long busy times, a browser that draws 30 a second, and slow computers. The test of the menus passes.

Not measured: frame times, because builds were running. From disk, memory is as before.

### 2026-12-26: Positions from the middle of the map

- Positions count from a corner near the middle of the map, so that shaders keep their digits when the map grows. The view of the whole map moves back as far as it needs.
- The lists for collisions use smaller numbers.

Checked by driving two roads, a walk of 131 m in Kensington Gardens, 3 of 3 landings by keyboard at City Airport, and the test of the menus.

Measured for all the steps of this day together, on mains power on the map of 288 cells. In 35 km of fast flight, 1 of 14,317 frames took over 20 ms, and no cell was missing. In seven views a frame takes about as long as before, or up to 2 ms less.

| | Before | High | Medium | Low |
| --- | --- | --- | --- | --- |
| Most memory in the flight | 4.2 GB | 3.6 GB | 3.2 GB | 2.4 GB |
| Memory 12 s after it | 2.6 GB | 2.3 GB | 1.9 GB | 1.4 GB |
| Frame at Bank | | 15 ms | 13 ms | 12 ms |

### 2026-12-26: Settings for weaker computers

- The menu has Low, Medium, High and Auto. Auto goes by the graphics chip and a short test, and goes down when frames stay slow.
- Shaders build in the background while the page shows **Loading…**. The same shader is no longer built twice.
- `map.html#speed` tests the speed with each setting and shows the result as text to copy.

Checked by changing the setting in the menu, in pictures of Low and High, and with the test of the menus. The page stood still for shaders for 5 ms in all at the start, against 125 ms before.

Not checked: real computers with weaker chips, and Windows.

### 2026-12-26: The horizon

- All that lies more than 5 km away is now one small file for each square of 8 by 8 cells. Far files load within 5 km only, so memory no longer grows with the map.
- The files for 288 cells are 1.6 MB together.

Checked in pictures of the old and the new view from a plane, a tower and above the whole map, by day and at dusk. The whole map is complete after 3.3 s and 7 MB on a line of 20 Mbit/s, against 11 s and 27 MB before. At Bank the page needs 210 MB less memory after a clean-up.

### 2026-12-26: A smaller first download

- The pictures for materials are files in `out/textures/`, as WebP in two sizes. `map.html` shrank from 34.5 MB to 1.3 MB.
- The small pictures come first, and the large ones after the first view. The page frees each picture once the graphics chip has it.
- Distant hand-made models and the small map wait as well. A trip can start before the distance has loaded.

Measured on the map of 288 cells with gzip and a line slowed to 20 Mbit/s. At Bank the view is complete after 8.8 s and 22 MB, where the page sent 65 MB before. A trip can start after 7.4 s. The whole map is complete after 11 s and 27 MB, nearly all of it far files. The page needs 220 MB less memory at rest. Pictures of three views look the same as before, and the test of the menus passes.

### 2026-12-25: The woodland ground

- The ground under trees and scrub is closer to the green of the lawns. Its dark patches had hard, straight edges in Kensington Gardens.

Checked in pictures on the map with 119,901 trees. Speed and memory did not change with the trees: 1 of 14,316 frames took over 20 ms in 35 km of fast flight, and the page needs 4.2 GB at most.

### 2026-12-25: The East block

- People can walk on models that stand on their own, such as footbridges. Their simple model is their solid shape.
- The generated building no longer shows over the simple model. The O2 turned into a brown block from about 1 km on.
- Trees need fewer triangles. Shadows use a simpler crown, and beyond 2 km a crown has eight faces. With three times the trees in a test map, a frame over St James's Park cost about as much as before.
- City Airport is a landing place.

Checked on the joined map of 288 cells. By keyboard, 6 of 6 landings at City Airport worked, and 24 of 24 rough ones by script. The lines between the pieces have no gap in the ground, and only three small steps beside kerbs. All walks over bridges, under the O2 and between the crane legs work with close waypoints. Planes fly between the piers of the Thames Barrier and under the cable car, and stop at masts and cranes. In 35 km of fast flight, 32 of 14,283 frames took over 20 ms.

At one ramp of the Royal Albert Dock a gap with water between quay and ramp stops people. That is for Generator.

### 2026-12-25: Calmer parks and lighter shade

- Crowns are darker than the lawn, and trunks are grey-brown. All lawns have one green, with faint dry patches.
- Clear day has more light in the shade, and a little less colour and contrast.
- The dark fade at the foot of the picture shows only behind the row of buttons. A small one stays behind the speed.

Checked in all three lights, and while driving, walking and flying. The average colour of Hyde Park is the same near and far to within 2 of 255. Judged by eye without photos. Crowns are quite dark at dusk. Speed not measured.

### 2026-12-25: A map of any size

- The page reads the new tile format of `generator/PIECES.md`. It loads and drops cells, tiles and models by distance and shows the simple far files beyond 950 m.
- Two workers unpack the files and build all shapes.
- One material draws all distant ground. It cut the draw calls of a low flight from 2,145 to 765.
- The depth buffer is reversed. Surfaces that lie close together no longer mix from 3 km on.
- The street guide is 0.15 MB for each near tile and no longer one picture of 243 MB for the whole map.

| Central London, 3200 × 1826 pixels | Before | Now |
| --- | --- | --- |
| Frame with the whole map in view | 45 ms | 16.6 ms, the limit of the screen |
| Frame at 160 m over Charing Cross | 27 ms | 17.5 ms |
| Frames over 20 ms in 15 km at 145 m/s and 90 m high | 1,089 | 0 |
| Memory of page and graphics after a rest | 3.4 GB | 2.0 GB |
| Most memory in that flight | 5.1 GB | 3.5 GB |

The City needs 1.4 GB after a rest and 2.2 GB at most. The first complete view at Bank takes 2.8 s in the City and 3.5 s in central London.

Checked with the City from Generator in the new format, and with the present tiles of central London, repacked. 12,000 questions to the ground, walls and ceilings got the same answers as before, but for 5. The interface passed all 37 steps. By keyboard, 6 of 6 landings worked. The jet landed 9 of 10 times on The Mall, against 8 of 10 before. The pictures match those of the old page in all three lights. In a fast flight there was never a hole. The ground within 150 m was coarse for 30 of 6,206 frames, and 9 cells showed their simple version for a moment within 800 m.

Distant blocks keep the average colour of the full buildings to within 5 of 255 in all three lights, measured over the City from four sides. This needs far files that give the backs of buildings their own paint. Lit windows go on to the horizon at dusk. They change about half as much again from frame to frame in a fast flight as before.

The peak of memory is over the goal of 2.5 GB. Not tried on a phone or on another computer.

### 2026-12-25: A quiet interface

- The title, the boxes for trees, buildings and occlusion, and the row of menus are gone. Trees and buildings are always on, and the page drops ambient occlusion when frames get slow.
- The start page offers **Drive**, **Walk** and **Fly**. While you travel, only the speed, the height and the small map show. A short row of buttons fades after seven seconds. Warnings show only when needed. All speeds are in km/h.
- D-pad down opens a picker, and **1**, **2** and **3** switch at once. Options or **Esc** opens one menu for the rest. Pad, keys and mouse all work, and everything stands still meanwhile.
- The small map is round and turns with you. In the air it widens with height and speed and points to the nearest landing place.
- `document.body.dataset.ready` tells scripts that the view has loaded.

Checked with a script that presses every switch by pad and by keys, 37 steps, in all three ways to travel. The numbers read well over pale roofs and clouds in all three lights. The map never turns back and forth, also when standing, braking and reversing. By keyboard, 6 of 6 landings with getting out, getting in and taking off still work. The pictures include a width of 390 pixels.

No real controller and no real phone. On a phone the start page and the menu work, but there are still no controls for travelling by touch.

### 2026-12-24: Rolls, loops and flying upside down

- A plane has no limits on its roll, climb or dive any more. The stick turns it about its own axes, and lift acts along its own up.
- While the stick is held, nothing levels the plane, except low and slow on the way in to land. After letting go, a plane that is steeply banked or upside down waits a moment and rolls back upright. Flaps and wheels stay in during aerobatics.
- The camera keeps the horizon level in a roll and turns over once at the top of a loop.
- A wing tip that brushes the ground in a landing no longer ends the flight.
- The camera now waits three seconds and slides back in about three. A stick that rests a fifth of the way out no longer stops it.

| | Trainer | Fighter | Business jet |
| --- | --- | --- | --- |
| Full roll | 3.8 s | 1.6 s | 5.7 s |
| Loop after a dive | 9 s, 171 m high | 9 s, 245 m high | 12 s, 455 m high |

Checked with scripted sticks at 30, 60 and 144 frames a second: rolls both ways, loops, too slow loops that stall, an Immelmann, a split S, knife edge and 30 s upside down. The results agree at all three rates. The camera turned at up to 164° a second in loops, and at up to 230° in the fighter's Immelmann. It never jumped. In landings from the clear side of Hyde Park, 40 with each plane, all 120 worked, against 115 with the model before. In the mixed set of 120, 110 worked, against 113 before. Most failures there fly into tall buildings north of Marble Arch on the way in. Six minutes of random flying among buildings ended without the fuselage or the camera inside a wall.

### 2026-12-24: Controls like GTA V, a calm camera and real landings

- The right stick jumped because it set the camera's angle, not its speed, and each axis had its own dead zone. A worn stick threw the view 20° aside, and full stick swung it 180° in half a second. The stick now has one round dead zone and a soft curve, and turns the camera at up to 126° a second. The camera swings back after two seconds without input. It comes in at once at a wall and goes out again slowly.
- Driving, walking and flying use the buttons of GTA V. The panel names the buttons of the pad in use, PlayStation or Xbox.
- Planes have weight. Turns and climbs cost speed and dives gain it. The wing shakes before a stall. Hands off, a plane flies level and holds its speed.
- **S** or L2 slows a plane to its landing speed. Flaps and wheels come out by themselves. It floats a little, bounces after a firm landing, brakes, backs up and turns on the ground. A slow plane stops at a wall and does not crash.
- A soft shadow shows the spot below the plane. The panel shows speed, height and sink in large numbers. The minimap marks eight landing places.

Checked with a scripted pilot that aims badly, reacts late and shakes the sticks. It landed 20 times in each case, then braked, turned round if needed and took off again. Most failures hit a building on the way in.

| Good landings, then good take-offs | Hyde Park, grass | The Mall, road |
| --- | --- | --- |
| Trainer | 20 of 20, 20 | 20 of 20, 20 |
| Fighter | 19 of 20, 19 | 20 of 20, 19 |
| Business jet | 16 of 20, 16 | 18 of 20, 16 |

By keyboard, 6 of 6 landings in Hyde Park worked. After each one the pilot got out, chose another plane in the menu, got back into the same plane and took off. With recorded stick input the camera turns alike at 30, 60 and 144 frames a second, and noise and drift near the centre do not move it. The car and the bus crossed Waterloo Bridge and London Bridge both ways, and the car stopped at a wall. Six minutes of random flying between buildings, two minutes of random walking in narrow streets and 36 minutes of random taxiing ended without a plane, a person or the camera inside a wall. Frame times at Bank, on The Mall and over the City did not change.

Not checked on a real controller. Trees do not stop a plane. Bridges are hard to land on: the trainer managed 3 of 6 on Waterloo Bridge.

### 2026-12-24: Clear glass

- A model's material named `clear` is glass to look through, tinted by its base colour. It mirrors more at a slant, casts no shadow and still stops people, cars and planes.

Checked on a copy of the Millennium Bridge with its pale green panels renamed, by day and at dusk, with the river behind the glass. It adds one draw call and no measurable time.

### 2026-12-24: River walls

- River walls and bridge piers in the water are blocks of granite, green and dark up to the line of the tide. The tiles need no new kind. `map.js` finds each wall by its foot, which stands below the river.
- Low sides, such as those of floating piers, keep the plain colour.
- The undersides of bridges and ledges are a neutral grey. They were brown, because the sky scan stands on a brown quay.

Checked on Generator's first banks at Tower Bridge and the Embankment, in all three lights, and on central. On foot nobody gets through a wall, and people walk down the stairs to the beach and back. A jump clears the wall where there is a beach below, and can end inside the wall's thickness, as at any bridge parapet. Frame times at five views, four of them by the river, changed by less than 1 ms, which is within the noise.

### 2026-12-24: Roofs, trims and bridge models

- Mansards, chimneys and cornices show in the distance. Dormers and moulded cornices are built within 260 m, and ledges, window surrounds and chimney pots within 150 m.
- Walls just under a ledge, cornice or window head are shaded. The shadow map is too coarse for those shadows, and white trims vanished on sunlit white walls.
- Chimneys stop a plane.
- A bridge has two models. The simple one, `model_<name>_far.js`, shows from afar and is always the solid shape: walls, undersides to fly below, and tops to walk and land on.
- The car climbs a ramp that rises out of the ground, instead of staying on the ground under it.
- The pale, calm strip of water shows at beaches and not at upright walls.

Checked on Generator's roofs for Kennington and all of central, and on Modeller's simple Tower Bridge with the deck's own structure cut out. The car and the bus crossed it, 14 runs on foot stayed on it, and all three planes flew under it and under its walkways. They stopped at its towers. A trainer landed and stopped on a test deck.

| Best of 3 runs, 3200 × 1826 | Before | After |
| --- | --- | --- |
| Pimlico, right in front of a wall | 20.5 ms | 19.0 ms |
| Terraced streets | 23.4 ms | 22.4 ms |
| Shopping street | 20.8 ms | 20.4 ms |
| Bank | 14.5 ms | 14.9 ms |
| From the air | 26.5 ms | 27.2 ms |
| Tower Bridge from the river | 16.1 ms | 16.4 ms |
| Whole city, one run | 41.2 ms | 41.9 ms |

### 2026-12-23: Building styles, step 2

- Fronts keep their full look, backs are plain with smaller windows, and party walls are blank.
- `doors.js` builds doors, steps, porches, garage doors, shop signs, awnings and stall walls in squares of 96 m, within 260 m of the camera.
- Porch columns are solid. Steps and awnings are not.
- A window behind a door is left out. A ground floor under a low roof shrinks to fit.

Checked on Generator's Pimlico tiles and its `buildings.js` for all of central, close up, from the air and at dusk. In 24 drives at up to 78 mph past porches and shops, neither the car nor the camera went through a wall. The same held for 42 runs on foot.

| Best of 4 runs, 3200 × 1826 | Step 1 | Step 2 |
| --- | --- | --- |
| Bank | 13.8 ms | 14.7 ms |
| Terraced streets | 20.9 ms | 21.3 ms |
| Shopping street | 20.0 ms | 20.4 ms |
| Soho from above | 10.2 ms | 11.4 ms |
| From the air | 25.0 ms | 25.5 ms |

Problem left: a person's feet sink into steps.

### 2026-12-23: Flying, landing and taking off

- Added a high-wing trainer, a fighter and a business jet. The wings, tail, wheels, retractable gear, propellers and lights animate. The models use 3,532, 4,086 and 5,656 triangles and 5, 5 and 3 draws in the colour pass.
- Fly, restart and crash recovery start at trimmed cruise above the nearby buildings. The panel shows airspeed, clearance, climb rate, throttle, flaps, gear and the controls in use.
- Checked in headless Chrome using the central London kit without hand-made landmarks. All 72 starts at 24 locations cleared ten seconds. Each plane held speed and height for 30 seconds, turned both ways, stalled and recovered with flaps up and down, landed, stopped and took off again. Repeated with the keyboard and a simulated controller over Hyde Park and Regent’s Park. Checked getting out and back in, the car to parachute journey and a hard landing. The trainer also touched down, stopped and took off on London Bridge.
- All three flew under Tower Bridge at three heights. Across those runs, 72 flights at the City towers and six narrow street dives, no frame put the body in a wall or the camera through one. The jet reached 148 m/s. Ground was loaded under it and 40 m ahead throughout the low pass. The stopped trainer drew nothing in 60 frames.
- In three alternating pairs against `3adba38`, median frame times went from 19.4 to 18.3 ms in flight, 15.5 to 15.5 ms in the car and 37.3 to 38.3 ms across the city. The slowest plane simulation under the bridge took 0.055 ms per step against 0.033 ms before.

The jet needs a long approach. A late touchdown in Regent’s Park left too little room to take off again. An earlier approach worked on both devices. A physical controller and the feel of its vibration remain untested.

### 2026-12-23: Building styles, step 1

- Each front reads its floors, windows, ground floor and window heads from a table that the wall shader looks up. Generator picks the type of every building.
- Window heads can now be shallow or pointed as well. Their shape follows the width of the window.
- Blinds and lamps belong to a whole window instead of each pane.
- Stucco and render are smooth and clean, and stay cream in the shade.
- The brick, stone, concrete and plaster scans share four textures instead of seven. A shader can read only 16.

Checked with Generator's tiles for Pimlico and its `buildings.js` for all of central, from the street, from the air and at dusk. In 8 drives at up to 64 mph in Pimlico, neither the car nor the camera went through a wall.

| Best of 3 runs, 3200 × 1826 | Before | After |
| --- | --- | --- |
| Bank | 13.7 ms | 14.1 ms |
| Pimlico street | 21.0 ms | 20.3 ms |
| Terraced streets | 22.3 ms | 22.7 ms |
| Garden square | 22.9 ms | 23.7 ms |
| From the air | 25.8 ms | 26.3 ms |
| Whole city, 2 runs | 37.5 ms | 38.6 ms |

The whole city uses about 50 MB more graphics memory. This viewer cannot read an older `buildings.js`.

### 2026-12-23: Bridges and flyovers

Bridge decks now come from the ground tiles, in the format that Generator writes. They have their own mesh, so they cast shadows while the ground does not. Parapets and piers stop the car, the person and the plane. Undersides stop them from below, and keep the camera under the deck. The view settles on the level nearest to it. Distant blocks show decks and piers too.

- Checked in headless Chrome on Generator's final tiles. The car and bus drove across Tower Bridge, London Bridge, Waterloo Bridge, Blackfriars Bridge, Holborn Viaduct and the Bricklayers Arms flyover. They also drove the Westway both ways, its slip roads, the Harrow Road bridge and the streets under the flyover. No vehicle entered a wall.
- 92 runs on foot on and under the Westway passed through nothing, and nobody fell off. The plane flew under Tower Bridge, and holding climb under a deck only scraped the underside.
- Canals, docks and the Serpentine look right at their new levels.

| Best of 4 runs, 3200 × 1826 | Before | After |
| --- | --- | --- |
| Bank | 14.4 ms | 13.8 ms |
| London Bridge from the air | 19.6 ms | 19.8 ms |
| Tower Bridge from the river | 11.6 ms | 11.2 ms |
| Westway junction from above | 10.3 ms | 11.2 ms |
| Under the Westway | 13.3 ms | 9.8 ms |

The whole city took 36.4 ms before and 35.8 ms after, with the same graphics memory. Differences of about 1 ms are noise.

Problem left: Farringdon Street drops 1.3 m within about 4 m under Holborn Viaduct. That is for Generator. This viewer cannot read tiles in the old format.

### 2026-12-23: Faster streets and water

- Ground textures use 8 samples at a slant instead of 16. Walls keep 16. This saved the most, about 2 ms at the street corner.
- The last pass skips clouds behind buildings, and leaves the water shader out when no water is in view.
- The shading in gaps is blurred at half size.
- The ground no longer casts shadows. Bridges, buildings, trees and vehicles still do.
- Reflections in water take fewer steps, and none when you look straight down.

| Best run, 3200 × 1826 | Before | After |
| --- | --- | --- |
| Street corner at Bank, quieter machine | 18.5 ms | 14.8 ms |
| River from the bank, quieter machine | 22.1 ms | 18.3 ms |
| River from a bridge, busy machine | 29.4 ms | 26.4 ms |
| River from the air, busy machine | 23.5 ms | 22.4 ms |
| Serpentine, busy machine | 28.3 ms | 23.6 ms |
| Towers, busy machine | 20.7 ms | 17.3 ms |

Pictures of the corner and the towers before and after differ by about 0.1 of 255 on average. The river ones differ more because the water moves. Only compare figures within a row: other work, and battery power, slow the graphics chip.

### 2026-12-23: Milestone checks

- The six models line up with their buildings, and each loads and unloads at the planned distance. In 96 drives and 96 runs on foot at them, the only part of one that the car entered was a pilaster on 66 Cornhill, by 0.45 m.
- All 649 drivable building passages are open along their middle. It was 41 blocked at first, then 2.
- Walls turned slightly away from the sun showed wavy stripes. The shadow offset is now 0.2 m, and they are gone.

### 2026-12-23: The river, lakes and docks

Water is now a murky colour with waves at four sizes, each turned to its own angle, so no grid shows from above. It reflects the sky and what is on the screen, glints in the sun, and is paler and calmer at the bank. Lakes and docks are greener and calmer. The water moves while the view does. `water.js` holds the shader, which runs in the last pass.

| Central map, best of three runs | Before | After |
| --- | --- | --- |
| Whole city | 42 ms | 42 ms |
| River from the bank | 30 ms | 33 ms |
| River from a bridge | 46 ms | 54 ms |
| River from the air | 34 ms | 43 ms |
| Serpentine | 41 ms | 48 ms |

Another program was using the graphics chip, and every view was slower than in earlier tests, so use the differences and not the totals.

Problems left: water cannot reflect what is off the screen. Shallow edges show only close up. There are no wakes.

### 2026-12-23: Car, person and plane

One key, **F**, gets out of the car, back in beside it, into a plane anywhere else, and out of the plane under a parachute. **C** looks around with a free camera. The parked car is solid.

- The person walks and runs with the feet planted, and jumps from standing. The camera follows as it does for the car.
- The plane banks, climbs and dives. It loses height when it is too slow, bounces off buildings, lands on roads, grass and roofs, and takes off again. It skims over water and starts again in the air if it stops there. It turns back 250 m past the edge of the map.

| Test on the central map | Result |
| --- | --- |
| 40 s of random walking | No frame inside a wall |
| 24 low flights at City towers | 3 of 4,981 frames with a wing in a wall, none through one |
| Dives at a street and the river | Stopped at the surface, at most 16 cm under it for a frame |
| Nose up and slowest speed for 14 s | Never below 23 m a second, and no spin |
| Landing in a park | Down in 2.5 s from 12 m, and stopped |
| Getting out of and into all sizes of vehicle | Worked for the sports car and the bus |

Low and fast flights dropped 78 of 4,981 frames while the page read new ground, with other work on the machine. The console had no errors apart from the sound warning in tests without a click. No real controller was used.

Problems left: the plane has no sound. Trees and bridge parapets are not solid. Going up from inside a building passage passes through its ceiling.

### 2026-12-23: Four vehicles

Choose a vehicle beside **Drive** or switch with **V** or D-pad right. Each has its own size, wheels, handling, engine note and camera. A switch needs space for the whole vehicle. The bus leans in turns and its camera drops under covered roads.

| Vehicle | Triangles | Draw calls without shadows |
| --- | ---: | ---: |
| Sports car | 1,268 | 10 |
| London bus | 5,642 | 10 |
| Small car | 4,336 | 11 |
| Grand tourer | 7,004 | 10 |

In headless Chrome at 3200 × 1826, driving took 16.7 ms per frame before and with each vehicle after. The whole city took 35.8 ms before and 37.2 ms after. At Bank, 24 runs per vehicle found no frame with the body or camera through a wall. The bus stopped at a 4.2 m opening and cleared 4.7 m. Checked a tight turn, covered roads, 14 cm kerbs, Holborn Viaduct, getting out and back in, the keyboard and a simulated controller.

The bus could not pass Salisbury Place, Ayrton Road or Unwin Road. The passage test saw the camera through a wall on the first frame after placing the bus at St Katharine's Way. The copied map lacks `tiles/models.js` in both builds. No real controller was available.

### 2026-12-23: Walking figure

One skinned mesh gives the walker a winter jacket, rucksack, gloves and shoes. The sleeves and trousers bend at the joints. The arms and shoulders swing opposite the hips. The distance covered still sets the step.

Checked the front, side and back while standing, walking and running at Finsbury Circus. The figure went from 3,982 triangles and 18 draws to 6,308 triangles and one draw, plus the same number of draws for shadows. At 1280 × 813 in Chrome, walking and driving held 16.7 ms per frame in both builds. The whole city took 12.9 ms before and 12.3 ms after. Planted foot movement peaked at 4.7 mm/s walking on flat ground. Checked a 14 cm kerb, a 4% slope and a moving jump.

Both builds cancelled jumps from rest and logged a missing `tiles/models.js` with the copied central map.

### 2026-12-23: Windows with rooms and reflections, and sharper walls

The walls looked blurry and the buildings flat close up.

- Windows were painted panes. You now see into a room behind each one, and the glass reflects the sky, its clouds and an invented street opposite. Each pane sits at a slightly different angle. Models use the same glass.
- The wall and roof scans were shrunk to 512 pixels. `build.py` now uses the full 1024, and faint stains vary each wall.
- Ambient occlusion was grainy and nearly black in small gaps. It is now smoothed over 12 samples and never fully dark.
- Window frames no longer have ragged edges. Their size came from a coordinate too large to be exact.

| Central map, best of three runs in turn | Before | After |
| --- | --- | --- |
| Whole city | 35.7 ms | 36.6 ms |
| Bank from above | 10.3 ms | 10.8 ms |
| Street corner at Bank | 15.5 ms | 18.7 ms |
| Southwark river | 19.0 ms | 22.2 ms |
| Towers | 17.4 ms | 20.5 ms |
| Load time, middle of three | 8.5 s | 8.7 s |
| `map.html` | 49.8 MB | 58.4 MB |

Another program was using the graphics chip, so the other runs were slower and uneven. Checked by eye at street level and from far away, in all three lights. The console had no errors.

Problems left: the street in the reflection is invented and does not match the real one. Rooms are plain boxes.

### 2026-12-23: Smooth edges on sunlit metal

Sunlit steel on Broadgate Tower showed jagged white streaks. The colour pass averaged the four samples of each edge pixel before the tone curve, so one glint far brighter than white hid the other three. Each sample is now squeezed below 1 before the average and restored after it. Glints also stop at a brightness that still shows the shape of the metal.

In the view where the fault was seen, near-white pixels fell from 7,277 to 0 and the edges are smooth. The average brightness of two views changed by less than 0.2 of 255. The console had no errors.

### 2026-12-23: Light menu

A **Light** menu sets Clear day, Golden hour or Dusk, in place of the old light. All three have a real sky with clouds, haze in the colour of the sky behind it and a sun with its own direction. At dusk about a third of the windows light up. Shadows reach 240 m from the view centre instead of 85 m. They were picked from a side-by-side comparison, with Clear day as the default.

| Central map, two runs each | Before | After |
| --- | --- | --- |
| Whole-city frame | 35 ms | 37 ms |
| Bank frame | 10 ms | 10 to 11 ms |
| Southwark river frame | 17 to 18 ms | 19 to 20 ms |
| Graphics memory, whole city | 2.68 GB | 2.49 GB |

The extra time is the wider shadows. Checked by eye at Bank, on the river, over the whole city and while driving, in each light. The console had no errors.

Problems left: there are no street lamps or headlights at dusk.

### 2026-12-23: Hand-made 3D models

`models.js` loads the GLB models that Generator writes, near the camera only, and hides the buildings they replace. It merges each model into one mesh, so a model is one draw call and one more for its shadow. A material named `glass` looks like the map's windows, and `stucco`, `brick` and `stone` use the map's wall scans. Model barriers stop the car.

Checked with a City build and two models, the City of London Club and the steel frame on Broadgate Tower. Both line up with their buildings, and all 978 parts of the two models face outwards. The car stopped with its nose at the club's front wall in two runs. Clicking names the model, the **Buildings** switch hides it, and both models go away in the whole-city view. The console had no errors. With one model file broken and the other missing, the generated buildings stayed and the page logged both files.

Problems left: each hidden building splits its cell into more draw calls, up to four with shadows. Hundreds of models in view need the simpler middle version discussed for the format.

### 2026-12-23: Quicker, calmer steering

The old steering was twitchy on a real controller. The car took about half a second to answer the stick and as long to straighten up, and it turned at about 70° a second at any speed. This is the best of three settings that were tried.

| Simulated stick | Before | After |
| --- | --- | --- |
| Time to reach full turn | 0.48 s | 0.28 s |
| Time to straighten up | 0.48 s | 0.27 s |
| Full stick at 45 mph | 2.5 g | 2.5 g |
| Full stick at 65 mph | 3.9 g | 2.6 g |

The car and camera also ride smoothly over kerbs. The ramming test still found no frame with the car inside a wall.

### 2026-12-23: Keep the car and the camera out of buildings

- The whole body of the car now collides with walls, including while it turns. Only its two leading corners did before. A hit pushes the car back where it lands, so a glancing one turns it along the wall.
- A wall between the car and the camera pulls the camera in. The camera also stays above the ground.
- Driving no longer starts at a spot that touches a wall.
- Collision moved from `drive.js` to `collide.js`, so that walking and flying can use it.

Checked with the central map by driving flat out from Bank and Finsbury Circus in 24 directions each, at up to 70 mph. The body was inside a wall in 33% of frames before, up to 5.2 m deep, and in none after. The camera was behind a wall in 297 of 11,559 frames before and in none after. An autopilot drove through eight building passages: seven end to end without touching a wall, and it got stuck on a projecting wall in Salisbury Place. Driving held 60 frames a second and the console had no errors. No real controller was at hand.

Problems left: trees and bridge parapets do not stop the car. Walls cross the road in 41 of 649 drivable passages, which is on Generator's list.

### 2026-12-23: Less memory and faster views from afar

The figures are for the central map in Chrome at 3200 × 1826 pixels on an M5, before and after. Memory is the footprint of Chrome's page and GPU processes together.

| Whole-city view | Before | After |
| --- | --- | --- |
| Memory | 10.0 GB | 3.4 GB |
| Frame time | 76 ms | 32 ms |
| Draw calls | 17,132 | 2,612 |
| Triangles | 29.0 million | 8.7 million |
| Load time | 14 s | 8 s |

At Bank a frame went from 21 ms to 8 ms, and at Holborn from 27 ms to 14 ms. Driving held 60 frames a second before and after.

- The minimap decoded all of `map.png`, which took 4.3 GB. `build.py` now cuts it into squares in `out/minimap/`, and the page loads the ones in view.
- The building layer kept its working arrays, about 1.6 GB. It now builds one mesh per 512 m cell, frees the arrays and skips cells out of view.
- Ground tiles keep their centimetre coordinates on the GPU, at 16 bytes a vertex instead of 44.
- Beyond 1.4 km the page merges 16 coarse tiles into one block without kerbs or paint, and draws each tree as one crown.
- The page no longer casts the ray that finds the ground height on frames where the view centre has not moved.
- Haze no longer leaves a white line along the edge of the map.

Checked in headless Chrome with the central map: screenshots of eight views before and after, picking, driving into a wall, driving from the whole-city view and zooming between detail levels. The console had no errors. Another build was running for some of the timings, so they were repeated.

Problems left: a block shows for a fraction of a second after a jump from afar to street level, without road markings. If the browser drops the GPU context, the page now reloads at its starting view.

### 2026-12-23: Open at a fixed view

`map.html#532705,181116,14,-28,60,42` opens the page at that target and camera offset. Checked in Chrome with the central map: the view opens at Bank, and the console has no errors.

### 2026-12-22: Driving model and controller support

Merged the new driving model, sounds, minimap driving and gamepad support. Checked in a browser with the keyboard and a simulated controller.
