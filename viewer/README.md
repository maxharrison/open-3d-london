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
| `vehicles.js` | Vehicle models, handling and engine settings |
| `roam.js`, `person.js` | Walking, the free camera and changing between car, person and plane |
| `plane.js` | The plane |
| `collide.js` | Ground heights, walls, roofs and the camera's line of sight |
| `models.js` | Hand-made 3D models |
| `minimap.js` | The minimap |
| `materials.js` | Shaders and lighting |
| `layers.js`, `roofs.js` | Buildings, roofs and trees |
| `light.js` | The three lights in the Light menu |
| `occlusion.js` | Ambient occlusion, sky, haze and tone |
| `glass.js`, `water.js` | Sky, windows and water shaders |

## Levels of detail

The page draws three levels of ground. Within about 350 m of the camera it uses the detailed tiles, and out to 1.4 km the coarse ones. Beyond that it merges each 4 × 4 group of coarse tiles into one simplified block. Trees also have three levels. Buildings have one, in 512 m cells.

A hand-made model replaces its generated building when the camera comes within 250 m plus four times the model's radius, and goes again 20% farther out. The generated building's walls still stop the car, along with any barriers the model lists. The format is in [`overrides/MODELS.md`](../overrides/MODELS.md).

## Open at a fixed view

Add a camera position to the address to open the page there, such as `map.html#532705,181116,14,-28,60,42`. The numbers are the target's easting, northing and height, then the camera's offset from it in metres to the east, up and to the south. The view settles onto the ground or bridge nearest that height. A location name also works, such as `map.html#bank`.

## Light

The **Light** menu has three settings: **Clear day**, **Golden hour** and **Dusk**, when about a third of the windows light up. The page starts on **Clear day**. `light.js` holds the sun, sky, haze and window lamps for each.

## Drive

Choose **Sports car**, **London bus**, **Small car** or **Grand tourer** beside **Drive**, then choose **Drive** to start on a nearby road. Press **V** to switch to the next vehicle on the spot. If it does not fit, you keep the current one. The bus needs 4.4 m of headroom and takes wider turns.

Press **F** to get out. Press **F** again beside the vehicle to get back in. The vehicle can leave the road and cross pavements, grass and bare ground at the selected level. Try **Holborn Viaduct** and **Farringdon Street below** to drive above and below the same junction.

Use **WASD** or the **arrow keys** to steer, accelerate and reverse. Press **Space** to brake, hold **Shift** for the handbrake to slide or spin the car, press **R** to return to the starting point or **Esc** to resume exploring. Press **M** to mute or unmute driving sounds. The handbrake starts a drift, which holds under power until you straighten up. Kerbs slow the car, and pavements and grass drag more than the road. Bridge parapets and piers stop it. Buildings stop the car while the **Buildings** layer is on, and a glancing hit turns it along the wall. Water and the map edge also stop it. The camera moves in when a wall is in its way. Driving mode does not simulate traffic.

While driving, the view reaches 1.6 km. If frames slow down, the map turns off ambient occlusion and then lowers the resolution until driving is smooth again.

A game controller also works, including a PS5 DualSense connected to a Mac by USB or Bluetooth. Press any button after the page loads so the browser can see it.

| Action | Controller |
| --- | --- |
| Steer | Left stick |
| Look around | Right stick |
| Accelerate | R2 |
| Brake and reverse | L2 |
| Handbrake | Cross or Square |
| Next vehicle | D-pad right |
| Get out or back in | Triangle |
| Restart | D-pad up |
| Mute or unmute | Create |
| Exit driving | Options |

## Walk and fly

Choose **Walk** to start on the nearest road, or **Fly** to start in a plane 150 m above the view. **F** moves between them all:

- In a vehicle, get out and leave it parked.
- Beside the vehicle, get back in.
- Anywhere else on foot, start flying above that spot.
- In the plane, jump out with a parachute.

Buildings, roofs and the ground stop you. Water stops you on foot. The plane needs speed to stay up, and its nose drops when it is slow. It bounces off buildings, lands on roads, grass and roofs if you come in gently, and skims over water.

| Action | Keyboard | Controller |
| --- | --- | --- |
| Walk, or steer the parachute | **WASD** or the arrow keys | Left stick |
| Run | Hold **Shift** | R2 |
| Jump | **Space** | Cross |
| Turn the plane | **A** and **D** | Left stick |
| Dive and climb | **W** and **S** | Left stick forward and back |
| Fly faster, and take off | Hold **Shift** | R2 |
| Fly slower, and brake | Hold **Space** | L2 |
| Look around | Mouse | Right stick |
| Get out, in, or jump | **F** | Triangle |
| Free camera, and back | **C** | Create |
| Exit | **Esc** | Options |

If the browser does not hand over the mouse, drag to look instead. In the free camera, **E** and **Q** go up and down.

## Minimap

The minimap in the lower-right corner shows the static map around the view or the car, with an arrow for the heading. Scroll over it or use **+** and **−** to zoom. Click it to drive from the nearest road to that point. `build.py` cuts `out/map.png` into the squares in `out/minimap/`. Keep that folder beside `out/map.html`.
