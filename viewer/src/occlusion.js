import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { detail } from './detail.js';
import { cloudShader, skyShader } from './glass.js';
import { LAKE, RIVER, waterShader } from './water.js';
import { SAOShader } from 'three/addons/shaders/SAOShader.js';

// The colour pass averages four samples along each edge, in linear light. One sun glint would outshine
// the other three and leave a jagged white line, so squeeze every sample below 1 first. The last pass
// undoes it. Glints also stop at a brightness that still shows the shape of the metal.
THREE.ShaderChunk.tonemapping_fragment = THREE.ShaderChunk.tonemapping_fragment.replace('#endif', `
  #else
    float peak = max(gl_FragColor.r, max(gl_FragColor.g, gl_FragColor.b));
    gl_FragColor.rgb *= min(1.0, GLINT / max(peak, .0001)) / (1.0 + min(peak, GLINT));
  #endif`.replaceAll('GLINT', '1.4'));

// Finish the picture: ambient occlusion, sky, haze and tone. Reuse the colour pass's depth buffer. The stock SAOPass renders the whole scene again.
export function setupOcclusion(renderer, scene, camera, light, redraw) {
  // Leave out the occlusion once frames are too slow for it.
  let on = detail.occlusion;

  // Leave the sky transparent in the colour pass.
  renderer.setClearColor(0, 0);
  const colour = new THREE.WebGLRenderTarget(1, 1, { depthTexture: new THREE.DepthTexture(1, 1, THREE.FloatType), samples: detail.samples,
    type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const shade = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false });
  const sao = new FullScreenQuad(new THREE.ShaderMaterial({
    uniforms: THREE.UniformsUtils.clone(SAOShader.uniforms),
    defines: { ...SAOShader.defines, NUM_SAMPLES: 11 },
    // Align half-resolution samples with the centres of full-resolution depth texels.
    vertexShader: 'uniform vec2 size;\n' + SAOShader.vertexShader.replace('vUv = uv;', 'vUv = uv + .25 / size;'),
    // Reconstruct normals from depth, as there is no normal pass.
    fragmentShader: SAOShader.fragmentShader.replace(
      'return unpackRGBToNormal( texture2D( tNormal, screenPosition ).xyz );',
      'return normalize( cross( dFdx( viewPosition ), dFdy( viewPosition ) ) );')
  }));
  const uniforms = sao.material.uniforms;
  uniforms.tDepth.value = colour.depthTexture;
  uniforms.cameraProjectionMatrix.value = camera.projectionMatrix;
  uniforms.cameraInverseProjectionMatrix.value = camera.projectionMatrixInverse;
  uniforms.bias.value = .35;
  uniforms.intensity.value = .23;

  const spiral = Array.from({ length: 12 }, (_, i) => [Math.cos, Math.sin].map(f => (f(i * 2.39996) * Math.sqrt((i + .5) / 12)).toFixed(5)))
    .map(p => `vec2(${p})`).join(', ');
  // Smooth away the grain of a few samples, and let some light into the deepest gaps.
  const soft = shade.clone();
  const smooth = new FullScreenQuad(new THREE.ShaderMaterial({
    uniforms: { shade: { value: shade.texture }, size: uniforms.size },
    vertexShader: SAOShader.vertexShader,
    fragmentShader: `
      uniform sampler2D shade;
      uniform vec2 size;
      varying vec2 vUv;
      const vec2 SPIRAL[12] = vec2[](${spiral});
      void main() {
        float ao = 0.0;
        for (int i = 0; i < 12; i++) ao += texture2D(shade, vUv + SPIRAL[i] * 2.6 / size).r / 12.0;
        gl_FragColor = vec4(vec3(.28 + .72 * ao), 1.0);
      }`
  }));
  const shared = {
    colour: { value: colour.texture }, shade: { value: soft.texture }, sceneDepth: { value: colour.depthTexture },
    size: uniforms.size, cameraNear: uniforms.cameraNear, cameraFar: uniforms.cameraFar,
    unproject: { value: camera.projectionMatrixInverse }, toWorld: { value: camera.matrixWorld },
    toView: { value: camera.matrixWorldInverse }, project: { value: camera.projectionMatrix }, tide: { value: 0 },
    occluded: { value: 1 }, single: { value: 0 }, hazeNear: { value: 0 }, hazeFar: { value: 1 }, limit: { value: 1 },
    ...light.sky,
    haze: { value: 0 }, saturation: { value: 1 }, contrast: { value: 1 }
  };
  // One version leaves out the water. A large shader is slower even where it skips most of its work.
  const finish = wet => new FullScreenQuad(new THREE.ShaderMaterial({
    defines: wet ? { WATER: 1 } : {},
    uniforms: shared,
    vertexShader: SAOShader.vertexShader,
    fragmentShader: `
      #include <packing>
      uniform sampler2D colour, shade, sceneDepth;
      uniform vec2 size;
      uniform mat4 unproject, toWorld;
      uniform float cameraNear, cameraFar, occluded, single, hazeNear, hazeFar, limit, haze, saturation, contrast;
      varying vec2 vUv;
      // Nothing is drawn where the depth is that of the far end, which is 0 with reversed depth.
      #ifdef USE_REVERSED_DEPTH_BUFFER
        #define EMPTY(d) (d <= 0.0)
        #define NEARER max
      #else
        #define EMPTY(d) (d >= 1.0)
        #define NEARER min
      #endif

      ${skyShader}
      ${cloudShader}
      uniform vec3 sunshine;
      #ifdef WATER
        ${waterShader}
      #endif
      vec3 sky(vec3 dir) {
        // Below the horizon, past the edge of the map, fade to a deeper blue.
        vec3 c = mix(clouds(dir), horizon * .3 + zenith * .5, 1.0 - exp(min(dir.y, 0.0) * 1.8));
        float s = max(dot(dir, sunward), 0.0);
        return c + glow * 14.0 * smoothstep(.99985, .99995, s);
      }

      // How bright a pixel looks. The sky, which is still empty, counts as white.
      float look(vec4 c) { return mix(1.0, sqrt(dot(c.rgb, vec3(.3, .6, .1))), min(c.a, 1.0)); }
      // Smooth the edges where the picture has one sample for each pixel: blur a little along an edge, as FXAA does.
      vec4 smoothed(vec4 middle) {
        vec2 e = .5 / size;
        float a = look(textureLod(colour, vUv - e, 0.0)), b = look(textureLod(colour, vUv + vec2(e.x, -e.y), 0.0)),
          c = look(textureLod(colour, vUv + vec2(-e.x, e.y), 0.0)), d = look(textureLod(colour, vUv + e, 0.0)), m = look(middle);
        float low = min(m, min(min(a, b), min(c, d))), high = max(m, max(max(a, b), max(c, d)));
        if (high - low < .06) return middle;
        vec2 along = vec2(c + d - a - b, a + c - b - d);
        along = clamp(along / (min(abs(along.x), abs(along.y)) + max((a + b + c + d) * .03, .008)), -8.0, 8.0) * e;
        vec4 near = .5 * (textureLod(colour, vUv - along / 6.0, 0.0) + textureLod(colour, vUv + along / 6.0, 0.0));
        vec4 wide = .5 * near + .25 * (textureLod(colour, vUv - along * .5, 0.0) + textureLod(colour, vUv + along * .5, 0.0));
        float l = look(wide);
        return l < low || l > high ? near : wide;
      }

      void main() {
        float ao = occluded > .5 ? texture2D(shade, vUv).r : 1.0;
        // Partly covered pixels hold colour scaled by coverage. Undo that, then lay them over the sky.
        vec4 drawn = textureLod(colour, vUv, 0.0);
        if (single > .5) drawn = smoothed(drawn);
        // The glow under the car adds up to more than full coverage.
        float mark = drawn.a;
        drawn.a = min(drawn.a, 1.0);
        vec3 c = drawn.rgb / max(drawn.a, .001);
        c *= ao / max(1.0 - max(c.r, max(c.g, c.b)), .01);
        vec4 far = unproject * vec4(vUv * 2.0 - 1.0, 1.0, 1.0);
        vec3 ray = normalize(far.xyz / far.w), dir = normalize(mat3(toWorld) * ray);
        float depth = texture2D(sceneDepth, vUv).x;
        if (EMPTY(depth) && drawn.a > 0.0) {
          // Depth keeps one sample of an edge. Where that is the sky, borrow a neighbour for the haze.
          vec2 e = .5 / size;
          depth = NEARER(NEARER(texture2D(sceneDepth, vUv + vec2(e.x, 0)).x, texture2D(sceneDepth, vUv - vec2(e.x, 0)).x),
                      NEARER(texture2D(sceneDepth, vUv + vec2(0, e.y)).x, texture2D(sceneDepth, vUv - vec2(0, e.y)).x));
        }
        if (!EMPTY(depth)) {
          float distance = perspectiveDepthToViewZ(depth, cameraNear, cameraFar) / ray.z;
          #ifdef WATER
          float wet = smoothstep(1.7, ${RIVER}.0, mark);
          if (wet > 0.0) {
            vec3 world = toWorld[3].xyz + dir * distance;
            // How much water one pixel covers, longest away from the eye.
            float pixel = distance * unproject[1][1] / size.y / max(-dir.y, .02) * .6;
            c = mix(c, water(c, dir, ray * distance, world, pixel, smoothstep(${RIVER}.5, ${LAKE}.0 - .5, mark)), wet);
          }
          #endif
          float amount = 1.0 - exp(-pow(max(0.0, distance - hazeNear) / (hazeFar * 1.1), 1.35) * haze * 1.6);
          amount = max(amount, smoothstep(limit * .82, limit, distance));
          c = mix(c, air(normalize(vec3(dir.x, max(dir.y, .015), dir.z))), amount);
        }
        // Clouds are slow to draw, so skip them where something covers the sky.
        gl_FragColor = vec4(drawn.a < 1.0 ? mix(sky(dir), c, drawn.a) : c, 1.0);
        #include <tonemapping_fragment>
        c = mix(vec3(dot(gl_FragColor.rgb, vec3(.2126, .7152, .0722))), gl_FragColor.rgb, saturation);
        c = max(vec3(0), (pow(max(c, 0.0), vec3(1.0 / 2.2)) - .45) * contrast + .45);
        // A little noise hides the bands in a smooth sky.
        gl_FragColor.rgb = pow(c, vec3(2.2)) + (skyHash(vUv * 4000.0) - .5) / 400.0;
        #include <colorspace_fragment>
      }`
  }));

  const dry = finish(false), wet = finish(true);
  let waves = false;
  let last = 0;
  // Haze starts at near and thickens towards far. Nothing shows beyond limit. water says whether any is in view.
  function render(now, near, far, water, limit = 1e9) {
    const blend = shared, { chosen } = light;
    for (const key of ['haze', 'saturation', 'contrast']) blend[key].value = chosen[key];
    // Let the water move while the view does, and rest with it.
    blend.tide.value += Math.min(50, now - last) / 1000;
    last = now;
    blend.occluded.value = Number(on);
    blend.single.value = Number(!colour.samples);
    blend.hazeNear.value = near;
    blend.hazeFar.value = far;
    blend.limit.value = limit;
    const { width, height } = renderer.domElement;
    // Only water reads the smaller copies, but the texture needs them once at each new size.
    colour.texture.generateMipmaps = water || colour.width !== width || colour.height !== height;
    colour.setSize(width, height);
    shade.setSize(Math.ceil(width / 2), Math.ceil(height / 2));
    soft.setSize(shade.width, shade.height);
    uniforms.size.value.set(shade.width, shade.height);
    uniforms.cameraNear.value = camera.near;
    // Three's SAO shader expresses its falloff and bias relative to the far
    // plane, which is closer while driving.
    uniforms.cameraFar.value = camera.far;
    uniforms.scale.value = camera.far / 8;
    uniforms.minResolution.value = .04 / camera.far;
    uniforms.kernelRadius.value = shade.height * .055;
    renderer.setRenderTarget(colour);
    renderer.render(scene, camera);
    if (on) {
      renderer.setRenderTarget(shade);
      renderer.setClearColor(0xffffff, 1);
      sao.render(renderer);
      renderer.setRenderTarget(soft);
      smooth.render(renderer);
      renderer.setClearColor(0, 0);
    }
    renderer.setRenderTarget(null);
    (water && waves ? wet : dry).render(renderer);
  }
  // Drop the occlusion. Return whether that was still possible.
  render.simplify = () => on && !(on = false);
  render.reset = () => {
    on = detail.occlusion;
    if (colour.samples === detail.samples) return;
    colour.samples = detail.samples;
    colour.dispose();
  };
  // Build the shaders of something before it shows. That can take seconds, and the page would stand still for them.
  render.prepare = object => {
    renderer.setRenderTarget(colour);
    const built = renderer.compileAsync(object, camera, scene);
    renderer.setRenderTarget(null);
    return built;
  };
  // Those of the picture itself. Without the water it can start.
  const own = pass => renderer.compileAsync(new THREE.Mesh(new THREE.PlaneGeometry().deleteAttribute('normal'), pass.material), camera);
  render.start = () => {
    own(wet).then(() => {
      waves = true;
      redraw();
    });
    return own(dry);
  };
  return render;
}
