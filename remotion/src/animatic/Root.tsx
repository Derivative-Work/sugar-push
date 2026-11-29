// The animatic's overlay layer (M5 stage 3): one transparent composition per slice, every overlay of the cut list's
// overlay column at its shot's song frames, through the M3 kit's components (the cues are the kit's: overlay_cues.json
// and shot_times.json marks). The layers come as input props from scripts/m5/animatic.py overlays
// (renders/m5/animatic/overlays/<slice>.json); nothing here is typed by hand but the two new pieces of chorus 1's tape:
// the arrow (Lead 2's pull, decisions 76) and the pause glyph.
import React from 'react';
import {AbsoluteFill, Composition, interpolate, Sequence, useCurrentFrame} from 'remotion';
import {FPS, H, W} from '../config';
import {clamp, Frame, useJson} from '../components/Common';
import {Rec, YearStamp} from '../components/Camcorder';
import {Caption, Counts, LowerThird, Rotate, Stat} from '../components/Floor';
import {Banner} from '../components/Prompts';
import {OpeningCard} from '../components/Cards';
import {SlotLine} from '../components/SlotLine';
import {StatusPage} from '../components/StatusPage';
import {M, T} from '../theme';

type V = [number, number];
type ArrowData = {points: V[]; at: number; draw: number; until: number};

/** Chorus 1's arrow: drawn from her toward Lead 2 along the joined hands (a quadratic curve through the hands), the
 * slot's mint with the kit's dark halo, its head at him; it draws on over `draw` frames from `at` and holds. */
export const TapeArrow: React.FC<{src: string}> = ({src}) => {
  const f = useCurrentFrame();
  const d = useJson<ArrowData>(src);
  if (!d) return null;
  const [p0, p1, p2] = d.points;
  const k = interpolate(f, [d.at, d.at + d.draw], [0, 1], clamp);
  if (f < d.at || k <= 0) return null;
  const e = 1 - (1 - k) * (1 - k);
  // the curve and its length, sampled
  const N = 64;
  const pts: V[] = [];
  for (let i = 0; i <= N; i++) {
    const t = (i / N) * e;
    const a = (1 - t) * (1 - t), b = 2 * (1 - t) * t, c = t * t;
    pts.push([a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]]);
  }
  const path = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');
  const tip = pts[pts.length - 1], pre = pts[Math.max(0, pts.length - 5)];
  const ang = Math.atan2(tip[1] - pre[1], tip[0] - pre[0]);
  const hl = 34, hw = 20;
  const head = [
    [tip[0], tip[1]],
    [tip[0] - hl * Math.cos(ang) + hw * Math.sin(ang), tip[1] - hl * Math.sin(ang) - hw * Math.cos(ang)],
    [tip[0] - hl * Math.cos(ang) - hw * Math.sin(ang), tip[1] - hl * Math.sin(ang) + hw * Math.cos(ang)],
  ].map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');
  return (
    <Frame>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs><filter id="arrow-glow" x={-W} y={-H} width={3 * W} height={3 * H} filterUnits="userSpaceOnUse"><feGaussianBlur stdDeviation={6} /></filter></defs>
        <path d={path} fill="none" stroke="rgba(10,8,6,0.6)" strokeWidth={16} strokeLinecap="round" filter="url(#arrow-glow)" />
        <path d={path} fill="none" stroke={T.slot} strokeWidth={9} strokeLinecap="round" />
        {k > 0.92 && <polygon points={head} fill={T.slot} stroke="rgba(10,8,6,0.7)" strokeWidth={3} paintOrder="stroke" />}
      </svg>
    </Frame>
  );
};

/** A consumer tape's pause glyph (two bars), in the camcorder's on-screen white with REC's dark outline, top left
 * where REC sits; no brand marks, no text. */
export const PauseGlyph: React.FC = () => {
  const u = 6, h = 7 * u, w = 2 * u;
  const x0 = M.x, y0 = M.y;
  return (
    <Frame>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        {[0, 1].map((i) => (
          <rect key={i} x={x0 + i * (w + 2 * u)} y={y0} width={w} height={h} fill={T.osd} stroke="rgba(0,0,0,0.92)" strokeWidth={4} paintOrder="stroke" />
        ))}
      </svg>
    </Frame>
  );
};

type Layer = {kind: string; from: number; frames: number; props?: Record<string, unknown>};
type SliceProps = {frames: number; layers: Layer[]};

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const KIT: Record<string, React.FC<any>> = {OpeningCard, YearStamp, SlotLine, Rec, Stat, Rotate, Counts, Banner, TapeArrow, PauseGlyph,
  LowerThird, Caption, StatusPage};

export const Slice: React.FC<SliceProps> = ({layers}) => (
  <AbsoluteFill>
    {layers.map((l, i) => {
      const C = KIT[l.kind];
      return <Sequence key={i} from={l.from} durationInFrames={l.frames}><C bg="none" {...(l.props ?? {})} /></Sequence>;
    })}
  </AbsoluteFill>
);

export const AnimaticRoot: React.FC = () => (
  <Composition id="AnimaticOverlay" component={Slice as React.FC<any>} durationInFrames={1} fps={FPS} width={W} height={H}
    defaultProps={{frames: 1, layers: []} as SliceProps}
    calculateMetadata={({props}) => ({durationInFrames: (props as SliceProps).frames})} />
);
