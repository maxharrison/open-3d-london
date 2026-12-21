// Reuse the colour pass's depth buffer. The stock SAOPass renders the whole scene again.
function setupOcclusion(renderer, scene, camera, redraw) {
  const toggle = document.querySelector('#occlusion');
  toggle.checked = renderer.capabilities.isWebGL2;
  toggle.disabled = !toggle.checked;
  let automatic = true;
  toggle.onchange = () => {
    automatic = false;
    redraw();
  };

  const colour = new THREE.WebGLRenderTarget(1, 1, { depthTexture: new THREE.DepthTexture(1, 1), samples: 4 });
  const shade = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false });
  const sao = new THREE.FullScreenQuad(new THREE.ShaderMaterial({
    uniforms: THREE.UniformsUtils.clone(THREE.SAOShader.uniforms),
    defines: { ...THREE.SAOShader.defines, DEPTH_PACKING: 0, NUM_SAMPLES: 11 },
    // Align half-resolution samples with the centres of full-resolution depth texels.
    vertexShader: 'uniform vec2 size;\n' + THREE.SAOShader.vertexShader.replace('vUv = uv;', 'vUv = uv + .25 / size;'),
    fragmentShader: THREE.SAOShader.fragmentShader
  }));
  const uniforms = sao.material.uniforms;
  uniforms.tDepth.value = colour.depthTexture;
  uniforms.cameraProjectionMatrix.value = camera.projectionMatrix;
  uniforms.cameraInverseProjectionMatrix.value = camera.projectionMatrixInverse;
  uniforms.bias.value = .35;
  uniforms.intensity.value = .23;

  const combine = new THREE.FullScreenQuad(new THREE.ShaderMaterial({
    uniforms: { colour: { value: colour.texture }, shade: { value: shade.texture }, size: uniforms.size },
    vertexShader: THREE.SAOShader.vertexShader,
    fragmentShader: `
      uniform sampler2D colour, shade;
      uniform vec2 size;
      varying vec2 vUv;
      void main() {
        vec2 d = .75 / size;
        float ao = .25 * (texture2D(shade, vUv + d).r + texture2D(shade, vUv - d).r
                        + texture2D(shade, vUv + vec2(d.x, -d.y)).r + texture2D(shade, vUv + vec2(-d.x, d.y)).r);
        gl_FragColor = texture2D(colour, vUv);
        gl_FragColor.rgb *= ao;
        #include <encodings_fragment>
      }`
  }));

  const horizon = scene.fog.color.clone();
  let slow = 0;
  return function render(now) {
    // In r146 fog is applied after output encoding, which is linear for render targets.
    scene.fog.color.copy(horizon);
    if (!toggle.checked) {
      renderer.render(scene, camera);
      return;
    }
    scene.fog.color.convertSRGBToLinear();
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
