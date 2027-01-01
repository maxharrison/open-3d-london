import { contributionPath } from './contribute.js';
import { privacy } from './updates.js';

// The page about the map in the menu: what it is, and whom to thank. The README has the same credits.
// The address of the source code, https://github.com/maxharrison/open-3d-london, once it is public. Empty leaves it out.
export const SOURCE = 'https://github.com/maxharrison/open-3d-london';
// The article about how the map was made, https://maxharrison.me/posts/open-3d-london/, once it is public. Empty leaves it out.
export const ARTICLE = '';
const link = (url, text) => `<a href="${url}" target="_blank" rel="noopener">${text}</a>`;
const haven = names => names.map(name => link('https://polyhaven.com/a/' + name.toLowerCase().replaceAll(' ', '_'), name)).join(', ');

// The official white logo, from the press kit of Mapillary. Its colours and proportions must stay.
const MAPILLARY = `<a class="logo" href="https://www.mapillary.com" target="_blank" rel="noopener" aria-label="Mapillary"><svg viewBox="27 27 274 64"><path d="M134.8 40.2L134.8 78.5L127.6 78.5L127.6 58.6L119.4 78.5L115.4 78.5L107.3 58.6L107.3 78.5L100 78.5L100 40.2L107.5 40.2L117.4 64.3L127.4 40.2L134.8 40.2L134.8 40.2ZM166.6 48.6L172.9 48.6L172.9 51C173.3 50.2 174.2 49.4 175.5 48.8C176.8 48.2 178.2 47.8 179.7 47.8C181.2 47.8 182.5 48.2 183.8 48.9C185.1 49.5 186.2 50.5 187.2 51.9C188.1 53.2 188.9 54.8 189.4 56.8C190 58.7 190.2 61 190.2 63.5C190.2 66.1 190 68.3 189.4 70.3C188.9 72.2 188.2 73.9 187.2 75.2C186.3 76.5 185.2 77.5 184 78.2C182.7 78.8 181.3 79.2 179.8 79.2C178.2 79.2 176.9 78.9 175.9 78.4C175 77.9 174.3 77.2 173.8 76.5L173.8 88.4L166.6 90L166.6 48.6L166.6 48.6ZM178 72C181.5 72 183.3 69.2 183.3 63.5C183.3 60.8 182.9 58.7 182 57.2C181.1 55.8 179.8 55.1 178.2 55.1C177 55.1 176 55.5 175.2 56.4C174.4 57.2 173.8 58.3 173.3 59.4L173.3 68C173.8 69.3 174.5 70.3 175.4 71C176.2 71.7 177.1 72 178 72L178 72L178 72ZM200.7 48.6L200.7 78.5L193.4 78.5L193.4 48.6L200.7 48.6L200.7 48.6ZM193.4 41.9C193.4 40.9 193.7 39.9 194.4 39.2C195.1 38.4 196 38 197 38C198 38 198.9 38.4 199.6 39.2C200.3 39.9 200.7 40.9 200.7 41.9C200.7 43 200.3 43.8 199.6 44.5C198.9 45.3 198 45.6 197 45.6C196 45.6 195.1 45.3 194.4 44.5C193.7 43.8 193.4 43 193.4 41.9L193.4 41.9L193.4 41.9ZM204.5 40.7L211.8 38.2L211.8 78.5L204.5 78.5L204.5 40.7L204.5 40.7ZM215.6 40.7L222.8 38.2L222.8 78.5L215.6 78.5L215.6 40.7L215.6 40.7ZM262.3 48.6L262.3 50.6C262.8 49.8 263.6 49.1 264.7 48.6C265.9 48.1 267.1 47.8 268.3 47.8C269.1 47.8 269.9 48 270.7 48.2C271.5 48.5 272.1 48.9 272.5 49.5L269.9 56.2C269 55.4 268 55 266.9 55C266 55 265.2 55.3 264.5 56C263.8 56.7 263.2 57.7 262.7 59.2L262.7 78.5L255.4 78.5L255.4 48.6L262.3 48.6L262.3 48.6ZM244.3 76.3C242.4 78 240.1 79.2 237.7 79.2C229.4 79.2 225.9 72.2 225.9 63.6C225.9 54.9 229.4 47.9 237.7 47.9C240.3 47.9 242.5 49.1 244.3 50.8L244.3 48.3L251.7 48.3L251.7 78.8L244.3 78.8L244.3 76.3L244.3 76.3ZM244.3 68.7C243.4 70.8 241.8 72.1 239.4 72.1C234.9 72.2 233.2 68.4 233.1 63.7C233 58.9 234.6 55.1 239.1 55C241.4 54.9 243.3 56.4 244.3 58.9L244.3 68.7L244.3 68.7ZM156.3 76.3C154.4 78 152.1 79.2 149.7 79.2C141.3 79.2 137.9 72.2 137.9 63.6C137.9 54.9 141.3 47.9 149.7 47.9C152.3 47.9 154.5 49.1 156.3 50.8L156.3 48.3L163.7 48.3L163.7 78.8L156.3 78.8L156.3 76.3L156.3 76.3L156.3 76.3ZM156.3 68.7C155.4 70.8 153.7 72.1 151.4 72.1C146.9 72.2 145.2 68.4 145.1 63.7C145 58.9 146.6 55.1 151.1 55C153.4 54.9 155.2 56.4 156.3 58.9L156.3 68.7L156.3 68.7L156.3 68.7ZM285.9 89.1L278.3 89.1L282.8 75.9L273.3 48.6L281.3 48.6L286.7 65.9L292.1 48.6L300 48.6L285.9 89.1L285.9 89.1ZM56 71C54.9 70.4 54.7 69.5 55.3 68.4C55.5 67.9 56.2 66.9 56.7 66C57.4 64.9 58.5 64.9 59 65.2C59.6 65.6 68 69.9 68.5 70.2C69.8 70.9 71.6 69.3 70.8 67.9C70.4 67.3 66.9 60.9 65.8 58.8C65.3 57.8 65.4 56.9 66.5 56.4C67.1 56.1 68.1 55.5 69 55C69.8 54.4 71 54.8 71.5 55.6C72 56.4 86.2 82.6 86.6 83.4C87.5 85 85.8 86.7 84.1 85.8C83.3 85.4 57.1 71.5 56 71ZM28.4 56.3C27 55.6 27.2 53.6 29 53.1C30.5 52.7 42.6 48.6 46.2 47.4C46.9 47.2 47.4 46.7 47.6 46C48.9 42.4 53.1 30.1 53.5 28.8C54.1 27.2 56.1 27.1 56.9 28.7C57.2 29.3 68.1 49.1 68.5 50C68.9 50.8 68.7 51.8 67.8 52.3C66.9 52.8 65.5 53.6 65 53.9C64.1 54.5 63.3 54.1 62.9 53.3C62.5 52.4 59.3 46.9 58.1 44.5C57.4 43.4 55.5 42.9 54.9 44.8C54.4 46.2 53.3 49.4 52.7 51C52.5 51.7 52 52.2 51.3 52.4C49.7 53 46.7 54 44.9 54.5C43.7 55 43.1 56.9 44.8 57.7C45.1 57.9 52.8 62 53.6 62.4C54.4 62.7 54.8 63.8 54.4 64.6C53.7 65.6 52.9 67 52.6 67.4C52.1 68.2 51.1 68.4 50.3 68C49.4 67.5 28.9 56.6 28.4 56.3Z"/></svg></a>`;

