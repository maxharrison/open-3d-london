import { openSound, resumeSound } from './sound.js';

// The Trainer's propeller pulses, while the jet has a steadier turbine note and more air noise.
export function setupPlaneSound() {
  let audio;
  function build() {
    const ctx = openSound(), out = ctx.createGain(), mix = ctx.createDynamicsCompressor();
    out.gain.value = 0;
    mix.threshold.value = -18;
    mix.ratio.value = 6;
    mix.connect(out).connect(ctx.destination);

    const buffer = ctx.createBuffer(1, ctx.sampleRate * 3, ctx.sampleRate), data = buffer.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const air = ctx.createBufferSource();
    air.buffer = buffer;
    air.loop = true;
    air.start();

    function voice(source, type, tone) {
      const filter = ctx.createBiquadFilter(), level = ctx.createGain();
      filter.type = type;
      filter.frequency.value = tone;
      level.gain.value = 0;
      source.connect(filter).connect(level).connect(mix);
      return { pitch: source.frequency, tone: filter.frequency, level: level.gain };
    }
    const prop = ctx.createOscillator(), turbine = ctx.createOscillator();
    prop.setPeriodicWave(ctx.createPeriodicWave(new Float32Array(7), new Float32Array([0, .75, 1, .24, .58, .16, .22])));
    turbine.type = 'triangle';
    audio = { ctx, out: out.gain, prop: voice(prop, 'lowpass', 440), turbine: voice(turbine, 'lowpass', 640),
      wind: voice(air, 'bandpass', 700), wheels: voice(air, 'lowpass', 145), contact: voice(air, 'lowpass', 205) };
    prop.start();
    turbine.start();
  }
  function play(trainer, power, speed, rolling, impact, distance) {
    if (!audio) build();
    const { ctx, out, prop, turbine, wind, wheels, contact } = audio;
    resumeSound(ctx);
    if (ctx.state !== 'running') return;
    const t = ctx.currentTime, set = (param, value) => param.setTargetAtTime(value, t, .08);
    const rush = Math.min(1, speed / 100);
    set(out, .64 / (1 + distance / 92));
    set(prop.pitch, 27 + 38 * power);
    set(prop.tone, 210 + 310 * power);
    set(prop.level, trainer ? .135 * power : 0);
    set(turbine.pitch, 105 + 255 * power);
    set(turbine.tone, 280 + 610 * power);
    set(turbine.level, trainer ? 0 : .092 * power);
    set(wind.tone, 390 + 690 * rush);
    set(wind.level, rush * (.06 + (trainer ? .07 : .14) * power));
    set(wheels.level, rolling * .19);
    if (impact) {
      contact.level.setTargetAtTime(.75 * impact, t, .004);
      contact.level.setTargetAtTime(0, t + .025, .09);
    }
  }
  function hush() {
    audio?.out.setTargetAtTime(0, audio.ctx.currentTime, .06);
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) hush(); });
  return { play, hush };
}
