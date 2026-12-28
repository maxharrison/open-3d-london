import { openSound } from './sound.js';

// The sound of the helicopter: the beat of the blades, the engine and the whine of the tail rotor.
export function setupRotorSound() {
  let audio;
  function build() {
    const ctx = openSound(), out = ctx.createGain(), mix = ctx.createDynamicsCompressor(), far = ctx.createBiquadFilter();
    out.gain.value = 0;
    mix.threshold.value = -18;
    mix.ratio.value = 6;
    // The distance takes the high notes first.
    far.type = 'lowpass';
    mix.connect(far).connect(out).connect(ctx.destination);
    const buffer = ctx.createBuffer(1, ctx.sampleRate * 3, ctx.sampleRate), data = buffer.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const air = ctx.createBufferSource();
    air.buffer = buffer;
    air.loop = true;
    air.start();
    function voice(type, frequency, tone, level, into = mix) {
      const source = ctx.createOscillator(), filter = ctx.createBiquadFilter(), gain = ctx.createGain();
      source.type = type;
      source.frequency.value = frequency;
      filter.frequency.value = tone;
      gain.gain.value = level;
      source.connect(filter).connect(gain).connect(into);
      source.start();
      return { pitch: source.frequency, level: gain.gain };
    }
    // Each blade that passes is a short push of air. One wave with many harmonics opens the gain for it.
    const beat = ctx.createOscillator(), push = ctx.createGain(), chop = ctx.createGain(), dull = ctx.createBiquadFilter(), wash = ctx.createGain();
    const n = 9, waves = Float32Array.from({ length: n }, (_, k) => k ? .8 ** k : 0);
    beat.setPeriodicWave(ctx.createPeriodicWave(waves, new Float32Array(n)));
    dull.type = 'bandpass';
    dull.frequency.value = 170;
    dull.Q.value = .5;
    chop.gain.value = .25;
    push.gain.value = .75;
    beat.connect(push).connect(chop.gain);
    air.connect(dull).connect(chop).connect(mix);
    beat.start();
    const low = ctx.createBiquadFilter();
    low.type = 'lowpass';
    low.frequency.value = 900;
    wash.gain.value = 0;
    air.connect(low).connect(wash).connect(mix);
    audio = { ctx, out: out.gain, far: far.frequency, beat: beat.frequency, chop: push.gain, wash: wash.gain,
      thump: voice('triangle', 58, 160, .5, chop), engine: voice('sawtooth', 90, 420, .1), whine: voice('triangle', 420, 1800, .02) };
  }
  // spin runs from 0 to 1, load is how hard the rotor works, and distance is that of the camera in metres.
  function play(spin, load, speed, distance) {
    if (!audio) build();
    const { ctx } = audio, t = ctx.currentTime, set = (param, value) => param.setTargetAtTime(value, t, .08);
    // The silent stand-in does not resume.
    if (ctx.state !== 'running') ctx.resume().catch(() => {});
    set(audio.out, .8 * Math.min(1, spin * 1.4) / (1 + distance / 45));
    set(audio.far, 300 + 6000 / (1 + distance / 40));
    set(audio.beat, 1 + 12.5 * spin);
    set(audio.chop, (.6 + .5 * load) * spin);
    set(audio.wash, .05 * spin + .0035 * speed);
    set(audio.thump.pitch, 20 + 38 * spin);
    set(audio.thump.level, (.6 + .4 * load) * spin);
    set(audio.engine.pitch, 20 + 74 * spin);
    set(audio.engine.level, (.06 + .06 * load) * spin);
    set(audio.whine.pitch, 40 + 400 * spin);
    set(audio.whine.level, .016 * spin);
  }
  function hush() {
    audio?.out.setTargetAtTime(0, audio.ctx.currentTime, .06);
  }
  return { play, hush };
}
