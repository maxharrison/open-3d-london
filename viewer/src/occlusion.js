import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { SAOShader } from 'three/addons/shaders/SAOShader.js';

// Reuse the colour pass's depth buffer. The stock SAOPass renders the whole scene again.
export function setupOcclusion(renderer, scene, camera, redraw) {
  const toggle = document.querySelector('#occlusion');
  toggle.checked = true;
  let automatic = true;
  toggle.onchange = () => {
    automatic = false;
    redraw();
  };

  const colour = new THREE.WebGLRenderTarget(1, 1, { depthTexture: new THREE.DepthTexture(1, 1), samples: 4 });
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

  // Three tone maps only what it draws to the screen, so the colour pass is untoned and unfogged.
  // Tone map, then fog, then shade here, in the order the scene shaders use on screen.
  const combine = new FullScreenQuad(new THREE.ShaderMaterial({
    uniforms: {
      colour: { value: colour.texture }, shade: { value: shade.texture }, sceneDepth: { value: colour.depthTexture },
      size: uniforms.size, cameraNear: uniforms.cameraNear, cameraFar: uniforms.cameraFar,
      fogColor: { value: new THREE.Color() }, fogNear: { value: 0 }, fogFar: { value: 1 }
    },
    vertexShader: SAOShader.vertexShader,
    fragmentShader: `
      #include <packing>
      uniform sampler2D colour, shade, sceneDepth;
      uniform vec2 size;
      uniform vec3 fogColor;
      uniform float cameraNear, cameraFar, fogNear, fogFar;
      varying vec2 vUv;
      void main() {
        vec2 d = .75 / size;
        float ao = .25 * (texture2D(shade, vUv + d).r + texture2D(shade, vUv - d).r
                        + texture2D(shade, vUv + vec2(d.x, -d.y)).r + texture2D(shade, vUv + vec2(-d.x, d.y)).r);
        gl_FragColor = texture2D(colour, vUv);
        // Partly covered pixels hold colour scaled by coverage. Undo that before the curves below.
        float cover = gl_FragColor.a;
        gl_FragColor.rgb /= max(cover, .001);
        #include <tonemapping_fragment>
        float depth = texture2D(sceneDepth, vUv).x;
        if (depth == 1.0 && cover > 0.0) {
          // Depth keeps one sample of an edge. Where that is the sky, borrow a neighbour for the fog.
          vec2 e = .5 / size;
          depth = min(min(texture2D(sceneDepth, vUv + vec2(e.x, 0)).x, texture2D(sceneDepth, vUv - vec2(e.x, 0)).x),
                      min(texture2D(sceneDepth, vUv + vec2(0, e.y)).x, texture2D(sceneDepth, vUv - vec2(0, e.y)).x));
        }
        if (depth < 1.0) {
          float distance = -perspectiveDepthToViewZ(depth, cameraNear, cameraFar);
          gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, smoothstep(fogNear, fogFar, distance));
        }
        gl_FragColor.rgb *= ao;
        #include <colorspace_fragment>
        gl_FragColor.rgb *= cover;
      }`
  }));

  let slow = 0;
  return function render(now) {
    if (!toggle.checked) {
      renderer.render(scene, camera);
      return;
    }
    // Scene fog is applied after output colour conversion. Here the output is linear.
    const fog = scene.fog;
    const blend = combine.material.uniforms;
    blend.fogColor.value.copy(fog.color).convertSRGBToLinear();
    blend.fogNear.value = fog.near;
    blend.fogFar.value = fog.far;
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
    scene.fog = null;
    renderer.render(scene, camera);
    scene.fog = fog;
    renderer.setRenderTarget(shade);
    renderer.setClearColor(0xffffff, 1);
    sao.render(renderer);
    renderer.setClearColor(0, 0);
    renderer.setRenderTarget(null);
    combine.render(renderer);

    // Measure the next frame, excluding idle time between on-demand redraws.
    if (automatic) requestAnimationFrame(next => {
      slow = next - now > 34 ? slow + 1 : 0;
      if (slow >= 8) {
        toggle.checked = false;
        slow = 0;
        redraw();
      }
    });
  };
}
