// Bundle entry. tiles/index.js calls showMap once the page has loaded.
import { showMap } from './map.js';

// The page has said by then if it cannot draw.
globalThis.showMap = map => document.getElementById('problem') || showMap(map);
