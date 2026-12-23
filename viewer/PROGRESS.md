# Engine: progress

The next task is first.

- [ ] Reduce memory use. The central map needs about 10 GB across Chrome's page and GPU processes in the whole-city view.
- [ ] Speed up the whole-city view. A frame takes about 75 ms at 3200 × 1826 pixels on an M5.
- [ ] Stop the car clipping into buildings, and keep the camera out of them.
- [ ] Make the steering less twitchy. Ask the user whether they notice it on the keyboard, the controller or both.
- [ ] Add walking, on the same collision and camera code as driving.
- [ ] Add flying, on the same code.
- [ ] Try a few approaches to better visuals. Show the user the same views side by side.
- [ ] Compare engines. Load the same tiles in WebGPU and in a small prototype outside the browser, and measure frame time, memory and load time. The user decides whether to switch.
- [ ] Test driving with a real DualSense. Only a simulated controller has been tried.
- [ ] Add location bookmarks for central London. They cover the City only.
- [ ] Draw street objects such as signals and lamps, once Generator writes them.

## Done

Newest first.

### 2026-12-23: Open at a fixed view

`map.html#532705,181116,14,-28,60,42` opens the page at that target and camera offset. Checked in Chrome with the central map: the view opens at Bank, and the console has no errors.

### 2026-12-22: Driving model and controller support

Merged [PR 2](https://github.com/maxharrison/map/pull/2) with the new driving model, sounds, minimap driving and gamepad support. Checked in a browser with the keyboard and a simulated controller.
