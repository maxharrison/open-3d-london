import { searcher } from '../src/search.js';
import { read, readJson } from '../src/read.js';

const SOURCE = 'https://github.com/maxharrison/open-3d-london';
const CELL = 768;
const colours = { modelled: '#67dab0', generated: '#d8dcda', requested: '#8fbeff', 'in-progress': '#ffbe76' };
const labels = { modelled: 'Individually modelled', generated: 'Generated footprint', requested: 'Requested', 'in-progress': 'In progress' };
const $ = id => document.getElementById(id);
const canvas = $('map'), ctx = canvas.getContext('2d');
const selected = new Map(), tiles = new Map(), pictures = new Map();
const picker = $('selection'), prompt = $('prompt'), message = $('message');
const params = new URLSearchParams(location.search);
let catalog, markers, cells, scale, minimum, x, y, width, height, pixelRatio, frame, pointer, box, focus;
let visible = new Map();

const mapPoint = (east, north) => [east - catalog.origin[0], catalog.origin[1] - north];
const localPoint = ([east, north]) => ({ x: east / scale + x, y: north / scale + y });
const bounds = (a, b) => [Math.min(a.x, b.x), Math.min(a.y, b.y), Math.max(a.x, b.x), Math.max(a.y, b.y)];
const contains = ([left, top, right, bottom], point) =>
  point.x >= left && point.x <= right && point.y >= top && point.y <= bottom;

function redraw() {
  if (!frame) frame = requestAnimationFrame(draw);
}

function picture(file, x, y, width, height) {
  if (!pictures.has(file)) {
    const image = new Image();
    image.onload = redraw;
    image.src = '../minimap/' + file + '.webp';
    pictures.set(file, image);
  }
  const image = pictures.get(file);
  if (image.complete && image.naturalWidth) ctx.drawImage(image, x, y, width, height);
}

function footprint([id, label, east, north, polygons, models]) {
  const path = new Path2D();
  let left = Infinity, top = Infinity, right = -Infinity, bottom = -Infinity;
  for (const rings of polygons) {
    for (const ring of rings) {
      for (let i = 0; i < ring.length; i += 2) {
        const [x, y] = mapPoint(ring[i], ring[i + 1]);
        if (i) path.lineTo(x, y);
        else path.moveTo(x, y);
        left = Math.min(x, left);
        top = Math.min(y, top);
        right = Math.max(x, right);
        bottom = Math.max(y, bottom);
      }
      path.closePath();
    }
  }
  const [px, py] = mapPoint(east, north);
  const issue = catalog.issues[id];
  return { id, name: label || (models.length && catalog.models[models[0]].name) || 'Unnamed building', east, north,
    x: px, y: py, ids: [id], path, models, issue, status: models.length ? 'modelled' : issue?.[0] ?? 'generated',
    bounds: [left, top, right, bottom], size: (right - left) * (bottom - top) };
}

function tile(key) {
  if (!tiles.has(key)) tiles.set(key, read(key + '.js', 'catalog').then(rows => rows.map(footprint)).catch(() => {
    $('coverage').textContent = 'Some building outlines could not load. Rebuild the local contribution map.';
    return [];
  }));
  return tiles.get(key);
}

function cellKeys([left, top, right, bottom]) {
  const found = [];
  for (let row = Math.max(0, Math.floor(top / CELL)); row <= Math.min(catalog.size[1] - 1, Math.floor(bottom / CELL)); row++) {
    for (let col = Math.max(0, Math.floor(left / CELL)); col <= Math.min(catalog.size[0] - 1, Math.floor(right / CELL)); col++) {
      const key = col + '_' + row;
      if (cells.has(key)) found.push([key, col, row]);
    }
  }
  return found;
}

