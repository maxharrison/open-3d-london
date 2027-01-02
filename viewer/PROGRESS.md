# Engine: progress

The next task is first. Ask the maintainer before the ones under "Waits for the maintainer".

## Faults

- [ ] Close the gap in the walls of `collide.js`. A rise of 0.5 to 0.6 m neither stops a person nor can be climbed, and the top strip of a sloping wall is missing over part of its length, so the wall is up to 0.35 m too low there. Whoever walks against such an edge ends up below the floor. Modeller found it at King's Cross and cured it in the models of the stations.
- [ ] Draw the platform screens of the Jubilee line open where a train stands. Today people walk through screens that look closed.
- [ ] Switch on public rooms, once the maintainer says so. Before that, tell the maintainer about new reports, and say in the card for updates that multiplayer is there.
- [ ] Find out why the London bus sometimes does not move in `modes.py`. It stood still in 2 of 8 rounds on the page from before public rooms too.
- [ ] Let a controller reach the buttons of the page **Play together**.
- [ ] Keep the car of a friend in sight after its driver gets out. Today it disappears for the others in a room.
- [ ] Show a simpler version of a tower with thin ribs in the middle distance, where the ribs shimmer: Euston Tower, and 8 and 100 Bishopsgate. Wider or fewer ribs did not help enough. Modeller can write a third GLB from the same script.
- [ ] Keep the kerb stones above the paving on slopes, where the paving can cut into them. The sharp bends of kerbs are Generator's task.
- [ ] Look at the final river banks on Generator's tiles for central.

## Look

- [ ] Draw steps 4 and 5 of the building styles: glass types, then bay windows, balconies, gables, canopies and pilasters. Do not loop over floors in the wall shader. That cost 11 ms. Build close detail in small squares near the camera, with `squares.js`. Fronts that are read from street photos will need the same parts, so agree the list with Generator first.
- [ ] Draw the styles for tall buildings, once Generator agrees. "Near and far" in `overrides/docs/FACADES.md` on the branch `modeller-towers` has the plan. Start with a trial of balconies and panels in the wall shader, and measure a frame at Canary Wharf.
- [ ] Let the lamps light the ground at dusk. Today only their glass shines.
- [ ] Give homes that are models warm single windows at dusk. Today all glass in models burns like an office, because the files do not say what a building is for.
- [ ] Improve materials and trees.

## Speed

- [ ] Look at packs on a real phone: whether 150 m is right on Low, and the memory in a street with hundreds of real shops.
- [ ] Measure a real phone: frame rate, heat and memory on Low, also with shop names. Nobody has done that. Everything about phones comes from Chrome on a Mac.
- [ ] Measure Oxford Street and the Air Ambulance again on a quiet Mac. With shop names, Oxford Street took 9.5 ms on Medium instead of 7.4. The new Air Ambulance took 6.7 ms on Low instead of 6.0. Both can be noise.
- [ ] Lower the peak of memory in a fast, low flight. From disk it reaches 3.6 GB on High, 3.2 GB on Medium and 2.4 GB on Low, and the goals are 3.5, 3 and 2 GB. From a server it is 2.7 GB on High and 1.6 GB on Low. Most of the excess is memory that Chrome gives back only after a rest of ten seconds. It grows with the triangles in a frame and with the arrays that pass through the page.

## Controls and sound

- [ ] Test every control on a real DualSense, including vibration. The maintainer has only judged the steering.
- [ ] Give touch players a way to sit on the Tube. Add controller pan, orbit and zoom to the free map view. Keep the map buttons usable with the same controller.
- [ ] Explain the difference between the free map view and the free camera that returns to a trip.
- [ ] Compare vehicle loudness by ear in the normal follow camera.

## Waits for the maintainer

- Parked cars are built on the branch `engine-cars`. The maintainer does not want parked cars, people or moving traffic yet.
- Leafy trees are variant C on the branch `engine-trees2`. Compare their frame times with the lumps (A) and today's trees, on a quiet Mac, in St James's Park and along The Mall. The maintainer chooses after that.
- Compare engines: load the same tiles in WebGPU and in a small prototype outside the browser, and measure frame time, memory and load time. The maintainer decides whether to switch.
- New vehicles to consider: a black cab with an amber lamp and a tight turning circle. A small Thames river bus that the player steers from Tower Pier, with its own livery, a wake, and checks of bridges, banks and piers. An electric cargo bike, a delivery van, or a ride on the DLR once its tracks are ready.
- Other ideas for the look: light from shops on the pavement, shop windows and rooms, parked bikes, garden hedges, fences and bins, larger and calmer paving on squares, a sharp shadow map near the camera, and the ornate lamps of The Mall.

