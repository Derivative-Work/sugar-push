// What the camcorder says: the year stamp (bottom right, where a camcorder burns its date) and REC (top left, where
// its viewfinder shows it). Both in the dot-matrix face, hard-edged, on whole pixels.
import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {atFrame, BgProps, clamp, Frame, useJson} from './Common';
import {H, W} from '../config';
import {M, T} from '../theme';
import {PixelText, pixelHeight, pixelWidth} from './PixelFont';

export type YearTick = {at: number; year: number};
export type YearStampProps = BgProps & {
  /** The year shown, or the ticks of a roll (each year from its frame on). */
  year?: number;
  ticks?: YearTick[];
  /** Cell size in px (8: digits 56 px tall). */
  u?: number;
};

/** The year counter as a camcorder date stamp: just the year, no date or time (the clock is a motif, never captioned). */
export const YearStamp: React.FC<YearStampProps> = ({bg, year = 2015, ticks, u = 8}) => {
  const f = useCurrentFrame();
  const y = ticks ? [...ticks].reverse().find((t) => f >= t.at)?.year ?? ticks[0].year : year;
  const s = String(y);
  return (
    <Frame bg={bg}>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <PixelText text={s} x={W - M.x - pixelWidth(s, u)} y={H - M.y - pixelHeight(u)} u={u} o={2} color={T.osd} />
      </svg>
    </Frame>
  );
};

export type RecProps = BgProps & {
  /** Cell size in px (6: REC 42 px tall). */
  u?: number;
  /** Blink period in frames (0: steady, the default: the camera never stops). */
  blink?: number;
  /** Tracking: one [x, y] per frame (image px), inline or from a JSON file in remotion/public ({points: [...]}). */
  track?: [number, number][];
  trackSrc?: string;
  /** Frame the indicator leaves its corner for the tracked point; it eases over `glide` frames. */
  trackFrom?: number;
  glide?: number;
  /** Where the indicator sits relative to the tracked point (its dot's centre). */
  offset?: [number, number];
};

/** REC: a camcorder red dot and the word, top left; with a track, it leaves the corner and follows her. */
export const Rec: React.FC<RecProps> = ({bg, u = 6, blink = 0, track, trackSrc, trackFrom = 0, glide = 12, offset = [70, -70]}) => {
  const f = useCurrentFrame();
  const file = useJson<{points: [number, number][]}>(trackSrc);
  const pts = track ?? file?.points;
  const h = pixelHeight(u);
  const r = h / 2;
  // the dot's centre: the corner, or the tracked point plus offset, eased from one to the other
  const corner: [number, number] = [M.x + r, M.y + r];
  let cx = corner[0], cy = corner[1];
  if (pts && pts.length) {
    const p = atFrame(pts, f);
    const k = interpolate(f, [trackFrom, trackFrom + glide], [0, 1], clamp);
    const e = k * k * (3 - 2 * k);
    cx = corner[0] + (p[0] + offset[0] - corner[0]) * e;
    cy = corner[1] + (p[1] + offset[1] - corner[1]) * e;
  }
  const on = blink ? (f % blink) < blink * 0.6 : true;
  const x0 = Math.round(cx - r), y0 = Math.round(cy - r);
  return (
    <Frame bg={bg}>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        {on && <circle cx={x0 + r} cy={y0 + r} r={r} fill={T.rec} stroke="rgba(0,0,0,0.92)" strokeWidth={4} paintOrder="stroke" />}
        <PixelText text="REC" x={x0 + h + 3 * u} y={y0} u={u} o={2} color={T.osd} />
      </svg>
    </Frame>
  );
};
