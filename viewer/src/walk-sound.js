import { openSound, resumeSound } from './sound.js';

// Low thud, shoe scrape, scrape strength and decay for stone, soft ground, gravel, asphalt and a train floor.
const shoes = [[240, 2050, .18, .033], [125, 950, .25, .066], [180, 2850, .38, .057], [165, 1420, .16, .043], [300, 1570, .16, .033]];

export function setupWalkSound(quiet) {
  let audio, playing = false;
  function build() {
    const ctx = openSound(), out = ctx.createGain(), buffer = ctx.createBuffer(1, ctx.sampleRate * 3, ctx.sampleRate);
    out.gain.value = 0;
    out.connect(ctx.destination);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const air = ctx.createBufferSource();
    air.buffer = buffer;
    air.loop = true;
    function voice(type) {
      const filter = ctx.createBiquadFilter(), level = ctx.createGain();
      filter.type = type;
      filter.Q.value = .7;
      level.gain.value = 0;
      air.connect(filter).connect(level).connect(out);
      return { tone: filter.frequency, level: level.gain };
    }
    audio = { ctx, out: out.gain, heel: voice('lowpass'), scrape: voice('bandpass'), wind: voice('bandpass') };
    air.start();
  }
  function ready() {
    if (quiet() || document.hidden) {
      hush();
      return false;
    }
    if (!audio) build();
    resumeSound(audio.ctx);
    if (audio.ctx.state !== 'running') return false;
    if (!playing) audio.out.setTargetAtTime(.62, audio.ctx.currentTime, .025);
    playing = true;
    return true;
  }
  function step(surface, speed, landing) {
    if (!ready()) return;
    const { ctx, heel, scrape } = audio, t = ctx.currentTime;
    const [low, high, grit, decay] = shoes[surface], variation = .88 + .24 * Math.random();
    const strength = Math.min(1.4, .64 + .10 * speed + .09 * landing);
    heel.tone.setValueAtTime(low * variation, t);
    scrape.tone.setValueAtTime(high * variation, t);
    heel.level.setTargetAtTime(.23 * strength, t, .004);
    heel.level.setTargetAtTime(0, t + .018, .034);
    scrape.level.setTargetAtTime(grit * strength, t + .009, .006);
    scrape.level.setTargetAtTime(0, t + .022, decay);
  }
  function wind(speed) {
    if (!ready()) return;
    const t = audio.ctx.currentTime;
    audio.wind.tone.setTargetAtTime(420 + Math.min(820, speed * 58), t, .16);
    audio.wind.level.setTargetAtTime(Math.min(.27, .05 + speed * .017), t, .16);
  }
  function stopWind() {
    audio?.wind.level.setTargetAtTime(0, audio.ctx.currentTime, .045);
  }
  function hush() {
    if (!playing) return;
    playing = false;
    stopWind();
    audio.out.setTargetAtTime(0, audio.ctx.currentTime, .035);
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) hush(); });
  return { step, wind, stopWind, hush };
}
