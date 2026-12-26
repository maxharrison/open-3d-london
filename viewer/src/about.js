// The page about the map in the menu: what it is, and whom to thank. The README has the same credits.
// The address of the source code, https://github.com/maxharrison/open-3d-london, once it is public. Empty leaves it out.
export const SOURCE = '';
// The article about how the map was made, https://maxharrison.me/posts/open-3d-london/, once it is public. Empty leaves it out.
export const ARTICLE = '';
const link = (url, text) => `<a href="${url}" target="_blank" rel="noopener">${text}</a>`;
const haven = names => names.map(name => link('https://polyhaven.com/a/' + name.toLowerCase().replaceAll(' ', '_'), name)).join(', ');

export const about = `
  <h2>Open 3D London</h2>
  <p>A model of London at true scale, made with AI from open data. Drive, walk and fly around it.</p>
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
    The page sets no cookies, tracks nobody and loads nothing from other sites.</p>`;

// What people can paste into an AI coding agent to model a building with it.
const PROMPT = `Help me model a real building for Open 3D London, an open 3D model of London.

1. Clone ${SOURCE} and read README.md, CONTRIBUTING.md and overrides/AGENTS.md.
2. Check that I have what CONTRIBUTING.md asks for, such as Nix and Google Chrome. Tell me what is missing and ask me before you install anything.
3. Ask me which building or place I want to model. If I have no idea, suggest three small ones that nobody has modelled yet. Check overrides/places/ and the open issues first.
4. Build the small area around it, so that I can see how it looks today.
5. Write the model with me. Use only OpenStreetMap, the LiDAR survey, my own photos and openly licensed photos. Never use Google Maps, Street View or other commercial maps. Show me pictures after each round and ask me what looks wrong.
6. When I am happy, run the checks in CONTRIBUTING.md and prepare a pull request. Show it to me before you send anything.

Explain things simply. I may not know Git, Python or 3D modelling.`;
// The prompt needs the public source code.
export const help = SOURCE && `
  <h2>Help build London</h2>
  <p>Most buildings here are made by rules. You can model a real one, such as your local pub, your school or your station,
    and send it in. You do not need to know 3D software. An AI coding agent, such as Claude Code or Codex, can do it with you.</p>
  <p>Copy this prompt into your agent:</p>
  <pre>${PROMPT}</pre>
  <p><button class="copy">Copy</button></p>
  <p>${link(SOURCE + '/blob/main/CONTRIBUTING.md', 'Contributing guide')} · ${link(SOURCE, 'Source code')}</p>`;
