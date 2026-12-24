import * as THREE from 'three';
import { release } from './materials.js';

// A second batch keeps all rooftop faces out of the driving wall index.
export function roofDetails() {
  const positions = [], colours = [], indices = [], uv = [], stacks = [];
  function quad(a, b, c, d, tint, face = 0) {
    const i = positions.length / 3;
    for (const p of [a, b, c, d]) {
      positions.push(p.x, p.y, p.z);
      colours.push(tint.r, tint.g, tint.b);
    }
    uv.push(face, 0, face, 1, face + 1, 1, face + 1, 0);
    indices.push(i, i+1, i+2, i, i+2, i+3);
  }
  const point = (p, y) => new THREE.Vector3(p.x, y, p.y);
  // tint gives the colour of the wall that starts at a point.
  function parapet(path, top, tint) {
    // Mitre a 20 cm coping. Limit the inset at sharp corners.
    const normals = path.map((p, i) => {
      const d = path[(i + 1) % path.length].clone().sub(p);
      return new THREE.Vector2(-d.y, d.x).normalize();
    });
    const inside = path.map((p, i) => {
      const n = normals[i], prev = normals[(i + path.length - 1) % path.length];
      return p.clone().addScaledVector(n.clone().add(prev), .2 / Math.max(.35, 1 + n.dot(prev)));
    });
    const high = top + .38;
    path.forEach((a, i) => {
      const outer = tint(a), inner = outer.clone().multiplyScalar(.54);
      const j = (i + 1) % path.length, b = path[j], c = inside[j], d = inside[i];
      quad(point(a, top), point(a, high), point(b, high), point(b, top), outer);
      quad(point(a, high), point(d, high), point(c, high), point(b, high), outer);
      quad(point(c, top), point(c, high), point(d, high), point(d, top), inner);
    });
  }
  function units(centres, along, across, top, seed) {
    for (let i = 0; i < centres.length; i += 2) {
      const centre = new THREE.Vector2(centres[i], centres[i+1]);
      const kind = i ? 0 : seed % 3;
      const [w, d, h] = [[2.4, 1.6, 1.2], [4, 3.2, 2.8], [6.8, 4, 2.3]][kind];
      const corners = [[-1,-1], [1,-1], [1,1], [-1,1]].map(([x, z]) =>
        centre.clone().addScaledVector(along, x * w / 2).addScaledVector(across, z * d / 2));
      const tint = new THREE.Color([0xb6b6ab, 0x858580, 0x919797][kind]);
      const cap = corners.map(p => point(p, top + h));
      corners.forEach((a, j) => {
        const k = (j + 1) % 4;
        quad(point(a, top), cap[j], cap[k], point(corners[k], top), tint, kind === 1 ? 0 : 2);
      });
      quad(cap[0], cap[3], cap[2], cap[1], tint, kind ? 0 : 4);
    }
  }
  // A chimney stack from below the eaves to 1.2 m above the roof.
  function stack([x, z, angle, length], low, high, tint) {
    const along = new THREE.Vector2(Math.cos(angle), Math.sin(angle)), across = new THREE.Vector2(-along.y, along.x);
    const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) =>
      new THREE.Vector2(x, z).addScaledVector(along, a * length / 2).addScaledVector(across, b * .3));
    corners.forEach((a, i) => {
      const b = corners[(i + 1) % 4];
      quad(point(a, low), point(a, high), point(b, high), point(b, low), tint);
      stacks.push([a.x, a.y, b.x, b.y, low, high]);
    });
    quad(...[0, 3, 2, 1].map(i => point(corners[i], high)), tint.clone().multiplyScalar(.7));
  }
  function mesh(material) {
    const geometry = new THREE.BufferGeometry();
    geometry.setIndex(indices);
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geometry.setAttribute('color', new THREE.Float32BufferAttribute(colours, 3));
    geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    geometry.computeVertexNormals();
    for (const name of ['color', 'uv', 'normal']) geometry.attributes[name].onUpload(release);
    return new THREE.Mesh(geometry, material);
  }
  return { parapet, stack, stacks, units, mesh, count: () => indices.length };
}

