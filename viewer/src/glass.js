// The sky as a function of direction, for the background and for reflections in windows.
export const skyShader = `
  uniform vec3 sunward, zenith, horizon, glow;
  uniform float cloud;

  float skyHash(vec2 p) {
    vec3 q = fract(p.xyx * vec3(.1031, .1030, .0973));
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
  }
  float skyNoise(vec2 p) {
    vec2 c = floor(p), f = smoothstep(0.0, 1.0, fract(p));
    return mix(mix(skyHash(c), skyHash(c + vec2(1,0)), f.x), mix(skyHash(c + vec2(0,1)), skyHash(c + 1.0), f.x), f.y);
  }
  // The clear sky, brighter towards the sun. Haze takes its colour from here too.
  vec3 air(vec3 dir) {
    float up = max(dir.y, 0.0), s = max(dot(dir, sunward), 0.0);
    return mix(horizon, zenith, 1.0 - exp(-up * 4.2)) + glow * (.22 * pow(s, 6.0) + .5 * pow(s, 48.0)) * (1.0 - .6 * up);
  }
  vec3 cloudy(vec3 dir) {
    float s = max(dot(dir, sunward), 0.0);
    vec2 p = dir.xz / (max(dir.y, 0.0) + .12) * 1.6;
    float n = .5 * skyNoise(p) + .27 * skyNoise(p * 2.3 + 7.0) + .15 * skyNoise(p * 5.1 + 3.0) + .08 * skyNoise(p * 11.0);
    vec3 lining = (horizon * .9 + zenith * .4 + glow * (.28 + .9 * pow(s, 5.0))) * (1.15 - .5 * smoothstep(.6, .9, n));
    return mix(air(dir), lining, smoothstep(.5, .78, n) * cloud * smoothstep(.01, .16, dir.y));
  }
`;

// What a window shows: the sky or an invented street opposite in the reflection, and a room behind.
// Distances are in metres. Directions are along the wall, up and outwards.
export const glassShader = `
  uniform vec3 sunshine;

  vec3 reflection(vec3 ray, vec3 world, vec3 outward, vec2 at, float seed, float blur) {
    float far = 17.0 / max(ray.z, .06);
    vec2 hit = at + ray.xy * far;
    float house = floor(hit.x / 13.0);
    float tall = 12.0 + 13.0 * skyHash(vec2(house + 5.0, seed));
    float open = smoothstep(-blur * 3.0 - .05, blur * 3.0 + .05, hit.y - tall);
    // Clouds are lost in a window a few pixels wide, so save the work.
    vec3 seen = open > 0.0 ? (blur < .2 ? cloudy(world) : air(world)) : vec3(0);
    if (open < 1.0) {
      float tone = skyHash(vec2(house, seed));
      vec2 bay = abs(fract(hit / vec2(2.6, 3.5)) - .5);
      float panes = step(bay.x, .24) * step(bay.y, .3) * (1.0 - smoothstep(.1, .45, blur));
      vec3 front = mix(vec3(.42, .37, .30), vec3(.30, .16, .11), step(.72, tone)) * (.7 + .5 * tone) * mix(1.0 - .28 * (1.0 - panes), .22, panes);
      front = hit.y < 0.0 ? vec3(.11) : front;
      seen = mix(front * (horizon * .3 + sunshine * max(dot(-outward, sunward), 0.0)), seen, open);
    }
    return seen;
  }

  vec3 room(vec2 at, vec2 slope, vec3 size, float seed, float lights) {
    // Follow the line of sight to the first wall, floor or ceiling it meets.
    vec2 reach = (at - size.xy * step(slope, vec2(0))) / (slope + sign(slope) * .0001 + step(abs(slope), vec2(0)) * .0001);
    float d = min(size.z, min(reach.x, reach.y));
    vec2 hit = at - slope * d;
    vec3 paint = mix(vec3(.52, .48, .42), vec3(.36, .40, .42), skyHash(vec2(seed, 3.0)));
    float lamps = 0.0;
    if (d == reach.y) {
      paint = slope.y > 0.0 ? vec3(.17, .14, .12) : vec3(.7);
      vec2 tile = abs(fract(vec2(hit.x / 2.4, d / 2.1)) - .5);
      lamps = step(slope.y, 0.0) * step(tile.x, .32) * step(tile.y, .09) * lights;
    } else if (hit.y < .75 + 1.1 * skyHash(vec2(floor(hit.x / 1.3) + floor(d), seed))) paint *= .3;
    return paint * (horizon * .55 * exp(-d * .33) + vec3(.26, .23, .18) * lights) + vec3(1.0, .88, .68) * lamps;
  }
`;
