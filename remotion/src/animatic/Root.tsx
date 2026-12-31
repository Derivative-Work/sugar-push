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
import {Caption, Counts, LowerThird, Lyric, Rotate, SourceNote, Stat} from '../components/Floor';
import {Banner, Modal} from '../components/Prompts';
import {OpeningCard} from '../components/Cards';
import {SlotLine} from '../components/SlotLine';
import {StatusPage} from '../components/StatusPage';
import {M, T} from '../theme';
import {Short, SHORT_H, SHORT_W, ShortProps} from './Short';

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
  const tip = pts[pts.length - 1];
  // the direction at the tip, from a point a head's length back along the curve
  const back = pts.find((p) => Math.hypot(p[0] - tip[0], p[1] - tip[1]) <= 34) ?? pts[0];
  const ang = Math.atan2(tip[1] - back[1], tip[0] - back[0]);
  const hl = 34, hw = 20;
  const cs = Math.cos(ang), sn = Math.sin(ang);
  // the shaft stops inside the head (decisions 98): its line ends 0.6 of the head back from the tip, where the head is wider
  // than the line's round cap; the halo ends at the head's base, so nothing of the line shows through or past the head
  const cut = (d: number) => {
    const keep = pts.filter((p) => Math.hypot(p[0] - tip[0], p[1] - tip[1]) >= d);
    const end: V = [tip[0] - d * cs, tip[1] - d * sn];
    return [...(keep.length ? keep : [pts[0]]), end];
  };
  const toPath = (ps: V[]) => ps.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');
  const showHead = k > 0.92;
  const line = toPath(showHead ? cut(hl * 0.6) : pts);
  const halo = toPath(showHead ? cut(hl) : pts);
  const head = [
    [tip[0], tip[1]],
    [tip[0] - hl * cs + hw * sn, tip[1] - hl * sn - hw * cs],
    [tip[0] - hl * cs - hw * sn, tip[1] - hl * sn + hw * cs],
  ].map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');
  return (
    <Frame>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs><filter id="arrow-glow" x={-W} y={-H} width={3 * W} height={3 * H} filterUnits="userSpaceOnUse"><feGaussianBlur stdDeviation={6} /></filter></defs>
        <path d={halo} fill="none" stroke="rgba(10,8,6,0.6)" strokeWidth={16} strokeLinecap="round" filter="url(#arrow-glow)" />
        {showHead && <polygon points={head} fill="rgba(10,8,6,0.6)" filter="url(#arrow-glow)" />}
        <path d={line} fill="none" stroke={T.slot} strokeWidth={9} strokeLinecap="round" />
        {showHead && <polygon points={head} fill={T.slot} stroke="rgba(10,8,6,0.7)" strokeWidth={3} paintOrder="stroke" strokeLinejoin="round" />}
      </svg>
    </Frame>
  );
};

/** A consumer tape's pause glyph (decisions 98): two bright white bars, 2.5x the first build (105 px tall at 1920x1080),
 * on a dark translucent backing with a dark outline, like a VCR's on-screen pause, top left where REC sits; no text, no
 * brand marks. */
export const PauseGlyph: React.FC = () => {
  const u = 15, h = 7 * u, w = 2 * u, gap = 2 * u, pad = 18;
  const x0 = M.x, y0 = M.y;
  const bw = 2 * w + gap;
  return (
    <Frame>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <rect x={x0 - pad} y={y0 - pad} width={bw + 2 * pad} height={h + 2 * pad} rx={10} fill="rgba(0,0,0,0.55)" />
        {[0, 1].map((i) => (
          <rect key={i} x={x0 + i * (w + gap)} y={y0} width={w} height={h} fill="#ffffff" stroke="rgba(0,0,0,0.95)" strokeWidth={6}
            paintOrder="stroke" />
        ))}
      </svg>
    </Frame>
  );
};

type Box = [number, number, number, number];

/** A camcorder-style tracking frame (decisions 100): four thin white corner brackets round a box per frame (from the
 * shot's real camera, low-passed upstream), a dark outline for legibility, on from `at` with a short fade. */
export const TrackFrame: React.FC<{src: string; at?: number}> = ({src, at = 0}) => {
  const f = useCurrentFrame();
  const d = useJson<{boxes: Box[]}>(src);
  if (!d || f < at) return null;
  const o = interpolate(f, [at, at + 6], [0, 1], clamp);
  const [x0, y0, x1, y1] = d.boxes[Math.max(0, Math.min(d.boxes.length - 1, f))];
  const L = Math.round(Math.min(x1 - x0, y1 - y0) * 0.16);
  const c = (x: number, y: number, sx: number, sy: number) => `M${x + sx * L},${y} L${x},${y} L${x},${y + sy * L}`;
  const path = [c(x0, y0, 1, 1), c(x1, y0, -1, 1), c(x0, y1, 1, -1), c(x1, y1, -1, -1)].join(' ');
  return (
    <Frame>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: o}}>
        <path d={path} fill="none" stroke="rgba(0,0,0,0.7)" strokeWidth={6} strokeLinecap="square" />
        <path d={path} fill="none" stroke={T.osd} strokeWidth={3} strokeLinecap="square" />
      </svg>
    </Frame>
  );
};

type Layer = {kind: string; from: number; frames: number; props?: Record<string, unknown>};
type SliceProps = {frames: number; layers: Layer[]};

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const KIT: Record<string, React.FC<any>> = {OpeningCard, YearStamp, SlotLine, Rec, Stat, Rotate, Counts, Banner, TapeArrow, PauseGlyph,
  LowerThird, Lyric, Caption, SourceNote, StatusPage, TrackFrame, Modal};

export const Slice: React.FC<SliceProps> = ({layers}) => (
  <AbsoluteFill>
    {layers.map((l, i) => {
      const C = KIT[l.kind];
      return <Sequence key={i} from={l.from} durationInFrames={l.frames}><C bg="none" {...(l.props ?? {})} /></Sequence>;
    })}
  </AbsoluteFill>
);

export const AnimaticRoot: React.FC = () => (
  <>
    <Composition id="AnimaticOverlay" component={Slice as React.FC<any>} durationInFrames={1} fps={FPS} width={W} height={H}
      defaultProps={{frames: 1, layers: []} as SliceProps}
      calculateMetadata={({props}) => ({durationInFrames: (props as SliceProps).frames})} />
    <Composition id="Short" component={Short as React.FC<any>} durationInFrames={1} fps={FPS} width={SHORT_W} height={SHORT_H}
      defaultProps={{frames: 1, title: '', foot: '', layout: {}, layers: [], lines: [], cards: [], counts: []} as ShortProps}
      calculateMetadata={({props}) => ({durationInFrames: (props as ShortProps).frames})} />
  </>
);
