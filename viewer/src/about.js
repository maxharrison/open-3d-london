import { contributionPath } from './contribute.js';
import { privacy } from './updates.js';

// The page about the map in the menu: what it is, and whom to thank. The README has the same credits.
// The address of the source code, https://github.com/maxharrison/open-3d-london, once it is public. Empty leaves it out.
export const SOURCE = 'https://github.com/maxharrison/open-3d-london';
// The article about how the map was made, https://maxharrison.me/posts/open-3d-london/, once it is public. Empty leaves it out.
export const ARTICLE = '';
const link = (url, text) => `<a href="${url}" target="_blank" rel="noopener">${text}</a>`;
const haven = names => names.map(name => link('https://polyhaven.com/a/' + name.toLowerCase().replaceAll(' ', '_'), name)).join(', ');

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
