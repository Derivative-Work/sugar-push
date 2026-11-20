// S5.2's door sign, "Cover +$3/mo": a felt letter board in an oak frame on an easel by the door (the social's own sign,
// the kind every 2010s event had). One drawing, two uses: the flat texture for the Blender set
// (assets/gen/tex/door_sign.png, 1600x1200) and an overlay pinned onto the sign in the footage by its four corners.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {FLOOR} from '../Fonts';
import {BgProps, Frame, useFade} from './Common';

export const SIGN_W = 1600;
export const SIGN_H = 1200;
const FRAME = 74;
const GROOVE = 30;

/** The sign face at SIGN_W x SIGN_H. lettersOnly: the letters on transparent felt (to lay over a generated board). */
export const SignFace: React.FC<{lines?: string[]; lettersOnly?: boolean}> = ({lines = ['Cover', '+$3/mo'], lettersOnly}) => {
  const felt = {x: FRAME, y: FRAME, w: SIGN_W - 2 * FRAME, h: SIGN_H - 2 * FRAME};
  const grooves = Array.from({length: Math.floor(felt.h / GROOVE)}, (_, i) => felt.y + 14 + i * GROOVE);
  return (
    <div style={{position: 'relative', width: SIGN_W, height: SIGN_H}}>
      {!lettersOnly && (
        <svg width={SIGN_W} height={SIGN_H} style={{position: 'absolute', inset: 0}}>
          <defs>
            <linearGradient id="oak" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0" stopColor="#c89b66" /><stop offset="0.5" stopColor="#b5854f" /><stop offset="1" stopColor="#a07343" />
            </linearGradient>
          </defs>
          <rect x={0} y={0} width={SIGN_W} height={SIGN_H} fill="url(#oak)" />
          {/* the frame's grain: a few long, faint strokes (drawn, deterministic) */}
          {[18, 31, 47, 58].map((y, i) => (
            <g key={i} stroke="rgba(90,58,28,0.28)" strokeWidth={2} fill="none">
              <path d={`M0 ${y} C 400 ${y - 6}, 1000 ${y + 7}, ${SIGN_W} ${y - 2}`} />
              <path d={`M0 ${SIGN_H - y} C 500 ${SIGN_H - y + 5}, 1100 ${SIGN_H - y - 6}, ${SIGN_W} ${SIGN_H - y + 2}`} />
              <path d={`M${y} 0 C ${y + 5} 400, ${y - 6} 800, ${y + 2} ${SIGN_H}`} />
              <path d={`M${SIGN_W - y} 0 C ${SIGN_W - y - 4} 300, ${SIGN_W - y + 6} 900, ${SIGN_W - y} ${SIGN_H}`} />
            </g>
          ))}
          <rect x={felt.x - 6} y={felt.y - 6} width={felt.w + 12} height={felt.h + 12} fill="#6e4b28" />
          <rect x={felt.x} y={felt.y} width={felt.w} height={felt.h} fill="#161514" />
          {grooves.map((y) => <rect key={y} x={felt.x} y={y} width={felt.w} height={3} fill="#232120" shapeRendering="crispEdges" />)}
        </svg>
      )}
      <div style={{position: 'absolute', left: felt.x, top: felt.y, width: felt.w, height: felt.h, display: 'flex', flexDirection: 'column',
        alignItems: 'center', justifyContent: 'center', gap: 40, fontFamily: FLOOR, color: '#f1ede4', lineHeight: 1,
        textShadow: '0 3px 0 rgba(0,0,0,0.55)'}}>
        <div style={{fontSize: 230, fontWeight: 500, letterSpacing: '0.04em'}}>{lines[0]}</div>
        <div style={{fontSize: 300, fontWeight: 600, letterSpacing: '0.02em', fontFeatureSettings: '"tnum"'}}>{lines[1]}</div>
      </div>
    </div>
  );
};

/** The flat texture (opaque, SIGN_W x SIGN_H). */
export const DoorSignTexture: React.FC = () => (
  <Frame><SignFace /></Frame>
);

type Pt = [number, number];
/** CSS matrix3d taking a w x h element onto the quad tl, tr, br, bl (image px): the standard square-to-quad homography. */
export const pinMatrix = (w: number, h: number, [p0, p1, p2, p3]: [Pt, Pt, Pt, Pt]) => {
  const [x0, y0] = p0, [x1, y1] = p1, [x2, y2] = p2, [x3, y3] = p3;
  const dx1 = x1 - x2, dx2 = x3 - x2, dx3 = x0 - x1 + x2 - x3;
  const dy1 = y1 - y2, dy2 = y3 - y2, dy3 = y0 - y1 + y2 - y3;
  const den = dx1 * dy2 - dx2 * dy1;
  const g = (dx3 * dy2 - dx2 * dy3) / den;
  const hh = (dx1 * dy3 - dx3 * dy1) / den;
  const a = x1 - x0 + g * x1, b = x3 - x0 + hh * x3, c = x0;
  const d = y1 - y0 + g * y1, e = y3 - y0 + hh * y3, f = y0;
  const m = [a / w, d / w, 0, g / w, b / h, e / h, 0, hh / h, 0, 0, 1, 0, c, f, 0, 1];
  return `matrix3d(${m.map((v) => +v.toFixed(9)).join(',')})`;
};

export type DoorSignOverlayProps = BgProps & {
  /** The sign's corners in the shot (tl, tr, br, bl), fixed or one quad per frame; MADE UP for review until the
   * Blender camera exports the sign's corners. */
  quad?: [Pt, Pt, Pt, Pt];
  quads?: [Pt, Pt, Pt, Pt][];
  lettersOnly?: boolean;
  at?: number;
};

export const DEMO_QUAD: [Pt, Pt, Pt, Pt] = [[1150, 250], [1660, 296], [1648, 668], [1140, 642]];

export const DoorSignOverlay: React.FC<DoorSignOverlayProps> = ({bg, quad = DEMO_QUAD, quads, lettersOnly, at = 0}) => {
  const f = useCurrentFrame();
  const o = useFade(at, undefined, 4);
  const q = quads ? quads[Math.max(0, Math.min(quads.length - 1, f))] : quad;
  return (
    <Frame bg={bg}>
      <div style={{position: 'absolute', left: 0, top: 0, width: SIGN_W, height: SIGN_H, transformOrigin: '0 0',
        transform: pinMatrix(SIGN_W, SIGN_H, q), opacity: o}}>
        <SignFace lettersOnly={lettersOnly} />
      </div>
    </Frame>
  );
};
