// Where sounds go. Without a sound device, or where the browser allows no sound, they go to a silent stand-in, so that the
// trip goes on.
export function openSound() {
  try {
    return new AudioContext();
  } catch {
    return new OfflineAudioContext(1, 1, 44100);
  }
}

export function resumeSound(ctx) {
  if (ctx && ctx.state !== 'running' && ctx.state !== 'closed' && !('startRendering' in ctx)) ctx.resume().catch(() => {});
}
