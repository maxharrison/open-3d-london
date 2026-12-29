import { openSound } from './sound.js';

// The sounds of one train, all made here: wheels on the rails, the motors, the brakes and the doors.
export function setupTrainSound() {
  let audio, knocked = 0;
  function build() {
    const ctx = openSound(), out = ctx.createGain(), mix = ctx.createDynamicsCompressor(), far = ctx.createBiquadFilter();
    out.gain.value = 0;
    mix.threshold.value = -20;
    mix.ratio.value = 5;
    // The distance and the walls of the car take the high notes first.
    far.type = 'lowpass';
    mix.connect(far).connect(out).connect(ctx.destination);
    const buffer = ctx.createBuffer(1, ctx.sampleRate * 3, ctx.sampleRate), data = buffer.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const air = ctx.createBufferSource();
    air.buffer = buffer;
    air.loop = true;
    air.start();
    const gain = into => {
      const made = ctx.createGain();
      made.gain.value = 0;
      made.connect(into);
      return made;
    };
    function noise(type, frequency, q) {
      const filter = ctx.createBiquadFilter(), level = gain(mix);
      filter.type = type;
      filter.frequency.value = frequency;
      filter.Q.value = q;
      air.connect(filter).connect(level);
      return { pitch: filter.frequency, level: level.gain };
    }
    function voice(type, tone) {
      const source = ctx.createOscillator(), filter = ctx.createBiquadFilter(), level = gain(mix);
      source.type = type;
      filter.frequency.value = tone;
      source.connect(filter).connect(level);
      source.start();
      return { pitch: source.frequency, level: level.gain };
    }
    audio = { ctx, out: out.gain, far: far.frequency, rumble: noise('lowpass', 110, .8), roar: noise('bandpass', 420, .7), brakes: noise('bandpass', 2900, 14),
      hiss: noise('highpass', 2400, .5), knock: noise('lowpass', 170, 3), motor: voice('sawtooth', 700), hum: voice('triangle', 900), pip: voice('sine', 3000) };
  }
  // A short sound: up at once, and down again.
  function strike({ level }, at, loud, fade) {
    level.setTargetAtTime(loud, at, .004);
    level.setTargetAtTime(0, at + .02, fade);
  }
  // travelled is the way of the train in metres, push how hard it speeds up or brakes, from 1 to -1, and distance that of the
  // camera from the train, 0 inside.
  function play({ travelled, speed, push, distance }) {
    if (!audio) build();
    const { ctx } = audio, t = ctx.currentTime, set = (param, value) => param.setTargetAtTime(value, t, .1), quick = speed / 16;
    // The silent stand-in does not resume.
    if (ctx.state !== 'running') ctx.resume().catch(() => {});
    set(audio.out, .8 / (1 + distance / 14));
    set(audio.far, distance ? 250 + 7000 / (1 + distance / 12) : 2600);
    // Even at rest, fans and pumps hum under the floor.
    set(audio.rumble.level, .05 + .9 * quick);
    set(audio.rumble.pitch, 70 + 90 * quick);
    set(audio.roar.level, .55 * quick * quick);
    set(audio.roar.pitch, 260 + 420 * quick);
    // The motors sing while they push or brake, higher as the train gets faster.
    const work = speed ? Math.abs(push) : 0;
    set(audio.motor.pitch, 45 + 26 * speed);
    set(audio.motor.level, .07 * work);
    set(audio.hum.pitch, 180 + 74 * speed);
    set(audio.hum.level, .006 + .05 * work + .012 * quick);
    set(audio.brakes.level, push < 0 && speed < 5 && speed > .2 ? .5 * (1 - speed / 5) : 0);
    // Two pairs of wheels knock over each joint of the rails.
    const joint = Math.floor(travelled / 18);
    if (joint !== knocked) {
      knocked = joint;
      for (const late of [0, 2.05]) if (speed > 1) strike(audio.knock, t + late / speed, 1.1 * Math.min(1, .4 + quick), .035);
    }
  }
  // What the doors do: pips before they close, a hiss of air, and a thud at the end.
  function doors(what) {
    if (!audio) return;
    const t = audio.ctx.currentTime;
    if (what === 'warn') for (let i = 0; i < 4; i++) {
      audio.pip.pitch.setValueAtTime(i % 2 ? 990 : 1180, t + .24 * i);
      strike(audio.pip, t + .24 * i, .12, .05);
    } else {
      strike(audio.hiss, t, .3, .22);
      strike(audio.knock, t + 1.15, 1.2, .05);
    }
  }
  function hush() {
    audio?.out.setTargetAtTime(0, audio.ctx.currentTime, .06);
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) hush(); });
  return { play, doors, hush };
}
