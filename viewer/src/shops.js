import * as THREE from 'three';
import { detail } from './detail.js';
import { daylight, linear } from './materials.js';
import { readJson } from './read.js';

// The letters lie in one picture, in squares of CELL pixels. Each pixel says how far the edge of the letter is, up to EDGE
// pixels, so that they stay sharp from close by. EM is the size of the font and CAPITAL the height of a capital in it.
const SIZE = 2048, CELL = 96, EDGE = 10, EM = 64, BASE = 72, CAPITAL = .716;
const FONT = `bold ${EM}px Helvetica, Arial, sans-serif`;
// The signs of a cell lie in squares with sides of BLOCK metres, so that only the near ones are drawn.
const BLOCK = 192;
// How thick a board is and how far the letters stand in front of it, in metres. DROP is how far below a board its shop reaches.
const THICK = .12, FRONT = .01, DROP = 4.5;

function setupLetters() {
  const canvas = document.createElement('canvas'), pen = canvas.getContext('2d', { willReadFrequently: true }), places = new Map();
  canvas.width = canvas.height = CELL;
  pen.font = FONT;
  const data = new Uint8Array(SIZE * SIZE), texture = new THREE.DataTexture(data, SIZE, SIZE, THREE.RedFormat);
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.generateMipmaps = true;
  texture.anisotropy = 4;
  // The squared distance to the nearest pixel with a low value, first along the columns and then along the rows.
  const line = new Float64Array(CELL), from = new Int16Array(CELL), ends = new Float64Array(CELL + 1);
  function spread(grid) {
    for (const [step, next] of [[CELL, 1], [1, CELL]]) for (let k = 0; k < CELL; k++) {
      let n = 0;
      for (let i = 0; i < CELL; i++) line[i] = grid[k * next + i * step];
      from[0] = 0;
      ends[0] = -Infinity;
      ends[1] = Infinity;
      for (let i = 1; i < CELL; i++) {
        let at;
        do at = (line[i] - line[from[n]] + i * i - from[n] ** 2) / (i - from[n]) / 2; while (at <= ends[n] && --n > -1);
        from[++n] = i;
        ends[n] = at;
        ends[n + 1] = Infinity;
      }
      n = 0;
      for (let i = 0; i < CELL; i++) {
        while (ends[n + 1] < i) n++;
        grid[k * next + i * step] = line[from[n]] + (i - from[n]) ** 2;
      }
    }
    return grid;
  }
  function add(letter) {
    const n = places.size, column = n % Math.floor(SIZE / CELL), row = Math.floor(n / Math.floor(SIZE / CELL));
    if ((row + 1) * CELL > SIZE) return;
    pen.clearRect(0, 0, CELL, CELL);
    pen.fillText(letter, EDGE, BASE);
    const ink = new Float64Array(CELL * CELL), { data: pixels } = pen.getImageData(0, 0, CELL, CELL);
    for (let i = 0; i < ink.length; i++) ink[i] = pixels[4 * i + 3] / 255;
    const outside = spread(ink.map(a => a === 1 ? 0 : a === 0 ? 1e9 : Math.max(0, .5 - a) ** 2)), inside = spread(ink.map(a => a === 1 ? 1e9 : a === 0 ? 0 : Math.max(0, a - .5) ** 2));
    for (let y = 0; y < CELL; y++) for (let x = 0; x < CELL; x++) {
      const i = y * CELL + x, far = Math.sqrt(outside[i]) - Math.sqrt(inside[i]);
      data[(row * CELL + y) * SIZE + column * CELL + x] = Math.round(255 * Math.min(1, Math.max(0, .5 - far / EDGE / 2)));
    }
    texture.needsUpdate = true;
    places.set(letter, [column * CELL + 3, row * CELL + 3, Math.min(CELL - 6, pen.measureText(letter).width + 2 * EDGE - 6)]);
  }
  return {
    texture,
    // Where each letter of a text starts, in pixels of the font, and its place and width in the picture, without the outer pixels,
    // where the next letter shines in.
    write(text) {
      const letters = [...text];
      const found = letters.map((letter, i) => {
        if (letter.trim() && !places.has(letter)) add(letter);
        return [pen.measureText(letters.slice(0, i).join('')).width, places.get(letter)];
      });
      return { width: pen.measureText(text).width, letters: found.filter(([, place]) => place) };
    }
  };
}

