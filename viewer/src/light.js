import * as THREE from 'three';
import { linear, sky, windows } from './materials.js';

// Each light sets the sun, as a colour, strength, compass bearing and height in degrees, the fill
// from the sky and ground, and the sky itself. lit is the share of windows with a lamp on.
// Sky colours are linear, before tone mapping.
const lights = {
  day: { exposure: .62, sun: [0xfff0d8, 7.2, 215, 40], fill: [0xa8c4f0, 0xa89a88, .8], reflection: .7,
    zenith: [.09, .24, .66], horizon: [.62, .82, 1.05], glow: [1, .8, .5], cloud: .85, haze: .3, saturation: 1.12, contrast: 1.04,
    lit: .012, lamp: 1 },
  golden: { exposure: .72, sun: [0xff9a48, 9.5, 250, 14], fill: [0x9db0e4, 0xa08478, 1.5], reflection: .6,
    zenith: [.12, .25, .46], horizon: [1.15, .7, .4], glow: [3.4, 1.5, .45], cloud: .9, haze: .42, saturation: 1.1, contrast: 1.05,
    lit: .08, lamp: 1 },
  dusk: { exposure: .95, sun: [0x7f9be0, .5, 60, 38], fill: [0x7a94d8, 0x6a6480, 1.5], reflection: .3,
    zenith: [.02, .055, .13], horizon: [.36, .25, .22], glow: [.02, .02, .04], cloud: .5, haze: .4, saturation: 1.1, contrast: 1.04,
    lit: .3, lamp: 4 }
};

// Return the sun, the direction towards it and the chosen light.
export function setupLight(renderer, scene, redraw) {
  const sun = new THREE.DirectionalLight(), fill = new THREE.HemisphereLight();
  sun.shadow.mapSize.set(4096, 4096);
  sun.shadow.normalBias = .1;
  sun.shadow.bias = -.00008;
  scene.add(sun, sun.target, fill);
  const light = { sun, sky, direction: sky.sunward.value };
  const menu = document.querySelector('#light');
  function apply() {
    const chosen = light.chosen = lights[menu.value];
    const [colour, strength, bearing, height] = chosen.sun, [above, below, share] = chosen.fill;
    sun.color.copy(linear(colour));
    sun.intensity = strength;
    light.direction.setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - height), THREE.MathUtils.degToRad(180 - bearing));
    fill.color.copy(linear(above));
    fill.groundColor.copy(linear(below));
    fill.intensity = share;
    renderer.toneMappingExposure = chosen.exposure;
    scene.environmentIntensity = chosen.reflection;
    for (const key of ['zenith', 'horizon', 'glow']) sky[key].value.fromArray(chosen[key]);
    sky.cloud.value = chosen.cloud;
    sky.sunshine.value.fromArray(sun.color.toArray()).multiplyScalar(strength / Math.PI);
    windows.lit.value = chosen.lit;
    windows.lamp.value = chosen.lamp;
  }
  menu.onchange = () => {
    apply();
    redraw();
  };
  apply();
  return light;
}
