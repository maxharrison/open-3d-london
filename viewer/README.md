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
| `pad.js` | Reading a controller, its button names and turning the camera |
| `drive.js` | Driving |
| `vehicles.js` | Vehicle models, handling and engine settings |
| `roam.js`, `person.js` | Walking, the free camera and changing between car, person and plane |
| `plane.js`, `aircraft.js` | Flight, landing and the three plane models |
| `landing.js` | The landing places on the minimap |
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

## Controls

The controls follow GTA V. A controller also works, including a PS5 DualSense connected to a Mac by USB or Bluetooth. Press any button after the page loads so the browser can see it. The panel names the buttons of the controller in use. Xbox controllers use the buttons in the same places.

These work everywhere:

| Action | Keyboard and mouse | PlayStation | Xbox |
| --- | --- | --- | --- |
| Look around | Mouse, or drag while driving | Right stick | Right stick |
| Look behind | Hold **C** | Hold R3 | Hold RS |
| Change the camera distance | **V** | Create | View |
| Get in, get out, jump from a plane | **F** | Triangle | Y |
| Exit | **Esc** | Options | Menu |

The right stick sets how fast the camera turns, up to 126° a second. The camera slides back behind you after three seconds without input. On foot it does so only while you walk.

## Drive

Choose **Sports car**, **London bus**, **Small car** or **Grand tourer** beside **Drive**, then choose **Drive** to start on a nearby road.

| Action | Keyboard | PlayStation | Xbox |
| --- | --- | --- | --- |
| Steer | **A** and **D** | Left stick | Left stick |
| Accelerate | **W** | R2 | RT |
| Brake and reverse | **S** | L2 | LT |
| Handbrake | **Space** | R1 | RB |
| Next vehicle | **N** | D-pad right | D-pad right |
| Restart | **R** | D-pad up | D-pad up |
| Mute or unmute | **M** | D-pad left | D-pad left |

The arrow keys also drive. The next vehicle appears on the spot. If it does not fit, you keep the current one. The bus needs 4.4 m of headroom and takes wider turns.

Get out, walk back beside the vehicle and press the same button to get in. The vehicle can leave the road and cross pavements, grass and bare ground at the selected level. Try **Holborn Viaduct** and **Farringdon Street below** to drive above and below the same junction.

The handbrake starts a drift, which holds under power until you straighten up. Kerbs slow the car, and pavements and grass drag more than the road. Bridge parapets and piers stop it. Buildings stop the car while the **Buildings** layer is on, and a glancing hit turns it along the wall. Water and the map edge also stop it. The camera moves in when a wall is in its way. Driving mode does not simulate traffic.

While driving, the view reaches 1.6 km. If frames slow down, the map turns off ambient occlusion and then lowers the resolution until driving is smooth again.

## Walk and fly

### Walk

Choose **Walk** to start on the nearest road.

| Action | Keyboard | PlayStation | Xbox |
| --- | --- | --- | --- |
| Walk, or steer the parachute | **WASD** or the arrow keys | Left stick | Left stick |
| Run | Hold **Shift** | Hold Cross | Hold A |
| Jump | **Space** | Square | X |
| Free camera, and back | **T** | D-pad left | D-pad left |

Away from a car or a plane, **F** or Triangle starts a flight. In the free camera, **E** and **Q** go up and down.

### Fly

Choose a plane beside **Fly**, then press **Fly** to start in level flight above the view. The **Trainer** has a high wing and fixed wheels. The **Fighter** rolls fastest. The **Business jet** needs the most room to land.

| Action | Keyboard | PlayStation | Xbox |
| --- | --- | --- | --- |
| Dive and climb | **↑** and **↓**, or numpad **8** and **5** | Left stick forward and back | Left stick forward and back |
| Roll | **←** and **→**, or numpad **4** and **6** | Left stick left and right | Left stick left and right |
| Rudder | **A** and **D** | L1 and R1 | LB and RB |
| Faster | **W** | R2 | RT |
| Slower. Brake and reverse on the ground | **S** | L2 | LT |
| Wheels up or down | **G** | L3 | LS |
| Flaps: 0°, 15°, 30°, then automatic | **B** | D-pad down | D-pad down |
| Next plane | **N** | D-pad right | D-pad right |
| Restart in the air | **R** | D-pad up | D-pad up |
| Free camera, and back | **T** | D-pad left | D-pad left |

Let go of everything and the plane flies level and holds its speed. Bank to turn, and pull back to turn tighter. Tight turns and climbs cost speed, and dives gain it. If the stall warning appears, push forward and add power.

The planes roll, loop and fly upside down. Hold the stick to one side for a roll. Pull back at full power for a loop. The fighter does everything quickly. The trainer and the jet loop best after a dive, and the jet stalls at the top without one. Upside down, push the stick forward a little to hold height, and let go of it to roll back upright.

The large numbers on the panel are the speed in knots, the height above the ground in metres and the climb or descent in metres per second. They turn orange when you sink too fast near the ground.

To land:

1. Pick a landing place. The minimap marks long parks, roads and a bridge, and names the nearest one. Any long, clear stretch works.
2. Line up with it from about a kilometre away and hold **S** or L2. The plane slows down to the landing speed on the panel. The flaps and wheels come out by themselves.
3. Steer the soft shadow below the plane onto the strip. Ease the nose up a little just above the ground.
4. Keep holding **S** or L2 to brake.

A firm landing bounces. Only a very hard or steep one, a wall or the river ends the flight, and a new one starts overhead.

After a stop, get out and walk around. The same plane waits for you. To take off, hold **W** or R2 and steer with the left stick or the rudder. Pull back gently once the plane is fast enough. To turn round, taxi slowly with the stick to one side. A new press of **S** or L2 after a stop backs up.

## Minimap

The minimap in the lower-right corner shows the static map around the view or the car, with an arrow for the heading. While you fly it also shows landing places. Scroll over it or use **+** and **−** to zoom. Click it to drive from the nearest road to that point. `build.py` cuts `out/map.png` into the squares in `out/minimap/`. Keep that folder beside `out/map.html`.
