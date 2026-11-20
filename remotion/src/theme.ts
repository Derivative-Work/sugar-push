// Sugar Push's rendered layer: the clean, crisp counterpoint to the generated footage. One look for every overlay:
// - Type: Jost (a geometric sans after the 1920s ballroom-poster grotesques, and the wide-tracked caps of 2015's
//   indie typography) for everything said "on the floor"; a 5x7 dot-matrix drawn as squares (PixelFont.tsx) for what
//   the camcorder says (the year stamp, REC). Inter only on the status-page callback, as in All Systems Operational.
// - Colour: warm ivory text with a tight dark halo (legible over busy footage without a box); one cool accent, the
//   slot's mint, which the warm hall never contains: the slot line, the lower-third rule, the banner's glyph and the
//   retention modal's "Yes" (the pull back into the slot). Camcorder red only on REC.
// - Motion: hard cuts on the beat for counts and years; 6-frame fades for labels; no bounce, no scale, no drift. Every
//   resting position is a whole pixel. The only things that move are the ones that must: the REC dot following her,
//   the slot line following the camera, the banner arriving.
// No real company's colours: no four-colour squares, no Fluent or Copilot blues, no OS notification styling.
export const T = {
  ivory: '#f6f1e7',
  ivorySoft: 'rgba(246,241,231,0.72)',
  ivoryFaint: 'rgba(246,241,231,0.28)',
  ink: '#16120f',
  inkSoft: '#5b524b',
  slot: '#8af3e1', // the accent: the slot's mint
  slotCore: '#f2fffc',
  rec: '#e5322d',
  osd: '#f4f4ef', // camcorder on-screen display white
  card: '#f6f1e7',
  endBg: '#100e0c',
  // the status page (All Systems Operational's theme.ts, 701009f)
  ok: '#2f9e68',
  okSoft: '#e3f3ea',
  // the bridge's vector world (S10)
  bridgeWall: '#1d1922',
  bridgeFloor: '#29232f',
  bridgeFloorLine: '#3a3241',
};

/** Frame geometry: 1920x1080; labels sit inside a 120 x 96 px margin (between action-safe and title-safe). */
export const M = {x: 120, y: 96};

/** The halo that keeps ivory type legible over busy footage: a crisp 2 px drop plus a soft dark bloom. */
export const HALO = '0 2px 0 rgba(10,8,6,0.45), 0 0 3px rgba(10,8,6,0.55), 0 0 22px rgba(10,8,6,0.55)';
export const HALO_BIG = '0 3px 0 rgba(10,8,6,0.4), 0 0 4px rgba(10,8,6,0.55), 0 0 36px rgba(10,8,6,0.6)';

/** Motion constants (frames at 30 fps). */
export const FADE = 6;