export const about = `
  <h2>Open 3D London</h2>
  <p>A model of London at true scale, made with AI from open data. Walk, cycle, drive and fly around it.</p>
  <p>Parts of it are estimates, such as fronts, roofs, trees and street markings. Do not use it to find your way, or for
    anything where safety counts.</p>
  <p>Houses come from OpenStreetMap. Where it has none yet, such as in parts of Wembley, the map shows grass. You can
    ${link('https://www.openstreetmap.org', 'add your street there')}.</p>
  <p>${SOURCE && link(SOURCE, 'Source code on GitHub') + ' · '}${link('https://maxharrison.me', 'maxharrison.me')}</p>
  <h2>Sources</h2>
  <p>Map data © ${link('https://www.openstreetmap.org/copyright', 'OpenStreetMap contributors')}, licensed under the ODbL.
    ${link('https://download.geofabrik.de/europe/united-kingdom/england/greater-london.html', 'Greater London extract from Geofabrik')}.</p>
  <p>${link('https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc', 'Environment Agency 1 m LiDAR composite')} and
    ${link('https://environment.data.gov.uk/dataset/df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb', 'first return DSM')}
    © Environment Agency copyright and/or database right 2022. All rights reserved.
    ${link('https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/', 'Open Government Licence v3.0')}.</p>
  <p>Coordinates are converted with the ${link('https://www.ordnancesurvey.co.uk/geodesy-positioning/coordinate-transformations/resources', 'Ordnance Survey’s OSTN15 grid')},
    converted by the ${link('https://cdn.proj.org/uk_os_README.txt', 'PROJ data collection')}. Derived from work by Ordnance Survey.
    ${link('https://opensource.org/licenses/bsd-license.php', '2-Clause BSD licence')}.</p>
  <p>Textures from ${link('https://polyhaven.com/license', 'Poly Haven under CC0')}: ${haven(['Clean Asphalt', 'Concrete Pavement 02', 'Brown Mud Dry',
    'Grass Ground', 'Gravel Ground 01', 'Square Cobblestone', 'Brick Wall 09', 'Sandstone Blocks 08', 'Concrete Wall 004', 'Grey Plaster 02',
    'Gravel Stones', 'Bitumen', 'Roof Slates 02', 'Clay Roof Tiles 02'])}. The light of the sky comes from ${haven(['Canary Wharf'])}.</p>
  <p>Some landmarks are modelled by hand after photographs${SOURCE && ', which the source code lists with their authors and licences'}.</p>
  <p>Some house fronts were read from street photos on ${link('https://www.mapillary.com', 'Mapillary')},
    ${link('https://creativecommons.org/licenses/by-sa/4.0/', 'CC BY-SA 4.0')}.${SOURCE ? ` ${link(SOURCE + '/blob/main/overrides/places/lambs-conduit-street/models/fronts.json', 'Photos and photographers')}.` : ''}</p>
  ${MAPILLARY}
  <p>Drawn with ${link('https://threejs.org', 'Three.js')} under the ${link('https://github.com/mrdoob/three.js/blob/dev/LICENSE', 'MIT licence')}.
    The page sets no cookies, does not track you and loads nothing from other sites.</p>
  <p>Not connected with Transport for London.</p>
  <h2>What the page counts</h2>
  <p>I want to know which parts of London people visit, to improve those first. So the page counts in which squares of 768 metres
    you are, for how many seconds, and whether you walk, cycle, drive, fly, ride the Tube or look around. It also counts in which
    square a trip starts. It sends these numbers to this website when you close the page or go to another tab. If you came through a
    link that names its site, such as Hacker News, it also counts one visit from there.</p>
  <p>The database keeps only the totals of all visitors for each day. It does not contain your IP address, your browser, your
    route or anything else about you. The page stores nothing on your device for this. The database is at Cloudflare, in the
    European Union. Cloudflare also runs this website. It uses your IP address for a moment to stop too many messages.</p>
  ${privacy}`;