function draw() {
  frame = 0;
  const bounds = [x, y, x + width / scale, y + height / scale];
  ctx.resetTransform();
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.setTransform(pixelRatio * scale, 0, 0, pixelRatio * scale, -x * pixelRatio * scale, -y * pixelRatio * scale);
  const [cols, rows] = catalog.size;
  picture('overview', 0, 0, cols * CELL, rows * CELL);
  const keys = cellKeys(bounds);
  if (scale >= .28) {
    for (const [key, col, row] of keys) picture(key + (scale < 1.25 ? '_far' : ''), col * CELL, row * CELL, CELL, CELL);
  }
  ctx.fillStyle = '#09172266';
  ctx.fillRect(x, y, width / scale, height / scale);
  for (const place of visible.values()) {
    const [left, top, right, bottom] = place.bounds;
    if (right < bounds[0] || bottom < bounds[1] || left > bounds[2] || top > bounds[3]) continue;
    ctx.fillStyle = colours[place.status] + (place.status === 'generated' ? '54' : 'd0');
    ctx.fill(place.path, 'evenodd');
  }
  for (const place of selected.values()) {
    if (!place.path) continue;
    ctx.strokeStyle = place.id === focus ? '#fff1b9' : '#ffe1a7';
    ctx.fillStyle = '#ffcf7770';
    ctx.lineWidth = (place.id === focus ? 3 : 1.5) / scale;
    ctx.fill(place.path, 'evenodd');
    ctx.stroke(place.path);
  }
  for (const marker of markers) {
    if (!contains(bounds, marker)) continue;
    ctx.beginPath();
    ctx.arc(marker.x, marker.y, (focus === marker.id ? 7 : scale >= .55 ? 4 : 3) / scale, 0, 2 * Math.PI);
    ctx.fillStyle = selected.has(marker.id) ? '#fff1b9' : colours.modelled;
    ctx.fill();
    ctx.strokeStyle = '#12212b';
    ctx.lineWidth = 1.2 / scale;
    ctx.stroke();
  }
  if (box) {
    const [left, top, right, bottom] = box;
    ctx.fillStyle = '#ffb04a38';
    ctx.fillRect(left, top, right - left, bottom - top);
    ctx.strokeStyle = '#ffca83';
    ctx.lineWidth = 1.5 / scale;
    ctx.strokeRect(left, top, right - left, bottom - top);
  }
  const metres = [10000, 5000, 2000, 1000, 500, 200, 100, 50, 20, 10].find(n => n * scale <= 105) || 10;
  $('scale').textContent = metres >= 1000 ? metres / 1000 + ' km' : metres + ' m';
  $('scale').style.width = metres * scale + 'px';
}

let loading = 0;
function changedView() {
  x = Math.min(catalog.size[0] * CELL - width / scale * .2, Math.max(-width / scale * .8, x));
  y = Math.min(catalog.size[1] * CELL - height / scale * .2, Math.max(-height / scale * .8, y));
  const view = ++loading;
  if (scale >= .55) {
    Promise.all(cellKeys([x, y, x + width / scale, y + height / scale]).map(([key]) => tile(key))).then(rows => {
      if (loading !== view) return;
      visible = new Map(rows.flat().map(place => [place.id, place]));
      redraw();
    });
  } else visible.clear();
  redraw();
}

function zoom(factor, at = [width / 2, height / 2]) {
  const point = localPoint(at);
  scale = Math.max(minimum, Math.min(8, scale * factor));
  x = point.x - at[0] / scale;
  y = point.y - at[1] / scale;
  changedView();
}

function centre(px, py, level) {
  scale = Math.max(minimum, level);
  x = px - width / scale / 2;
  y = py - height / scale / 2;
  changedView();
}

function resize() {
  const middle = scale ? localPoint([width / 2, height / 2]) : null;
  width = canvas.clientWidth;
  height = canvas.clientHeight;
  pixelRatio = Math.min(devicePixelRatio, 2);
  canvas.width = Math.round(width * pixelRatio);
  canvas.height = Math.round(height * pixelRatio);
  minimum = Math.min(width / (catalog.size[0] * CELL), height / (catalog.size[1] * CELL)) * .94;
  if (middle) centre(middle.x, middle.y, scale);
}

function element(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}

function link(href, text) {
  const node = element('a', text);
  node.href = href;
  return node;
}