## Done

Newest first, one line each. Write what changed, and under it only what is left or was not checked. Numbers and pictures belong in the report to the maintainer. Longer reports up to 2027-01-01 are in the Git history of this file.

**2027-01-02**

- Public rooms with accounts and one payment, behind a switch that is off. Left: real Stripe, real emails, Firefox, Safari and a real phone were not checked.

**2027-01-01**

- Ride the DLR: inside, doors, seats, sound, tunnels, and the way back at the end of a line. Crouch with **X** everywhere, sit in every train, and look ahead through the windscreen of the DLR. Left: the real trains differ, people do not hold on, and nobody has tried a phone, Firefox or Safari.
- Draw the houses of a square of 96 m as one pack, and the windows of plain real houses where they stand. Left: a real phone, Firefox and Safari, and loading from a server.
- Keep a part of a cell in one draw call, however many of its buildings are left out.
- Tests and notes for new agents in `viewer/tests/` and `viewer/AGENTS.md`.
- Link a shop to OpenStreetMap, and credit Mapillary.
- Write shop names on the fronts.
- Open the cockpits and seat a pilot.
- Seat a driver and finish the bus and the tourer.
- Model one Small car for review.
- Give raised kerbs a granite top.
- Soften the Thames at a distance.
- Give roads more surface detail.
- Start in clear daylight.
- Show the destination as soon as a train stops.
- Friends see each other's outfit.
- Carry walkers across the gap at open train doors.
- Run four cars on the Waterloo & City line.
- Keep walks from the Thames off the platforms below Embankment.
- Bring trains to lone walkers at short first stops.

**2026-12-31**

- Draw each step on foot and in flight and load fine ground ahead.
- Bring the contribution map into the viewer.
- Add the local contribution map and building inspection.

**2026-12-30**

- Name the helicopter Air Ambulance.
- Model the air ambulance and improve helicopter flight.
- Add three helicopter models.
- Simplify helicopter controls and finish the audio pass.
- Remove the sports car and add plane audio.
- Audit travel controls and audio.
- Refine the people and vehicles.

**2026-12-29**

- A wider tunnel in tight curves.
- Ride the same train together.
- Phones with Android, and one test of all that is new.
- Count which sites visitors come from.
- Play together with a secret link.
- Search for a street or place.
- A link to this place.
- A better first minute on a phone.
- Start at the Tube in sight of the trains.
- Nobody falls through the street into the Tube.
- No standing still after choosing Walk.
- Walk about in the train.
- A first train ride, as a trial.
- Count where people go.

**2026-12-28**

- Walk into a Tube station, as a trial.
- Models with a wheel and with water.
- A helicopter.
- Six styles for towers.
- Loading goes on after a dropped line or a lost worker.

**2026-12-27**

- Walk on phones and tablets.
- Slow graphics chips.
- Nets on scaffolding that one can see through.
- Construction sites and tower cranes.
- Railway tracks.
- Models are solid as they look.
- Roads, clouds, dusk and The Mall.
- Walk from anywhere.
- The free view works like Google Earth.
- What stands in the streets.
- All ways to travel joined.
- Riding a bike.
- Buildings and trees on the small map.
- The names of the roads.
- Report a fault from the map.
- The menu, the controls and the frame rate.
- Updates by email.

**2026-12-26**

- Tiny areas.
- The card shows and copies the prompt.
- A card for people who want to help.
- The big map is tested.
- An invitation to help.
- Kew Gardens on the start screen.
- The start screen.
- Ready for strangers.
- Ready for all of London on the web.
- Positions from the middle of the map.
- Settings for weaker computers.
- The horizon.
- A smaller first download.

**2026-12-25**

- The woodland ground.
- The East block.
- Calmer parks and lighter shade.
- A map of any size.
- A quiet interface.

**2026-12-24**

- Rolls, loops and flying upside down.
- Controls like GTA V, a calm camera and real landings.
- Clear glass.
- River walls.
- Roofs, trims and bridge models.

**2026-12-23**

- Building styles, step 2.
- Flying, landing and taking off.
- Building styles, step 1.
- Bridges and flyovers.
- Faster streets and water.
- Milestone checks.
- The river, lakes and docks.
- Car, person and plane.
- Four vehicles.
- Walking figure.
- Windows with rooms and reflections, and sharper walls.
- Smooth edges on sunlit metal.
- Light menu.
- Hand-made 3D models.
- Quicker, calmer steering.
- Keep the car and the camera out of buildings.
- Less memory and faster views from afar.
- Open at a fixed view.

**2026-12-22**

- Driving model and controller support.
