import * as THREE from 'three';
import { detail } from './detail.js';
import { linear, sky, tubes, windows } from './materials.js';

// Each light sets the sun, as a colour, strength, compass bearing and height in degrees, the fill
// from the sky and ground, and the sky itself. lit is the share of windows with a lamp on.
// Sky colours are linear, before tone mapping.
const lights = {
  day: { title: 'Clear day', exposure: .64, sun: [0xfff8ed, 6.4, 153, 36], fill: [0xbcd6ff, 0xb2a99c, 1.75], reflection: .78,
    zenith: [.075, .24, .55], horizon: [.85, 1.07, 1.32], glow: [1.15, 1.04, .88], afterglow: [0, 0, 0], cloud: .68, haze: .34, saturation: 1, contrast: 1.04,
    lit: .012, lamp: 1 },
  golden: { title: 'Golden hour', exposure: .72, sun: [0xff9a48, 9.5, 250, 14], fill: [0xb8b8d0, 0xa08478, 1.6], reflection: .6,
    zenith: [.12, .25, .46], horizon: [1.15, .7, .4], glow: [3.4, 1.5, .45], afterglow: [0, 0, 0], cloud: .9, haze: .42, saturation: 1.1, contrast: 1.05,
    lit: .08, lamp: 1 },
  dusk: { title: 'Dusk', exposure: .95, sun: [0x7f9be0, .18, 60, 38], fill: [0xa0aed8, 0x2a2838, 1], reflection: .12,
    zenith: [.012, .036, .13], horizon: [.06, .105, .2], glow: [.02, .02, .04], afterglow: [.58, .27, .08], cloud: .6, haze: .26, saturation: 1.1, contrast: 1.04,
    lit: .3, lamp: 4 }
};

// Return the sun, the direction towards it and the chosen light.
export function setupLight(renderer, scene, redraw) {
  const sun = new THREE.DirectionalLight(), fill = new THREE.HemisphereLight();
  sun.shadow.bias = -.00008;
  // Shadows always count as on, or all shaders would have to be built again. map.js fades them out from afar.
  sun.castShadow = true;
  scene.add(sun, sun.target, fill);
  const light = { sun, sky, direction: sky.sunward.value };
  const all = Object.values(lights);
  function apply(chosen) {
    light.chosen = chosen;
    const [colour, strength, bearing, height] = chosen.sun, [above, below, share] = chosen.fill;
    sun.color.copy(linear(colour));
    sun.intensity = strength;
    light.direction.setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - height), THREE.MathUtils.degToRad(180 - bearing));
    fill.color.copy(linear(above));
    fill.groundColor.copy(linear(below));
    fill.intensity = share;
    renderer.toneMappingExposure = chosen.exposure;
    scene.environmentIntensity = chosen.reflection;
    for (const key of ['zenith', 'horizon', 'glow', 'afterglow']) sky[key].value.fromArray(chosen[key]);
    sky.cloud.value = chosen.cloud;
    sky.sunshine.value.fromArray(sun.color.toArray()).multiplyScalar(strength / Math.PI);
    windows.lit.value = chosen.lit;
    windows.lamp.value = chosen.lamp;
    tubes.tube.value = .62 / chosen.exposure;
  }
  light.resize = () => {
    sun.shadow.mapSize.setScalar(detail.shadows);
    // Larger pixels need more room, or walls get stripes.
    sun.shadow.normalBias = .2 * 4096 / detail.shadows;
    sun.shadow.map?.dispose();
    sun.shadow.map = null;
  };
  light.resize();
  light.next = by => {
    apply(all[(all.indexOf(light.chosen) + by + all.length) % all.length]);
    redraw();
  };
  light.titles = all.map(({ title }) => title);
  apply(lights.day);
  return light;
}