function modelDetails(name) {
  const model = catalog.models[name];
  const credit = element('p', 'Model source added by ');
  if (model.credit?.[1]) credit.append(link('https://github.com/' + model.credit[1], model.credit[0]));
  else credit.append(model.credit?.[0] || 'an unverified contributor');
  if (model.source) credit.append(' · ', link(SOURCE + '/blob/main/' + model.source, 'Model entry'));
  const nodes = [credit];
  if (model.reference) nodes.push(element('p', model.reference));
  if (model.photos?.length) {
    const details = element('details', '');
    details.append(element('summary', 'Photo references'));
    const list = element('ul', '');
    for (const { page, author, licence } of model.photos) {
      if (!/^https:\/\//.test(page)) continue;
      const row = element('li', '');
      row.append(link(page, [author, licence].filter(Boolean).join(' · ') || 'Photo'));
      list.append(row);
    }
    details.append(list);
    nodes.push(details);
  }
  return nodes;
}

function review() {
  const count = selected.size;
  const place = selected.get(focus);
  document.querySelector('aside').hidden = !count;
  $('selection-title').textContent = count > 1 ? count + ' places · choose one' : 'Selected building';
  $('preview').open = false;
  $('copy').disabled = !place;
  document.querySelector('aside').scrollTop = 0;
  $('clear').disabled = !count && !box;
  picker.hidden = count < 2;
  picker.replaceChildren(...Array.from(selected.values(), place => {
    const option = element('option', place.name + (place.path ? ' · ' + place.id : ' · model'));
    option.value = place.id;
    return option;
  }));
  if (place) picker.value = place.id;
  $('remove').hidden = count < 2;
  message.textContent = '';
  if (!place) {
    $('details').replaceChildren();
    prompt.value = '';
    redraw();
    return;
  }
  const details = $('details');
  const status = element('p', labels[place.status]);
  status.style.color = colours[place.status];
  const coordinates = `BNG E${place.east.toFixed(1)} N${place.north.toFixed(1)}`;
  details.replaceChildren(status, element('h3', place.name));
  const sources = element('details', '');
  sources.append(element('summary', 'Location and sources'), element('p', coordinates));
  if (place.ids.length) {
    const list = element('details', '');
    list.append(element('summary', place.ids.length === 1 ? place.ids[0] : place.ids.length + ' OpenStreetMap IDs'));
    const ids = element('p', '');
    for (const id of place.ids) ids.append(link('https://www.openstreetmap.org/' + id, id), ' ');
    list.append(ids);
    sources.append(list);
  }
  if (place.issue) {
    const issue = element('p', '');
    issue.append(link(place.issue[1], 'Modelling issue'));
    details.append(issue);
  }
  for (const model of place.models) {
    const [credit, ...references] = modelDetails(model);
    details.append(credit);
    sources.append(...references);
  }
  details.append(sources);
  const view = link(`${$('viewer-link').getAttribute('href').split('#')[0]}#${place.east},${place.north},${place.height ?? 20},55,110,90`, 'See in 3D ↗');
  const url = new URL(location.pathname, location.href);
  url.searchParams.set('e', place.east);
  url.searchParams.set('n', place.north);
  url.searchParams.set(place.path ? 'id' : 'model', place.path ? place.id : place.models[0]);
  const links = element('div', '');
  links.className = 'row';
  links.append(view, link(url.href, 'Building link'));
  details.append(links);

  const task = place.status === 'modelled' ? 'Review and improve the existing model of' : 'Help me model';
  const area = box ? `\nSelection bounds (EPSG:27700, west/south/east/north): ${[
    catalog.origin[0] + box[0], catalog.origin[1] - box[3],
    catalog.origin[0] + box[2], catalog.origin[1] - box[1]
  ].map(n => n.toFixed(1)).join(', ')}. Treat these bounds as context for the one selected place.` : '';
  prompt.value = `${task} ${place.name} for Open 3D London. Work on this one place only.
Status: ${labels[place.status]}
OpenStreetMap: ${place.ids.length ? place.ids.map(id => 'https://www.openstreetmap.org/' + id).join(', ') : 'No matching ID in the model entry. Verify the place using the coordinates.'}
Coordinates (EPSG:27700): ${coordinates}${area}
${place.issue ? 'Existing issue: ' + place.issue[1] + '\n' : ''}
Project: ${SOURCE}
Follow CONTRIBUTING.md. Check existing models and open issues before starting. Have me confirm the one place and show me the current map in a small local build.
Use OSM for footprints and LiDAR for heights. Check openly licensed photos from more than one side and record each photo's page, author, date and licence. Never use Google Maps, Street View or other commercial maps or models. Say what you estimated.
Use the existing Python modelling kit and put the script, GLB and models.geojson in overrides/places/<place>/. Preview the model, run the small-area build and its checks, and show me the result. Keep it to one place per pull request. Ask before installing, downloading or sending anything.`;
  redraw();
}

function pick(point) {
  const dot = markers.filter(marker => Math.hypot(point.x - marker.x, point.y - marker.y) * scale < 8)
    .sort((a, b) => Math.hypot(a.x - point.x, a.y - point.y) - Math.hypot(b.x - point.x, b.y - point.y))[0];
  if (dot) return dot;
  ctx.resetTransform();
  return Array.from(visible.values()).filter(place => contains(place.bounds, point) &&
    ctx.isPointInPath(place.path, point.x, point.y, 'evenodd')).sort((a, b) => a.size - b.size)[0];
}

function select(place) {
  if (!place) {
    message.textContent = scale < .55 ? 'Zoom in to select individual building outlines.' : 'Select a building outline or a green model marker.';
    return;
  }
  selected.set(place.id, place);
  if (width <= 760 && (place.y - y) * scale > height * .52) centre(place.x, place.y + height * .14 / scale, scale);
  focus = place.id;
  review();
}

function drawing(on) {
  $('draw').setAttribute('aria-pressed', String(on));
  canvas.classList.toggle('drawing', on);
}

function events() {
  const field = $('search'), results = $('results');
  let names;
  field.oninput = async () => {
    results.replaceChildren();
    const query = field.value.trim();
    if (!query) return;
    try {
      const find = await (names ??= readJson('../tiles/search.js', 'search').then(searcher));
      if (query !== field.value.trim() || document.activeElement !== field) return;
      const { found, note } = find(query);
      results.replaceChildren();
      if (note) results.append(element('small', note));
      for (const place of found) {
        const button = element('button', place.title);
        button.append(element('span', place.where));
        button.onclick = () => {
          field.value = place.title;
          results.replaceChildren();
          centre(place.x, place.z, 1.5);
          canvas.focus();
        };
        results.append(button);
      }
    } catch {
      names = null;
      results.textContent = 'Search unavailable.';
    }
  };
  field.onfocus = field.oninput;
  field.onkeydown = event => {
    if (event.key === 'Enter') results.querySelector('button')?.click();
    if (event.key === 'Escape') results.replaceChildren();
  };
  document.addEventListener('pointerdown', event => {
    if (!event.target.closest('nav')) results.replaceChildren();
  });
  const at = e => {
    const rect = canvas.getBoundingClientRect();
    return [e.clientX - rect.left, e.clientY - rect.top];
  };
  $('zoom-in').onclick = () => zoom(1.65);
  $('zoom-out').onclick = () => zoom(1 / 1.65);
  $('overview').onclick = () => {
    field.value = '';
    drawing(false);
    centre(catalog.size[0] * CELL / 2, catalog.size[1] * CELL / 2, minimum);
    message.textContent = 'Select a green marker or zoom in to see buildings';
  };
  $('draw').onclick = () => {
    const on = $('draw').getAttribute('aria-pressed') === 'false';
    if (on && scale < .55) zoom(.55 / scale);
    drawing(on);
    message.textContent = on ? 'Drag a box. Buildings with centres inside it will be selected.' : '';
  };
  $('clear').onclick = () => {
    drawing(false);
    selected.clear();
    box = focus = null;
    review();
  };
  picker.onchange = () => {
    focus = picker.value;
    review();
    picker.focus();
  };
  $('remove').onclick = () => {
    selected.delete(focus);
    focus = selected.keys().next().value;
    review();
  };
  $('copy').onclick = async () => {
    try {
      await navigator.clipboard.writeText(prompt.value);
      message.textContent = 'Prompt copied.';
    } catch {
      $('preview').open = true;
      prompt.focus();
      prompt.select();
      message.textContent = 'The text is selected. Use your copy shortcut.';
    }
  };
  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    message.textContent = '';
    if (!pointer) zoom(Math.exp(-Math.max(-160, Math.min(160, e.deltaY)) * .006), at(e));
  }, { passive: false });
  canvas.addEventListener('pointerdown', e => {
    if (pointer || e.button !== 0) return;
    const start = at(e);
    pointer = { id: e.pointerId, start, last: start, point: localPoint(start),
      draw: $('draw').getAttribute('aria-pressed') === 'true', moved: false };
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove', e => {
    if (pointer?.id !== e.pointerId) return;
    const next = at(e);
    pointer.moved ||= Math.hypot(next[0] - pointer.start[0], next[1] - pointer.start[1]) > 4;
    if (!pointer.moved) return;
    message.textContent = '';
    if (pointer.draw) {
      box = bounds(pointer.point, localPoint(next));
      redraw();
    } else {
      x -= (next[0] - pointer.last[0]) / scale;
      y -= (next[1] - pointer.last[1]) / scale;
      pointer.last = next;
      changedView();
    }
  });
  canvas.addEventListener('pointerup', async e => {
    if (pointer?.id !== e.pointerId) return;
    const { point, draw, moved } = pointer;
    pointer = null;
    if (draw && moved) {
      const area = box;
      drawing(false);
      const rows = await Promise.all(cellKeys(area).map(([key]) => tile(key)));
      if (box !== area) return;
      selected.clear();
      for (const place of rows.flat()) {
        if (contains(area, place)) selected.set(place.id, place);
      }
      const included = new Set(Array.from(selected.values()).flatMap(place => place.models));
      for (const marker of markers) {
        if (!included.has(marker.models[0]) && contains(area, marker)) selected.set(marker.id, marker);
      }
      focus = selected.keys().next().value;
      review();
      if (!focus) { box = null; redraw(); message.textContent = 'No buildings in this area.'; }
    } else if (!moved && !draw) select(pick(point));
  });
  canvas.addEventListener('pointercancel', () => {
    if (pointer?.draw) box = null;
    pointer = null;
    review();
  });
  canvas.addEventListener('keydown', e => {
    const shifts = { ArrowUp: [0, -70], ArrowDown: [0, 70], ArrowLeft: [-70, 0], ArrowRight: [70, 0] };
    if (shifts[e.key]) {
      const [u, v] = shifts[e.key];
      x += u / scale;
      y += v / scale;
      changedView();
    } else if (e.key === '+' || e.key === '=') zoom(1.65);
    else if (e.key === '-') zoom(1 / 1.65);
    else if (e.key === 'Enter') select(pick(localPoint([width / 2, height / 2])));
    else if (e.key === 'Escape') drawing(false);
    else return;
    e.preventDefault();
  });
}

