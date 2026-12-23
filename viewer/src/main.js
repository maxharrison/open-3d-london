// Bundle entry. tiles/index.js calls showMap once the page has loaded.
import { showMap } from './map.js';

globalThis.showMap = showMap;