// Draw the names of the shops on their boards, near the camera. Each square is one shape: boxes for the boards that the building
// does not have, and two triangles for each letter. generator/PIECES.md describes the files.
export function setupShops({ scene, prepare, nearby, redraw }) {
  const files = new Map(), { texture, write } = setupLetters(), reach = { value: 1 };
  const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .6, flatShading: true, transparent: true,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4,
    // Keep the larger alpha, like the glass of models.
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendEquationAlpha: THREE.MaxEquation });
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, { letters: { value: texture }, reach });
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 spot;\nvarying vec2 ink;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nink = spot;');
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 ink;\nuniform sampler2D letters;\nuniform float reach;')
      .replace('#include <color_fragment>', `
        #include <color_fragment>
        float away = length(vViewPosition) / reach, texels = max(length(dFdx(ink)), length(dFdy(ink)));
        // Boards have no place in the picture. They show a little farther than the letters.
        float edge = (.5 - texture2D(letters, ink / ${SIZE}.0).r) * ${2 * EDGE}.0;
        diffuseColor.a = ink.x < 0.0 ? 1.0 - smoothstep(1.3, 1.6, away) :
          clamp(.5 - edge / clamp(texels, .02, ${EDGE}.0), 0.0, 1.0) * (1.0 - smoothstep(.7, 1.0, away));
        if (diffuseColor.a < .01) discard;
      `).replace('#include <lights_fragment_maps>', daylight);
  };
  // A full cell takes longer than a frame, so let the page go on now and then.
  const rest = () => new Promise(resolve => setTimeout(resolve));
  async function shape(signs) {
    let began = performance.now();
    const points = [], colours = [], spots = [], index = [];
    function face(corners, colour, places) {
      const n = points.length / 3;
      points.push(...corners.flat());
      for (let i = 0; i < 4; i++) colours.push(...colour);
      spots.push(...(places ?? [-1, -1, -1, -1, -1, -1, -1, -1]));
      index.push(n, n + 1, n + 2, n, n + 2, n + 3);
    }
    // Boards first, so that the letters blend with them.
    for (const { at, length, low, high, board } of signs) if (board) {
      const [a, b, c, d] = [[0, low], [length, low], [length, high], [0, high]], front = [a, b, c, d].map(([x, y]) => at(x, y, 0)), back = [a, b, c, d].map(([x, y]) => at(x, y, -THICK));
      face(front, board);
      for (let i = 0; i < 4; i++) face([front[(i + 1) % 4], front[i], back[i], back[(i + 1) % 4]], board);
    }
    for (const { at, length, low, high, ink, name } of signs) {
      if (performance.now() - began > 4) {
        await rest();
        began = performance.now();
      }
      const { width, letters } = write(name), scale = Math.min(.53 * (high - low) / CAPITAL / EM, Math.max(length - .4, .8 * length) / width);
      const left = (length - width * scale) / 2 + (3 - EDGE) * scale, top = (low + high + CAPITAL * EM * scale) / 2 + (BASE - CAPITAL * EM - 3) * scale;
      for (const [start, [u, v, wide]] of letters) {
        const x = left + start * scale, end = x + wide * scale, tall = CELL - 6, y = top - tall * scale;
        face([at(x, y, FRONT), at(end, y, FRONT), at(end, top, FRONT), at(x, top, FRONT)], ink, [u, v + tall, u + wide, v + tall, u + wide, v, u, v]);
      }
    }
    const geometry = new THREE.BufferGeometry();
    for (const [name, values, size] of [['position', points, 3], ['color', colours, 3], ['spot', spots, 2]]) geometry.setAttribute(name, new THREE.Float32BufferAttribute(values, size));
    return geometry.setIndex(index);
  }
  async function load(cell) {
    const file = { signs: [], blocks: [] };
    files.set(cell, file);
    try {
      file.signs = (await readJson(`tiles/${cell.piece}/shops_${cell.name}.js`, 'shops')).map(([x0, y0, x1, y1, low, height, board, letters, name, id]) => {
        const [x, z, length] = [x0 / 100, y0 / 100, Math.hypot(x1 - x0, y1 - y0) / 100], [dx, dz] = [(x1 - x0) / 100 / length, (y1 - y0) / 100 / length];
        return { name, id, length, low: low / 100, high: (low + height) / 100, board: board >= 0 && linear(board).toArray(), ink: linear(letters).toArray(),
          // A point so far along the board, at a height, and so far in front of it.
          at: (along, y, out) => [x + along * dx - out * dz, y, z + along * dz + out * dx], x, z, dx, dz };
      });
      for (const sign of file.signs) {
        const [x, z] = [sign.x, sign.z].map(v => (Math.floor(v / BLOCK) + .5) * BLOCK);
        let block = file.blocks.find(block => block.x === cell.x + x && block.z === cell.z + z);
        if (!block) file.blocks.push(block = { signs: [], x: cell.x + x, z: cell.z + z });
        block.signs.push(sign);
      }
    } catch (error) {
      console.error(error);
      setTimeout(() => files.delete(cell), 20000);
    }
    redraw();
  }
  async function draw(cell, block) {
    block.wanted = true;
    const geometry = await shape(block.signs), mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(cell.x, 0, cell.z);
    mesh.receiveShadow = true;
    mesh.raycast = () => {};
    await prepare(mesh);
    if (!block.wanted || block.mesh) return geometry.dispose();
    block.mesh = mesh;
    scene.add(mesh);
    redraw();
  }
  return {
    update({ x, y, z }) {
      reach.value = detail.simple ? 60 : 150;
      const far = y < 400 ? 1.6 * reach.value : 0;
      for (const cell of nearby({ x, z }, far)) if (!files.has(cell)) load(cell);
      for (const [cell, { blocks }] of files) for (const block of blocks) {
        const away = Math.hypot(Math.max(0, Math.abs(x - block.x) - BLOCK / 2), Math.max(0, Math.abs(z - block.z) - BLOCK / 2));
        if (away < far && !block.wanted) draw(cell, block);
        else if (away > far + 20 && block.wanted) {
          block.mesh?.removeFromParent();
          block.mesh?.geometry.dispose();
          block.mesh = block.wanted = undefined;
        }
      }
    },
    // The name of the shop whose front has this point, and its OSM element, such as n123 or w456.
    at({ x, y, z }) {
      for (const [cell, { signs }] of files) for (const { name, id, length, low, high, x: left, z: back, dx, dz } of signs) {
        const u = x - cell.x - left, v = z - cell.z - back, along = u * dx + v * dz, out = v * dx - u * dz;
        if (along > 0 && along < length && out > -1 && out < .5 && y > low - DROP && y < high + .1) return { name, id };
      }
    }
  };
}
