# Engine

Make the map look good, run fast and drive well. This stream owns `viewer/`.

The page works offline from a `file://` URL. It draws the tiles that the generator writes to `out/tiles/`.

## Files

`build.py` bundles the modules in `src/` with esbuild into `out/map.html`.

| File in `src/` | Contents |
| --- | --- |
| `index.html` | The page |
| `main.js` | Entry point |
| `map.js` | Rendering and tile loading |
| `controls.js` | Navigation |
| `drive.js` | Driving |
| `collide.js` | Ground heights, walls and the camera's line of sight |
| `models.js` | Hand-made 3D models |
| `minimap.js` | The minimap |
| `materials.js` | Shaders and lighting |
| `layers.js`, `roofs.js` | Buildings, roofs and trees |
| `light.js` | The three lights in the Light menu |
| `occlusion.js` | Ambient occlusion, sky, haze and tone |

## Levels of detail

The page draws three levels of ground. Within about 350 m of the camera it uses the detailed tiles, and out to 1.4 km the coarse ones. Beyond that it merges each 4 × 4 group of coarse tiles into one simplified block. Trees also have three levels. Buildings have one, in 512 m cells.

A hand-made model replaces its generated building when the camera comes within 250 m plus four times the model's radius, and goes again 20% farther out. The generated building's walls still stop the car, along with any barriers the model lists. The format is in [`overrides/MODELS.md`](../overrides/MODELS.md).

## Open at a fixed view

Add a camera position to the address to open the page there, such as `map.html#532705,181116,14,-28,60,42`. The numbers are the target's easting, northing and height, then the camera's offset from it in metres to the east, up and to the south. The view settles onto the ground or bridge nearest that height. A location name also works, such as `map.html#bank`.

## Light

The **Light** menu has three settings: **Clear day**, **Golden hour** and **Dusk**, when about a third of the windows light up. The page starts on **Clear day**. `light.js` holds the sun, sky, haze and window lamps for each.

## Drive

Choose **Drive** to start on a nearby road. The car can leave the road and cross pavements, grass and bare ground at the selected level. Try **Holborn Viaduct** and **Farringdon Street below** to drive above and below the same junction.

Use **WASD** or the **arrow keys** to steer, accelerate and reverse. Press **Space** to brake, hold **Shift** for the handbrake to slide or spin the car, press **R** to return to the starting point or **Esc** to resume exploring. Press **M** to mute or unmute driving sounds. The handbrake starts a drift, which holds under power until you straighten up. Kerbs slow the car, and pavements and grass drag more than the road. Buildings stop the car while the **Buildings** layer is on, and a glancing hit turns it along the wall. Water and the map edge also stop it. The camera moves in when a wall is in its way. Driving mode does not simulate traffic.

While driving, the view reaches 1.6 km. If frames slow down, the map turns off ambient occlusion and then lowers the resolution until driving is smooth again.

A game controller also works, including a PS5 DualSense connected to a Mac by USB or Bluetooth. Press any button after the page loads so the browser can see it.

| Action | Controller |
| --- | --- |
| Steer | Left stick |
| Look around | Right stick |
| Accelerate | R2 |
| Brake and reverse | L2 |
| Handbrake | Cross or Square |
| Restart | Triangle |
| Mute or unmute | Create |
| Exit driving | Options |

## Minimap

The minimap in the lower-right corner shows the static map around the view or the car, with an arrow for the heading. Scroll over it or use **+** and **−** to zoom. Click it to drive from the nearest road to that point. `build.py` cuts `out/map.png` into the squares in `out/minimap/`. Keep that folder beside `out/map.html`.
