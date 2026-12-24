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
| `plane.js`, `aircraft.js` | Flight, landing and the three plane models |
| `collide.js` | Ground heights, walls, roofs and the camera's line of sight |
| `models.js` | Hand-made 3D models |
| `minimap.js` | The minimap |
| `materials.js` | Shaders and lighting |
| `layers.js`, `roofs.js` | Buildings, roofs and trees |
| `doors.js`, `trims.js`, `squares.js` | Doors, shopfronts, ledges, window surrounds, dormers and chimney pots near the camera |
| `light.js` | The three lights in the Light menu |
| `occlusion.js` | Ambient occlusion, sky, haze and tone |
| `glass.js`, `water.js` | Sky, windows and water shaders |

## Levels of detail

The page draws three levels of ground. Within about 350 m of the camera it uses the detailed tiles, and out to 1.4 km the coarse ones. Beyond that it merges each 4 × 4 group of coarse tiles into one simplified block. Trees also have three levels. Buildings have one, in 512 m cells.

A hand-made model replaces its generated building when the camera comes within 250 m plus four times the model's radius, and goes again 20% farther out. The generated building's walls still stop the car, along with any barriers the model lists. A bridge shows its simple model beyond that distance instead, and that simple model is always its solid shape. The format is in [`overrides/MODELS.md`](../overrides/MODELS.md).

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

Choose **Walk** to start on the nearest road. Choose a plane beside **Fly**, then press **Fly** to start in level flight above the view. The **Trainer** has a high wing and fixed wheels. The **Fighter** rolls fastest. The **Business jet** needs the most room to land.

Press **F** to get out of a car or a stopped plane. Walk back beside it and press **F** to get in. Elsewhere on foot, **F** starts a flight. In the air, **F** opens a parachute.

The panel shows airspeed in knots, estimated clearance in metres and climb or descent in metres per second. The throttle stays where you set it. Bank to turn and pull back a little to hold height. Release the stick to level the wings. If the stall warning appears, ease forward and add power. A stall drops the nose and a crash starts a fresh flight overhead.

To land, line up with a long, clear stretch of park, road or bridge. Reduce power early, lower the wheels and extend the flaps in steps. With full flaps, aim for about 55 knots in the trainer, 82 in the fighter or 105 in the jet. Level the wings and ease the nose up just before touchdown. A hard landing bounces. Close the throttle and hold the brake to stop.

To take off again, release the brake and raise the throttle to full. Steer with the rudder. With full flaps, pull back gently as you approach 48, 70 or 86 knots respectively. Once clear, raise the wheels if they retract. Let the plane gain speed before raising the flaps.

| Action | Keyboard | Controller |
| --- | --- | --- |
| Walk, or steer the parachute | **WASD** or the arrow keys | Left stick |
| Run | Hold **Shift** | R2 |
| Jump | **Space** | Cross |
| Roll | **A** and **D** | Left stick left and right |
| Dive and climb | **W** and **S** | Left stick forward and back |
| Rudder and ground steering | **Q** and **E** | L1 and R1 |
| Raise or lower throttle | **Shift** or **X** | R2 or L2 |
| Cycle flaps through 0°, 15° and 30° | **B** | Square |
| Raise or lower landing gear | **G** | Circle |
| Wheel brakes | Hold **Space** | Hold Cross |
| Next plane in the air | **V** | D-pad right |
| Restart flight | **R** | D-pad up |
| Look around | Mouse | Right stick |
| Get out, in, or jump | **F** | Triangle |
| Free camera, and back | **C** | Create |
| Exit | **Esc** | Options |

If the browser does not hand over the mouse, drag to look instead. In the free camera, **E** and **Q** go up and down.

## Minimap

The minimap in the lower-right corner shows the static map around the view or the car, with an arrow for the heading. Scroll over it or use **+** and **−** to zoom. Click it to drive from the nearest road to that point. `build.py` cuts `out/map.png` into the squares in `out/minimap/`. Keep that folder beside `out/map.html`.
