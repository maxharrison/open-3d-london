import { read } from './read.js';

export const contributionPath = location.protocol === 'file:' ? 'contribute/index.html' :
  document.querySelector('base') ? '/contribute/' : 'contribute/';

let catalog, lastCell, context;

function outlineAt(rows, east, north) {
  context ??= document.createElement('canvas').getContext('2d');
  let match, smallest = Infinity;
  for (const row of rows) {
    const [, , x, y, polygons] = row;
    const distance = (x - east) ** 2 + (y - north) ** 2;
    if (distance >= smallest) continue;
    const path = new Path2D();
    for (const rings of polygons) {
      for (const ring of rings) {
        path.moveTo(ring[0] - east, ring[1] - north);
        for (let i = 2; i < ring.length; i += 2) path.lineTo(ring[i] - east, ring[i + 1] - north);
        path.closePath();
      }
    }
    if (context.isPointInPath(path, 0, 0, 'evenodd')) {
      match = row;
      smallest = distance;
    }
  }
  return match;
}

export async function buildingAt(east, north, model) {
  catalog ??= read('contribute/index.js', 'catalog').then(data => ({ ...data, cells: new Set(data.cells) }))
    .catch(() => { catalog = undefined; return null; });
  const data = await catalog;
  if (!data) return;
  if (model && data.models[model]) {
    const { name, point, credit } = data.models[model];
    return { name, point, status: 'Individually modelled', credit: credit?.[0] };
  }
  const [e, n] = data.origin;
  const key = Math.floor((east - e) / 768) + '_' + Math.floor((n - north) / 768);
  if (!data.cells.has(key)) return;
  if (lastCell?.key !== key) lastCell = { key, rows: read('contribute/' + key + '.js', 'catalog').catch(() => []) };
  const row = outlineAt(await lastCell.rows, east, north);
  if (!row) return;
  const [id, name, x, y, , models] = row;
  const built = data.models[models[0]];
  return { id, name: name || built?.name, point: [x, y], credit: built?.credit?.[0],
    status: built ? 'Individually modelled' : { requested: 'Requested', 'in-progress': 'In progress' }[data.issues[id]?.[0]] || 'Generated footprint' };
}
