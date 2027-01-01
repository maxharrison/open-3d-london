// What each setting draws. Other files read the numbers of the one in use from detail.
const SETTINGS = {
  low: { title: 'Low', ratio: 1, shadows: 2048, full: 400, fine: 200, far: 2000, packs: 150, trees: .5, pictures: 512, samples: 0, still: 2, occlusion: false, simple: true },
  medium: { title: 'Medium', ratio: 1.5, shadows: 2048, full: 750, fine: 320, far: 4000, packs: 250, trees: 1, pictures: 1024, samples: 4, still: 0, occlusion: true, simple: false },
  // Pixels for each point of the screen, pixels across the shadows, how far full buildings, fine ground and simple blocks
  // reach in metres, and the houses that stand in packs, the share of the trees, pixels across the materials, samples in a pixel, how many frames the shadows stay
  // still, and whether walls leave out what windows show.
  high: { title: 'High', ratio: 2, shadows: 4096, full: 950, fine: 320, far: 5000, packs: 350, trees: 1, pictures: 1024, samples: 4, still: 0, occlusion: true, simple: false }
};
export const NAMES = Object.keys(SETTINGS);
const CHOICES = ['auto', ...NAMES];
export const detail = {};

// The name of the graphics chip, as far as the browser tells.
export function chipOf(gl) {
  const more = gl.getExtension('WEBGL_debug_renderer_info');
  return gl.getParameter(more ? more.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
}
function guess(chip) {
  if (/swiftshader|llvmpipe|basic render|mali|adreno|powervr/i.test(chip) || /intel/i.test(chip) && !/arc/i.test(chip) || navigator.deviceMemory <= 4) return 'low';
  if (/apple m([3-9]|\d (pro|max|ultra))|rtx|gtx 1[0-9]|radeon rx|arc/i.test(chip)) return 'high';
  return 'medium';
}

// Choose a setting for this computer, unless the person chose one before. changed runs after each change.
export function setupDetail(gl, changed) {
  let best = guess(chipOf(gl));
  // Phones and tablets have little memory for a page. map.js asks for Low after the graphics have stopped.
  try { if (sessionStorage.low) best = 'low'; } catch {}
  if (!matchMedia('(any-pointer: fine)').matches) {
    best = 'low';
    SETTINGS.low.fine = 120;
  }
  let choice = 'auto', name = best;
  // Storage can be blocked.
  try { choice = localStorage.detail ?? choice; } catch {}
  if (NAMES.includes(choice)) name = choice;
  else choice = 'auto';
  Object.assign(detail, SETTINGS[name]);
  function use(next) {
    if (next === name) return;
    name = next;
    Object.assign(detail, SETTINGS[name]);
    changed();
  }
  return {
    use,
    get name() { return name; },
    get title() { return (choice === 'auto' ? 'Auto · ' : '') + detail.title; },
    next(by) {
      choice = CHOICES[(CHOICES.indexOf(choice) + by + CHOICES.length) % CHOICES.length];
      try { localStorage.detail = choice; } catch {}
      use(choice === 'auto' ? best : choice);
    },
    // Whether the page may choose and has nothing left to leave out but pixels.
    get last() { return this.auto && name === NAMES[0]; },
    get auto() { return choice === 'auto'; },
    // Go down one setting or back to the first one, if the page may choose. lower returns whether it did.
    lower() {
      const at = NAMES.indexOf(name);
      if (choice !== 'auto' || !at) return false;
      use(NAMES[at-1]);
      return true;
    },
    restore() { if (choice === 'auto') use(best); }
  };
}