export function roofMaterial() {
  const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .78,
    envMapIntensity: .36, shadowSide: THREE.BackSide });
  material.onBeforeCompile = shader => {
    shader.defines.USE_UV = 1;
    shader.fragmentShader = shader.fragmentShader.replace('#include <color_fragment>', `
      #include <color_fragment>
      vec2 fw = fwidth(vUv);
      float close = 1.0 - smoothstep(.04, .22, max(fw.x, fw.y));
      if (vUv.x > 3.5) {
        vec2 p = (vUv - vec2(4.5, .5)) * vec2(1.5, 1.0);
        float r = length(p);
        diffuseColor.rgb *= 1.0 - close * .8 * (1.0 - smoothstep(.31, .36, r)) * smoothstep(.05, .09, r);
      } else if (vUv.x > 1.5) {
        vec2 edge = abs(vUv - vec2(2.5, .5));
        float grille = 1.0 - smoothstep(.38, .43, max(edge.x, edge.y));
        diffuseColor.rgb *= 1.0 - close * grille * (.5 + .2 * sin(vUv.y * 80.0));
      }
    `);
  };
  return material;
}

// ROOF_FINISHES order. Modulate mapped colour around each scan's mean brightness.
export const roofShader = `
  float kind = floor(surface.x + .5);
  vec2 p = eye.xy + surface.y * .17;
  float footprint = max(fwidth(p.x), fwidth(p.y));
  float fade = 1.0 - smoothstep(.14, 1.15, footprint);
  float edge = min(bands.x, min(bands.y, bands.z));
  float shade = 1.0 - .36 * (1.0 - smoothstep(.04, .48, edge));
  if (kind > 7.5) {
    roughnessFactor = .18;
    metalnessFactor = .32;
  } else if (kind > 6.5) {
    roughnessFactor = .54;
    metalnessFactor = .23;
  }
  if (kind > .5 && kind < 7.5 && fade > 0.0) {
    float grain;
    if (kind < 1.5) grain = (texture2D(ballast, p / 2.0).g - .305) * 4.5;
    else if (kind < 2.5) grain = (texture2D(felt, p / 20.0).g - .215) * 5.0;
    else if (kind < 3.5) grain = (texture2D(terrace, p / 3.6).g - .204) * 3.0;
    else if (kind < 4.5) grain = (texture2D(sedum, p / 2.5).g - .10) * 4.0;
    else if (kind < 5.5) grain = (texture2D(slate, p / 3.0).g - .517) * 2.7;
    else if (kind < 6.5) grain = (texture2D(clay, p / 2.5).g - .35) * 3.0;
    else grain = (texture2D(concrete, p / 4.0).g - .434) * 1.6;
    // Standing seams on metal sheets, wider laps on rolls of bitumen.
    if (kind == 2.0 || kind == 7.0) {
      float sheet = p.x / (kind == 2.0 ? 1.1 : .56);
      float seam = abs(fract(sheet + .5) - .5);
      float strip = paneHash(vec2(floor(sheet), surface.y)) - .5;
      grain += (.14 * strip - .33 * (1.0 - smoothstep(.01, .045 + footprint, seam)))
               * (1.0 - smoothstep(.03, .32, footprint));
    }
    float wear = texture2D(render, p / 27.0).g - .494;
    shade *= clamp(1.0 + grain + 1.7 * wear, .42, 1.55);
  }
  // Exposed aggregate and felt collect grime even where the scan has faded.
  if (kind == 1.0 || kind == 2.0) diffuseColor.rgb *= kind == 1.0 ? .79 : .66;
  diffuseColor.rgb *= mix(1.0, shade, fade);
`;
