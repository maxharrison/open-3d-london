// The shapes of one square of the horizon, for the graphics card. worker.js runs this.

const CELL = 768, SIDE = 8, STEPS = 12, SIZE = SIDE * STEPS + 1, STEP = .2, SPACING = CELL / STEPS / STEP, HALF = SIDE * CELL / 2 / STEP;

// cells are the columns and rows of the cells in the square. starts has the place in the index where each cell begins.
export function shapeHorizon({ shown, water, heights, cells: found }, cells) {
  const positions = new Int16Array(4 * SIZE * SIZE), normals = new Int8Array(4 * SIZE * SIZE), uv = new Uint16Array(2 * SIZE * SIZE);
  const height = (u, v) => heights[Math.min(SIZE - 1, Math.max(0, v)) * SIZE + Math.min(SIZE - 1, Math.max(0, u))] / 10;
  for (let v = 0, i = 0; v < SIZE; v++) for (let u = 0; u < SIZE; u++, i++) {
    positions.set([u * SPACING - HALF, height(u, v) / STEP, v * SPACING - HALF], 4 * i);
    const x = height(u - 1, v) - height(u + 1, v), z = height(u, v - 1) - height(u, v + 1), y = 2 * CELL / STEPS, l = Math.hypot(x, y, z);
    normals.set([x, y, z].map(n => Math.round(n / l * 127)), 4 * i);
    uv.set([u, v].map(n => n / (SIZE - 1) * 65535), 2 * i);
  }
  const index = new Uint16Array(6 * STEPS * STEPS * cells.length), starts = [0];
  let at = 0;
  for (const [column, row] of cells) {
    for (let v = row * STEPS; v < (row + 1) * STEPS; v++) for (let u = column * STEPS; u < (column + 1) * STEPS; u++) {
      const a = v * SIZE + u;
      index.set([a, a + SIZE, a + 1, a + 1, a + SIZE, a + SIZE + 1], at);
      at += 6;
    }
    starts.push(at);
  }
  return { shown, ground: { positions, normals, uv, index, starts, water, step: STEP, bounds: bounds(positions) }, blocks: shapeBlocks(found, cells) };
}

function bounds(positions) {
  const box = [1, 1, 1, -1, -1, -1];
  for (let i = 0; i < positions.length; i++) if (i % 4 < 3) {
    box[i%4] = Math.min(box[i%4], positions[i] / 32767);
    box[i%4+3] = Math.max(box[i%4+3], positions[i] / 32767);
  }
  return box;
}

const CORNERS = [[1, 1], [-1, 1], [-1, -1], [1, -1]];
// The tall blocks and the boxes in one mesh.
function shapeBlocks(found, cells) {
  const count = found.reduce((sum, { blocks, boxes }) => sum + blocks.positions.length / 4 + 12 * boxes.length / 14, 0);
  const positions = new Int16Array(4 * count), colour = new Uint8Array(4 * count), starts = [0];
  const index = new Uint32Array(found.reduce((sum, { blocks, boxes }) => sum + blocks.index.length + 30 * boxes.length / 14, 0));
  let v = 0, at = 0;
  found.forEach(({ blocks, boxes }, i) => {
    positions.set(blocks.positions, 4 * v);
    colour.set(blocks.colour, 4 * v);
    for (const corner of blocks.index) index[at++] = v + corner;
    v += blocks.positions.length / 4;
    const [left, top] = cells[i].map(n => n * CELL / STEP - HALF);
    for (let k = 0; k < boxes.length; k += 14) {
      const [x, z, low, high, long, wide, turn, ...paint] = boxes.subarray(k, k + 14), angle = turn / 256 * Math.PI / 2;
      const c = Math.cos(angle) * 2.5, s = Math.sin(angle) * 2.5;
      // The foot of the walls, their top and then the roof. The foot reaches into the ground.
      for (let ring = 0; ring < 3; ring++) CORNERS.forEach(([a, b], j) => {
        const p = v + 4 * ring + j;
        positions.set([left + x + a * long * c - b * wide * s, ring ? low + high : low - 15, top + z + a * long * s + b * wide * c], 4 * p);
        colour.set(ring < 2 ? paint.slice(0, 4) : paint.slice(4), 4 * p);
      });
      for (let j = 0; j < 4; j++) {
        const a = v + j, b = v + (j + 1) % 4;
        index.set([a, a + 4, b + 4, a, b + 4, b], at);
        at += 6;
      }
      index.set([v + 8, v + 11, v + 10, v + 8, v + 10, v + 9], at);
      at += 6;
      v += 12;
    }
    starts.push(at);
  });
  return { positions, colour, index, starts, step: STEP, bounds: bounds(positions) };
}