async function start() {
  catalog = await read('index.js', 'catalog');
  cells = new Set(catalog.cells);
  markers = Object.entries(catalog.models).filter(([, model]) => !model.parent).map(([name, model]) => {
    const [east, north] = model.point;
    const [x, y] = mapPoint(east, north);
    return { id: 'model:' + name, name: model.name, east, north, x, y, height: model.height,
      ids: model.ids, models: [name], status: 'modelled' };
  });
  const back = params.get('back');
  if (back && back.split(',').length === 6 && back.split(',').every(value => Number.isFinite(Number(value)))) {
    $('viewer-link').hash = back;
  }
  $('coverage').textContent = Object.keys(catalog.models).length + ' models' +
    (catalog.footprints ? ' · ' + catalog.footprints.toLocaleString('en-GB') + ' building footprints' : '');
  resize();

  const east = Number(params.get('e')), north = Number(params.get('n'));
  const requested = params.has('e') && params.has('n') && Number.isFinite(east) && Number.isFinite(north);
  const city = mapPoint(532500, 181040);
  const [px, py] = requested ? mapPoint(east, north) :
    cellKeys([city[0], city[1], city[0], city[1]]).length ? city : catalog.size.map(n => n * CELL / 2);
  centre(px, py + (requested && width <= 760 ? height * .14 / 1.4 : 0), requested ? 1.4 : .65);
  if (requested) {
    const rows = await Promise.all(cellKeys([px, py, px, py]).map(([key]) => tile(key)));
    const model = params.get('model');
    const preferred = markers.find(marker => marker.id === 'model:' + (catalog.models[model]?.parent || model)) ||
      rows.flat().find(place => place.id === params.get('id'));
    if (preferred) select(preferred);
    else {
      visible = new Map(rows.flat().map(place => [place.id, place]));
      select(pick({ x: px, y: py }));
    }
  }
  events();
  new ResizeObserver(resize).observe(canvas);
}

start().catch(error => {
  $('coverage').textContent = 'Could not load the contribution catalog. Rebuild the local contribution map.';
  console.error(error);
});
