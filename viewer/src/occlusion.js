import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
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
  const toggle = document.querySelector('#occlusion');
  toggle.checked = true;
  let automatic = true;
  toggle.onchange = () => {
    automatic = false;
    redraw();
  };

  // Leave the sky transparent in the colour pass.
  renderer.setClearColor(0, 0);
  const colour = new THREE.WebGLRenderTarget(1, 1, { depthTexture: new THREE.DepthTexture(1, 1), samples: 4,
    type: THREE.HalfFloatType });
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

  const vector = () => ({ value: new THREE.Vector3() });
  const combine = new FullScreenQuad(new THREE.ShaderMaterial({
    uniforms: {
      colour: { value: colour.texture }, shade: { value: shade.texture }, sceneDepth: { value: colour.depthTexture },
      size: uniforms.size, cameraNear: uniforms.cameraNear, cameraFar: uniforms.cameraFar,
      unproject: { value: camera.projectionMatrixInverse }, toWorld: { value: camera.matrixWorld },
      occluded: { value: 1 }, hazeNear: { value: 0 }, hazeFar: { value: 1 }, limit: { value: 1 },
      sunward: { value: light.direction }, zenith: vector(), horizon: vector(), glow: vector(),
      cloud: { value: 0 }, haze: { value: 0 }, saturation: { value: 1 }, contrast: { value: 1 }
    },
    vertexShader: SAOShader.vertexShader,
    fragmentShader: `
      #include <packing>
      uniform sampler2D colour, shade, sceneDepth;
      uniform vec2 size;
      uniform mat4 unproject, toWorld;
      uniform float cameraNear, cameraFar, occluded, hazeNear, hazeFar, limit, cloud, haze, saturation, contrast;
      uniform vec3 sunward, zenith, horizon, glow;
      varying vec2 vUv;

      float hash(vec2 p) {
        vec3 q = fract(p.xyx * vec3(.1031, .1030, .0973));
        q += dot(q, q.yzx + 33.33);
        return fract((q.x + q.y) * q.z);
      }
      float noise(vec2 p) {
        vec2 c = floor(p), f = smoothstep(0.0, 1.0, fract(p));
        return mix(mix(hash(c), hash(c + vec2(1,0)), f.x), mix(hash(c + vec2(0,1)), hash(c + 1.0), f.x), f.y);
      }
      // The clear sky, brighter towards the sun. Haze takes its colour from here too.
      vec3 air(vec3 dir) {
        float up = max(dir.y, 0.0), s = max(dot(dir, sunward), 0.0);
        return mix(horizon, zenith, 1.0 - exp(-up * 4.2)) + glow * (.22 * pow(s, 6.0) + .5 * pow(s, 48.0)) * (1.0 - .6 * up);
      }
      vec3 sky(vec3 dir) {
        // Below the horizon, past the edge of the map, fade to a deeper blue.
        vec3 c = mix(air(dir), horizon * .3 + zenith * .5, 1.0 - exp(min(dir.y, 0.0) * 1.8));
        float s = max(dot(dir, sunward), 0.0);
        vec2 p = dir.xz / (max(dir.y, 0.0) + .12) * 1.6;
        float n = .5 * noise(p) + .27 * noise(p * 2.3 + 7.0) + .15 * noise(p * 5.1 + 3.0) + .08 * noise(p * 11.0);
        vec3 lining = (horizon * .9 + zenith * .4 + glow * (.28 + .9 * pow(s, 5.0))) * (1.15 - .5 * smoothstep(.6, .9, n));
        c = mix(c, lining, smoothstep(.5, .78, n) * cloud * smoothstep(.01, .16, dir.y));
        return c + glow * 14.0 * smoothstep(.99985, .99995, s);
      }

      void main() {
        vec2 d = .75 / size;
        float ao = .25 * (texture2D(shade, vUv + d).r + texture2D(shade, vUv - d).r
                        + texture2D(shade, vUv + vec2(d.x, -d.y)).r + texture2D(shade, vUv + vec2(-d.x, d.y)).r);
        // Partly covered pixels hold colour scaled by coverage. Undo that, then lay them over the sky.
        vec4 drawn = texture2D(colour, vUv);
        // The glow under the car adds up to more than full coverage.
        drawn.a = min(drawn.a, 1.0);
        vec3 c = drawn.rgb / max(drawn.a, .001);
        c *= mix(1.0, ao, occluded) / max(1.0 - max(c.r, max(c.g, c.b)), .01);
        vec4 far = unproject * vec4(vUv * 2.0 - 1.0, 1.0, 1.0);
        vec3 ray = normalize(far.xyz / far.w), dir = normalize(mat3(toWorld) * ray);
        float depth = texture2D(sceneDepth, vUv).x;
        if (depth == 1.0 && drawn.a > 0.0) {
          // Depth keeps one sample of an edge. Where that is the sky, borrow a neighbour for the haze.
          vec2 e = .5 / size;
          depth = min(min(texture2D(sceneDepth, vUv + vec2(e.x, 0)).x, texture2D(sceneDepth, vUv - vec2(e.x, 0)).x),
                      min(texture2D(sceneDepth, vUv + vec2(0, e.y)).x, texture2D(sceneDepth, vUv - vec2(0, e.y)).x));
        }
        if (depth < 1.0) {
          float distance = perspectiveDepthToViewZ(depth, cameraNear, cameraFar) / ray.z;
          float amount = 1.0 - exp(-pow(max(0.0, distance - hazeNear) / (hazeFar * 1.1), 1.35) * haze * 1.6);
          amount = max(amount, smoothstep(limit * .82, limit, distance));
          c = mix(c, air(normalize(vec3(dir.x, max(dir.y, .015), dir.z))), amount);
        }
        gl_FragColor = vec4(mix(sky(dir), c, drawn.a), 1.0);
        #include <tonemapping_fragment>
        c = mix(vec3(dot(gl_FragColor.rgb, vec3(.2126, .7152, .0722))), gl_FragColor.rgb, saturation);
        c = max(vec3(0), (pow(max(c, 0.0), vec3(1.0 / 2.2)) - .45) * contrast + .45);
        // A little noise hides the bands in a smooth sky.
        gl_FragColor.rgb = pow(c, vec3(2.2)) + (hash(vUv * 4000.0) - .5) / 400.0;
        #include <colorspace_fragment>
      }`
  }));

  let slow = 0;
  // Haze starts at near and thickens towards far. Nothing shows beyond limit.
  return function render(now, near, far, limit = 1e9) {
    const blend = combine.material.uniforms, { chosen } = light;
    for (const key of ['zenith', 'horizon', 'glow']) blend[key].value.fromArray(chosen[key]);
    for (const key of ['cloud', 'haze', 'saturation', 'contrast']) blend[key].value = chosen[key];
    blend.occluded.value = Number(toggle.checked);
    blend.hazeNear.value = near;
    blend.hazeFar.value = far;
    blend.limit.value = limit;
    const { width, height } = renderer.domElement;
    colour.setSize(width, height);
    shade.setSize(Math.ceil(width / 2), Math.ceil(height / 2));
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
    if (toggle.checked) {
      renderer.setRenderTarget(shade);
      renderer.setClearColor(0xffffff, 1);
      sao.render(renderer);
      renderer.setClearColor(0, 0);
    }
    renderer.setRenderTarget(null);
    combine.render(renderer);

    // Measure the next frame, excluding idle time between on-demand redraws.
    if (automatic && toggle.checked) requestAnimationFrame(next => {
      slow = next - now > 34 ? slow + 1 : 0;
      if (slow >= 8) {
        toggle.checked = false;
        slow = 0;
        redraw();
      }
    });
  };
}
