// The slot line (S1.2, S8.2): the crisp glowing line on the floor that stays perfectly crisp while the floor warps. It
// follows the shot camera: per frame it reads the line's two endpoints in image pixels and its width at each end from a
// JSON file the Blender cameras will export (format: overlay_cues.json "slot_format"; demos from
// scripts/m3_overlay_cues.py), and draws a tapered quad with a hard core and two glow layers.
import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {H, W} from '../config';
import {T} from '../theme';
import {atFrame, BgProps, clamp, Frame, useJson} from './Common';

export type SlotFrame = {a: [number, number]; b: [number, number]; wa?: number; wb?: number; on?: number};
export type SlotTrack = {frames: SlotFrame[]};

type V = [number, number];
const lerp = (p: V, q: V, t: number): V => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];

const quad = (a: V, b: V, wa: number, wb: number) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1;
  const nx = -dy / L, ny = dx / L;
  const p = (c: V, w: number, s: number) => `${(c[0] + s * nx * w / 2).toFixed(2)},${(c[1] + s * ny * w / 2).toFixed(2)}`;
  return `${p(a, wa, 1)} ${p(b, wb, 1)} ${p(b, wb, -1)} ${p(a, wa, -1)}`;
};

/** The line itself, as SVG (also used flat in the bridge). k: 0-1 reveal from the centre out; glow: 0-1. */
export const SlotLineSvg: React.FC<{a: V; b: V; wa?: number; wb?: number; k?: number; glow?: number; id?: string; minCore?: number}> = ({
  a, b, wa = 3, wb = 3, k = 1, glow = 1, id = 'slot', minCore = 2,
}) => {
  if (k <= 0) return null;
  const A = lerp(a, b, 0.5 - 0.5 * k), B = lerp(a, b, 0.5 + 0.5 * k);
  const wA = Math.max(minCore, wa + (wb - wa) * (0.5 - 0.5 * k)), wB = Math.max(minCore, wa + (wb - wa) * (0.5 + 0.5 * k));
  const layer = (s: number, add: number) => quad(A, B, wA * s + add, wB * s + add);
  return (
    <g>
      <defs>
        <filter id={`${id}-wide`} filterUnits="userSpaceOnUse" x={-W} y={-H} width={3 * W} height={3 * H}><feGaussianBlur stdDeviation={14} /></filter>
        <filter id={`${id}-near`} filterUnits="userSpaceOnUse" x={-W} y={-H} width={3 * W} height={3 * H}><feGaussianBlur stdDeviation={3.2} /></filter>
      </defs>
      <polygon points={layer(5, 14)} fill={T.slot} opacity={0.5 * glow} filter={`url(#${id}-wide)`} />
      <polygon points={layer(2.2, 3)} fill={T.slot} opacity={0.95 * glow} filter={`url(#${id}-near)`} />
      <polygon points={layer(1, 0)} fill={T.slotCore} />
    </g>
  );
};

export type SlotLineProps = BgProps & {
  /** Per-frame track: a JSON file in remotion/public (e.g. data/slot_S8.2.json) or inline frames. */
  src?: string;
  frames?: SlotFrame[];
  /** "Glows onto the floor" (S1.2): from frame `at`, the line draws out from its centre over `frames` frames while
   * the glow rises. Omit to have it on from the first frame (S8.2). */
  reveal?: {at: number; frames: number};
};

export const SlotLine: React.FC<SlotLineProps> = ({bg, src, frames, reveal}) => {
  const f = useCurrentFrame();
  const file = useJson<SlotTrack>(frames ? undefined : src);
  const track = frames ?? file?.frames;
  const k = reveal ? interpolate(f, [reveal.at, reveal.at + reveal.frames], [0, 1], clamp) : 1;
  const glow = reveal ? interpolate(f, [reveal.at, reveal.at + reveal.frames * 1.6], [0.2, 1], clamp) : 1;
  const fr = track && track.length ? atFrame(track, f) : null;
  return (
    <Frame bg={bg}>
      {fr && fr.on !== 0 && (
        <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
          <SlotLineSvg a={fr.a} b={fr.b} wa={fr.wa} wb={fr.wb} k={k * k * (3 - 2 * k)} glow={glow} />
        </svg>
      )}
    </Frame>
  );
};
