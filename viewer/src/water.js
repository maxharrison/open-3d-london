// Water is drawn as a matt, muddy surface with a mark in its alpha. The last pass finds the mark and adds
// waves, reflections of the finished picture and the sun, where it knows what the rest of the frame shows.
export const RIVER = 3, LAKE = 5;

export const waterShader = `
  uniform mat4 toView, project;
  uniform float tide;

  // The slope of one set of waves. Each is turned to its own angle, so no grid shows from above.
  vec2 ripple(vec2 p, float turn, float metres, float drift) {
    float s = sin(turn), c = cos(turn);
    vec2 q = mat2(c, -s, s, c) * p / vec2(metres * 1.7, metres) + vec2(turn * 17.0, tide * drift / metres);
    float h = skyNoise(q);
    vec2 slope = vec2(skyNoise(q + vec2(.12, 0)) - h, skyNoise(q + vec2(0, .12)) - h) / .12;
    return slope * mat2(c, -s, s, c);
  }
  // Return the slope of the surface and, in z, how much of it is too fine to see from here.
  vec3 waves(vec2 p, float pixel, float calm) {
    vec2 slope = vec2(0);
    float lost = 0.0;
    float gust = .45 + 1.1 * smoothstep(.25, .75, .6 * skyNoise(p / 83.0) + .4 * skyNoise(p.yx / 31.0 + 9.0));
    vec4 sizes = vec4(9.0, 3.1, 1.15, .42), steep = vec4(.022, .05, .075, .06), turns = vec4(.35, 1.15, -.55, 2.2);
    for (int i = 0; i < 4; i++) {
      float seen = 1.0 - smoothstep(.12, .5, pixel / sizes[i]);
      if (seen > 0.0) slope += seen * steep[i] * ripple(p, turns[i], sizes[i], .5 + .35 * float(i));
      lost += (1.0 - seen) * steep[i] * steep[i];
    }
    float strength = gust * mix(1.0, .3, calm);
    return vec3(slope * strength, lost * strength * strength);
  }
  // Follow a reflected ray across the picture until it passes behind something. Return its colour and how sure it is.
  // Rough water spreads what it mirrors, so read a smaller, softer copy of the picture there.
  vec4 mirror(vec3 from, vec3 ray, float rough) {
    float reach = 1.5 + length(from) * .02, behind = 0.0;
    vec3 at = from, last = from;
    for (int i = 0; i < 20; i++) {
      last = at;
      at += ray * reach;
      reach *= 1.32;
      vec4 q = project * vec4(at, 1.0);
      vec2 uv = q.xy / q.w * .5 + .5;
      if (q.w <= 0.0 || uv.x <= 0.0 || uv.x >= 1.0 || uv.y >= 1.0 || uv.y <= 0.0) return vec4(0);
      float depth = texture2D(sceneDepth, uv).x;
      behind = perspectiveDepthToViewZ(depth, cameraNear, cameraFar) - at.z;
      // Pass behind something that stands well in front of the ray, such as a bridge between it and the eye.
      if (!EMPTY(depth) && behind > 0.0 && behind < 2.0 + reach * 1.5) {
        for (int k = 0; k < 6; k++) {
          vec3 middle = (last + at) * .5;
          q = project * vec4(middle, 1.0);
          uv = q.xy / q.w * .5 + .5;
          depth = texture2D(sceneDepth, uv).x;
          behind = perspectiveDepthToViewZ(depth, cameraNear, cameraFar) - middle.z;
          if (!EMPTY(depth) && behind > 0.0) at = middle;
          else last = middle;
        }
        vec4 found = textureLod(colour, uv, clamp(log2(1.0 + rough * 220.0), 0.0, 5.0));
        // Water does not mirror water.
        if (textureLod(colour, uv, 0.0).a > 1.6) return vec4(0);
        vec3 c = found.rgb / max(found.a, .001);
        vec2 edge = smoothstep(vec2(0), vec2(.06), uv) * smoothstep(vec2(0), vec2(.06), 1.0 - uv);
        return vec4(c / max(1.0 - max(c.r, max(c.g, c.b)), .01), edge.x * edge.y * min(found.a, 1.0));
      }
    }
    return vec4(0);
  }
  // Where the picture shows something, seen from the eye.
  vec3 shown(vec2 uv) {
    float z = perspectiveDepthToViewZ(texture2D(sceneDepth, uv).x, cameraNear, cameraFar);
    return vec3((uv * 2.0 - 1.0) * -z / vec2(project[0][0], project[1][1]), z);
  }
  // Look a step around on the surface for land at the water's height, and return how close the bank is.
  // Skip upright walls, where the water is as deep and rough as elsewhere.
  float bank(vec3 world) {
    float near = 0.0;
    for (int i = 0; i < 12; i++) {
      float turn = float(i) * 2.39996, away = 2.6 * sqrt((float(i) + .5) / 12.0);
      vec3 there = world + vec3(cos(turn), 0, sin(turn)) * away;
      vec4 q = toView * vec4(there, 1.0), above = project * (q + toView[1] * .5);
      float z = q.z;
      q = project * q;
      vec2 uv = q.xy / q.w * .5 + .5;
      if (textureLod(colour, uv, 0.0).a > 1.6) continue;
      vec3 land = shown(uv), rise = shown(above.xy / above.w * .5 + .5) - land;
      float upright = abs(dot(normalize(rise), toView[1].xyz));
      near += step(abs(land.z - z), 2.5) * (1.0 - smoothstep(.55, .85, upright)) / 12.0;
    }
    return smoothstep(0.0, .6, near);
  }
  vec3 water(vec3 body, vec3 dir, vec3 view, vec3 world, float pixel, float calm) {
    vec3 wave = waves(world.xz, pixel, calm);
    vec3 n = normalize(vec3(-wave.x, 1.0, -wave.y));
    // Waves that face the eye hide those behind them, so distant water never mirrors as much as glass.
    float rough = sqrt(wave.z), facing = max(dot(n, -dir), 0.0);
    float shine = .02 + .98 * pow(1.0 - max(facing, .1 + rough * 1.4), 5.0);
    vec3 up = reflect(dir, n);
    up.y = abs(up.y) + rough * .8;
    // Scatter by the waves too small to draw, or a far wall of windows mirrors as a neat grid.
    up += (vec3(skyHash(gl_FragCoord.xy), skyHash(gl_FragCoord.yx + 71.0), skyHash(gl_FragCoord.xy + 37.0)) - vec3(.5, .2, .5)) * rough * .5;
    up = normalize(up);
    vec3 seen = pixel < .6 ? cloudy(up) : air(up);
    // Looking straight down, the mirror image is too faint to be worth the search.
    vec4 hit = shine < .035 ? vec4(0) : mirror(view, normalize(mat3(toView) * up), rough);
    seen = mix(seen, hit.rgb, hit.a);
    // Mud and weed drift in broad streaks.
    float silt = .6 * skyNoise(world.xz / vec2(140.0, 45.0)) + .4 * skyNoise(world.zx / 23.0 + 4.0);
    body *= .75 + .5 * silt;
    // Shallow water at the bank is paler, calmer and wet at the very edge.
    float shore = pixel < .25 ? bank(world) * (1.0 - smoothstep(.1, .25, pixel)) : 0.0;
    body = mix(body, body * vec3(1.45, 1.35, 1.15), shore * (1.0 - .9 * smoothstep(.65, 1.0, shore)));
    shine *= 1.0 - .55 * shore;
    // The sun, spread by the waves that are too small to draw.
    vec3 between = normalize(sunward - dir);
    float spread = .0035 + 2.0 * wave.z, c = max(dot(n, between), 0.0), t = c * c * (spread - 1.0) + 1.0;
    float glint = spread / (3.14 * t * t) * (.02 + .98 * pow(1.0 - max(dot(between, -dir), 0.0), 5.0)) * .25;
    // From above, broken crests catch sunlight even away from the sun's reflection. Fade them into the water at map scale.
    float river = (1.0 - calm) * smoothstep(.15, .55, -dir.y) * (1.0 - smoothstep(.6, 2.0, pixel));
    float crest = smoothstep(.014, .11, dot(n.xz, sunward.xz));
    shine += river * (.045 + .18 * crest);
    glint += .08 * river * crest * crest;
    return mix(body, seen, shine) + min(sunshine * 3.14 * glint, vec3(1.6)) * (1.0 - hit.a);
  }
`;
