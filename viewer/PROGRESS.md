# Engine: progress

The next task is first.

- [ ] Reduce memory use. The central map needs about 3 GB.
- [ ] Speed up the whole-city view. Trees take a frame from about 4 ms to 8 ms.
- [ ] Test driving with a real DualSense. Only a simulated controller has been tried.
- [ ] Agree car and driving improvements with the user.
- [ ] Add location bookmarks for central London. They cover the City only.
- [ ] Draw street objects such as signals and lamps, once Generator writes them.
- [ ] Open the page at a camera position given in the URL hash, such as `#532705,181116,14,-28,60,42` for the target's easting, northing and height and the camera's offset from it in viewer axes. Generator needs it to take the same screenshots before and after a change.

## Done

Newest first.

### 2026-12-22: Driving model and controller support

Merged [PR 2](https://github.com/maxharrison/map/pull/2) with the new driving model, sounds, minimap driving and gamepad support. Checked in a browser with the keyboard and a simulated controller.