const MARK = '<svg viewBox="0 0 16 16"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38v-1.49c-2.23.48-2.7-1.07-2.7-1.07-.36-.92-.89-1.17-.89-1.17-.73-.5.05-.49.05-.49.81.06 1.23.83 1.23.83.72 1.23 1.88.87 2.34.67.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.6 7.6 0 0 1 4 0c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48v2.19c0 .21.15.46.55.38A8 8 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg>';
// The sign of GitHub beside the title.
export const github = SOURCE && `<a class="mark" href="${SOURCE}" target="_blank" rel="noopener" aria-label="GitHub" title="GitHub">${MARK}</a>`;

// The card on the start screen and in the menu. It grows to show the prompt, and then its button copies it. build.py puts in
// PROMPT from CONTRIBUTING.md.
export const card = SOURCE && `
  <h2>Help model London</h2>
  ${CONTRIBUTE ? `<p>Choose a building on the <a href="${contributionPath}">contribution map</a> to see who made it or get a modelling prompt for your AI coding agent.</p>` : `<p>Most of the city is generated from OpenStreetMap, so most buildings are only an estimate. The latest AI models are very good
    at 3D modelling. With open data and photos, we can get London right, building by building.</p>`}
  <div class="more"><div>
    <pre>${PROMPT}</pre>
    <p>Paste it into your AI coding agent, such as Claude Code or Codex. ${link(SOURCE + '/blob/main/CONTRIBUTING.md', 'Contributing guide')}</p>
  </div></div>
  <button class="copy">${CONTRIBUTE ? 'General prompt' : 'Show prompt'}</button>
  <a class="github" href="${SOURCE}" target="_blank" rel="noopener">${MARK}GitHub</a>
  ${ARTICLE && `<p>${link(ARTICLE, 'How it was built')}</p>`}`;
