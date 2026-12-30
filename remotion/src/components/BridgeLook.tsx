// S10, the bridge as it goes into the video (production log 255): the M3 kit's flat vector world (Bridge.tsx: same palette, same
// chair, same slot line), redrawn so that every shot has its own framing and reads on a phone: she sits down on "sat", her hands
// tremble close up, she picks up the phone, her laced shoes, the taps, and (S10.6) her hands go still where the photographed hand
// comes in. The only clean section: hard shapes, no texture, no blur but the slot's glow, the frame itself never moves.
import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {H, W} from '../config';
import {T} from '../theme';
import {Frame} from './Common';
import {SlotLineSvg} from './SlotLine';
import {tapAngle} from './Bridge';
import {Caption, Counts} from './Floor';

const C = {
  skin: '#ece0cf', skinShade: '#d6c5b0', skinLine: '#b9a48d', hair: '#2f2422', hairLight: '#43332f', top: '#c4a09a', topShade: '#ab8782', topLine: '#94726d',
  trousers: '#544c60', trousersShade: '#423b4c', trousersLine: '#39333f', shoe: '#1d1918', shoeFar: '#131010', shoeLight: '#352e2b', sole: '#a08e7b', heel: '#2c2523', lace: '#efe8dc', sock: '#d9cfbf',
  metal: '#8e877d', metalDark: '#6a645b', seat: '#a59d90', foot: '#2a2624', bag: '#3e3847', bagShade: '#332d3b', phone: '#121012',
};
const GROUND = 902, LINE_Y = 900, LINE_END = 1100;
type V = [number, number];
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const mix = (a: V, b: V, t: number): V => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
const rot = ([x, y]: V, deg: number, [ox, oy]: V): V => {
  const r = (deg * Math.PI) / 180, c = Math.cos(r), s = Math.sin(r);
  return [ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c];
};
/** the joint between a and b for two lengths; side +1 or -1 */
const joint = (a: V, b: V, l1: number, l2: number, side: number): V => {
  const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.min(Math.hypot(dx, dy), l1 + l2 - 0.01);
  const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), D = Math.hypot(dx, dy) || 1;
  const ux = dx / D, uy = dy / D;
  return [a[0] + ux * x - uy * h * side, a[1] + uy * x + ux * h * side];
};
/** a tapered limb: two circles and their tangents */
const limb = (a: V, ra: number, b: V, rb: number) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, t = Math.atan2(dy, dx), k = Math.acos(Math.max(-1, Math.min(1, (ra - rb) / d)));
  const p = (c: V, r: number, q: number) => `${(c[0] + r * Math.cos(q)).toFixed(2)} ${(c[1] + r * Math.sin(q)).toFixed(2)}`;
  return `M ${p(a, ra, t + k)} A ${ra} ${ra} 0 ${k > Math.PI / 2 ? 0 : 1} 1 ${p(a, ra, t - k)} L ${p(b, rb, t - k)} A ${rb} ${rb} 0 ${k > Math.PI / 2 ? 1 : 0} 1 ${p(b, rb, t + k)} Z`;
};

/** the lower leg of the trousers: round at the knee, cut straight at the hem */
const shin = (k: V, r: number, a: V, w: number) => {
  const d = Math.hypot(a[0] - k[0], a[1] - k[1]) || 1, u: V = [(a[0] - k[0]) / d, (a[1] - k[1]) / d], n: V = [-u[1], u[0]];
  const p = (c: V, s: number) => `${(c[0] + n[0] * s).toFixed(2)} ${(c[1] + n[1] * s).toFixed(2)}`;
  return `M ${p(k, r)} A ${r} ${r} 0 0 1 ${p(k, -r)} L ${p(a, -w)} L ${p(a, w)} Z M ${p([k[0], k[1]], 0)} m ${-r} 0 a ${r} ${r} 0 1 0 ${2 * r} 0 a ${r} ${r} 0 1 0 ${-2 * r} 0`;
};

/** A laced dance shoe in profile, facing left; origin at the back of the heel on the floor. */
const Shoe: React.FC<{at: V; toe?: number; far?: boolean}> = ({at, toe = 0, far}) => {
  const up = (u: number): V => [-77 + 38 * u, -36 - 27 * u + 7 * u * (1 - u)], lo = (u: number): V => [-68 + 33 * u, -27 - 25 * u + 5 * u * (1 - u)];
  const eye = [0.02, 0.3, 0.58, 0.86];
  return (
    <g transform={`translate(${at[0]} ${at[1]}) rotate(${toe}) scale(0.92)`} strokeLinecap="round" strokeLinejoin="round">
      <path d="M -4 -58 L -36 -62 L -34 -86 L -6 -86 Z" fill={far ? '#b3a898' : C.sock} />
      <path d="M 1 -11 C 4 -28, 1 -46, -2 -62 C -12 -57, -25 -58, -37 -66 C -46 -57, -60 -46, -78 -37 C -98 -30, -118 -28, -127 -17 C -131 -10, -128 -4, -120 -4 L -58 -4 C -44 -5, -34 -11, -24 -11 Z" fill={far ? C.shoeFar : C.shoe} />
      <path d="M 0 0 L -23 0 L -25 -11 L 1 -11 Z" fill={far ? C.shoeFar : C.heel} />
      {!far && (
        <>
          <path d="M -126 -5 L -58 -5 C -44 -6, -34 -12, -24 -12 L -24 -8 C -34 -7, -45 0, -58 0 L -118 0 C -123 0, -126 -2, -126 -5 Z" fill={C.sole} />
          <path d="M -37 -66 C -46 -57, -60 -46, -78 -37 L -70 -27 C -56 -33, -42 -43, -33 -53 Z" fill={C.shoeLight} />
          <path d="M -78 -37 C -74 -27, -76 -16, -84 -6" fill="none" stroke={C.shoeLight} strokeWidth={2} />
          <path d="M -3 -50 C -10 -46, -20 -46, -28 -50" fill="none" stroke={C.shoeLight} strokeWidth={2} />
          {eye.slice(0, 3).map((u, i) => { const v = eye[i + 1], [a, b, c, d] = [up(u), lo(v), lo(u), up(v)]; return (
            <g key={i} stroke={C.lace} strokeWidth={2.6}><line x1={c[0]} y1={c[1]} x2={d[0]} y2={d[1]} /><line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} /></g>); })}
          <g fill="none" stroke={C.lace} strokeWidth={2.6}>
            <path d="M -38 -57 C -54 -72, -62 -60, -42 -55" />
            <path d="M -38 -57 C -28 -74, -17 -64, -35 -54" />
            <path d="M -40 -55 C -45 -46, -50 -42, -53 -38 M -38 -55 C -35 -47, -31 -43, -29 -40" />
          </g>
        </>
      )}
    </g>
  );
};

const Chair: React.FC = () => (
  <g strokeLinecap="round" strokeLinejoin="round" fill="none">
    <path d="M1454 898 L1312 722" stroke={C.metalDark} strokeWidth={11} />
    <path d="M1284 898 L1432 722 L1468 546" stroke={C.metal} strokeWidth={13} />
    <rect x={1284} y={712} width={168} height={15} rx={7} fill={C.seat} stroke="none" />
    <path d="M1446 556 L1480 563 L1464 652 L1431 645 Z" fill={C.seat} stroke={C.seat} strokeWidth={8} />
    <circle cx={1373} cy={795} r={6} fill={C.foot} stroke="none" />
    <rect x={1270} y={893} width={28} height={10} rx={3} fill={C.foot} stroke="none" />
    <rect x={1441} y={893} width={28} height={10} rx={3} fill={C.foot} stroke="none" />
  </g>
);

/** Her dance bag, packed, behind the chair. */
const Bag: React.FC = () => (
  <g fill="none" strokeLinecap="round" strokeLinejoin="round">
    <path d="M1562 852 C 1566 800, 1632 800, 1636 852" stroke={C.bagShade} strokeWidth={8} />
    <path d="M1518 902 C 1508 880, 1512 850, 1532 846 L 1666 846 C 1686 850, 1690 880, 1680 902 Z" fill={C.bag} />
    <path d="M1532 860 L1666 860" stroke={C.bagShade} strokeWidth={4} />
    <path d="M1562 866 L1558 902 M1636 866 L1640 902" stroke={C.bagShade} strokeWidth={7} />
  </g>
);

/** Two hands loosely holding each other, in profile; origin between them, about 80 wide; the near one over the far one. */
const Hands: React.FC<{at: V; turn: number; j: V; k: V}> = ({at, turn, j, k}) => {
  const finger = (x: number, y: number, a: number, b: number, l1: number, l2: number, w: number) => {
    const p: V = [x, y], q: V = [x + l1 * Math.cos(a), y + l1 * Math.sin(a)], r: V = [q[0] + l2 * Math.cos(b), q[1] + l2 * Math.sin(b)];
    return `M ${p[0]} ${p[1]} L ${q[0].toFixed(1)} ${q[1].toFixed(1)} L ${r[0].toFixed(1)} ${r[1].toFixed(1)}|${w}`;
  };
  const F = [finger(-20, -13, 2.75, 1.75, 19, 16, 10.5), finger(-17, -4, 2.72, 1.72, 21, 17, 10.5), finger(-13, 5, 2.68, 1.7, 20, 15, 10), finger(-8, 13, 2.62, 1.66, 17, 12, 9)];
  return (
    <g transform={`translate(${at[0]} ${at[1]}) rotate(${turn})`} strokeLinecap="round" strokeLinejoin="round" fill="none">
      <g transform={`translate(${k[0]} ${k[1]})`}>
        <path d="M 26 -18 C 8 -27, -14 -27, -31 -20 C -44 -14, -52 -2, -54 10 C -55 17, -48 20, -43 15 C -38 24, -24 24, -8 22 L 24 10 Z" fill={C.skinShade} />
        <path d="M -43 15 C -42 7, -39 0, -34 -5" stroke={C.skinLine} strokeWidth={1.8} />
      </g>
      <g transform={`translate(${j[0]} ${j[1]})`}>
        <path d="M 46 -11 C 30 -19, 6 -27, -18 -20 C -28 -14, -26 4, -14 18 C 0 25, 24 19, 46 12 Z" fill={C.skin} />
        {F.map((s, i) => { const [d, w] = s.split('|'); return (
          <g key={i}><path d={d} stroke={C.skinLine} strokeWidth={Number(w) + 1.8} /><path d={d} stroke={C.skin} strokeWidth={Number(w)} /></g>); })}
        <path d="M 10 -15 C -3 -23, -15 -27, -29 -23" stroke={C.skinLine} strokeWidth={13.4} />
        <path d="M 10 -15 C -3 -23, -15 -27, -29 -23" stroke={C.skin} strokeWidth={11.6} />
        <path d="M 12 -13 C 18 -8, 20 -2, 18 4" stroke={C.skinShade} strokeWidth={2} />
      </g>
    </g>
  );
};

export type LookPose = {
  /** 0 standing in front of the chair, 1 seated */
  sit?: number;
  /** the phone's way from her lap (0) to her ear (1); null: no phone */
  phone?: number | null;
  ringing?: boolean;
  toe?: number;
  tremble?: number;
  breath?: number;
};

const Figure: React.FC<LookPose & {f: number}> = ({sit = 1, phone = null, ringing, toe = 0, tremble = 0, breath = 0, f}) => {
  const s = sit;
  const heel: V = [1218, GROUND], ankle = rot([1200, 838], toe, heel), farAnkle: V = [1180, 836];
  const hip: V = [interpolate(s, [0, 1], [1216, 1354]), interpolate(s, [0, 0.5, 1], [520, 588, 694])];
  const lean = interpolate(s, [0, 0.45, 1], [2, 34, 13]) * (Math.PI / 180);
  const sh: V = [hip[0] - 194 * Math.sin(lean), hip[1] - 194 * Math.cos(lean) - breath];
  const nod = interpolate(s, [0, 0.5, 1], [2, 14, 9]) - (phone ?? 0) * 3;
  const head: V = [sh[0] - 80 * Math.sin(lean * 0.9) - 8, sh[1] - 78 * Math.cos(lean * 0.9)];
  const knee = joint(hip, ankle, 172, 158, 1), farKnee = joint([hip[0] + 6, hip[1] + 2], farAnkle, 172, 160, 1);
  const j = (a: number, b: number, c: number): V => [tremble * (0.65 * Math.sin(f * a) + 0.35 * Math.sin(f * 4.4 + c)), tremble * (0.65 * Math.cos(f * b) + 0.35 * Math.sin(f * 3.7 + c))];
  const p = phone ?? 0;
  let lap: V = mix([1172, 536], [1186, 634], s);
  { const o: V = [sh[0] + 2, sh[1] + 10], d = Math.hypot(lap[0] + 40 - o[0], lap[1] - o[1]); if (d > 220) lap = [o[0] + ((lap[0] + 40 - o[0]) * 220) / d - 40, o[1] + ((lap[1] - o[1]) * 220) / d]; }
  const turn = interpolate(s, [0, 1], [-50, -6]), wristRest: V = rot([lap[0] + 34, lap[1] + 4], turn, [lap[0] - 6, lap[1] + 4]);
  // the call: her hand from her thigh to the phone (0 to 0.3), up past her chest to her ear (0.3 to 1)
  const g = Math.min(1, p / 0.3), u = Math.max(0, (p - 0.3) / 0.7), start: V = [1304, 646], grab: V = [1284, 636], end: V = [head[0] - 8, head[1] + 68], via: V = [1216, 566];
  const wrist: V = phone === null ? wristRest : u === 0 ? mix(start, grab, g)
    : [(1 - u) * (1 - u) * grab[0] + 2 * u * (1 - u) * via[0] + u * u * end[0], (1 - u) * (1 - u) * grab[1] + 2 * u * (1 - u) * via[1] + u * u * end[1]];
  const w1 = j(2.1, 2.7, 0.4), w2 = j(1.8, 2.3, 2.1);
  const elbow: V = phone === null ? joint([sh[0] + 2, sh[1] + 10], wrist, 122, 104, -1) : mix(joint([sh[0] + 2, sh[1] + 10], mix(start, grab, g), 122, 104, -1), [sh[0] - 76, sh[1] + 80], u);
  const farElbow = joint([sh[0] - 8, sh[1] + 14], [lap[0] + 26, lap[1] - 6], 122, 104, -1);
  const oneHand = phone !== null;
  const hx = head[0], hy = head[1];
  return (
    <g strokeLinecap="round" strokeLinejoin="round">
      {/* far arm and far leg, a shade darker */}
      <path d={limb([sh[0] - 8, sh[1] + 14], 21, farElbow, 17)} fill={C.topLine} />
      <path d={limb(farElbow, 17, [lap[0] + 26 + w2[0] * 0.6, lap[1] - 6 + w2[1] * 0.6], 12)} fill={C.topLine} />
      <Shoe at={[1190, GROUND - 3]} far />
      <path d={limb([hip[0] + 6, hip[1] + 2], 38, farKnee, 30)} fill={C.trousersShade} />
      <path d={shin(farKnee, 30, farAnkle, 23)} fill={C.trousersShade} />
      {/* neck */}
      <path d={limb([sh[0] - 2, sh[1] - 4], 19, [hx + 8, hy + 26], 16)} fill={C.skinShade} />
      {/* torso */}
      {(() => { const P = (x: number, y: number): string => { const q = rot([hip[0] + x, hip[1] + y], -(lean * 180) / Math.PI, hip); return `${q[0].toFixed(1)} ${(q[1] - (y < -120 ? breath : 0)).toFixed(1)}`; }; return (
        <path d={`M ${P(30, 24)} C ${P(44, 22)}, ${P(47, 8)}, ${P(45, -14)} C ${P(42, -60)}, ${P(36, -96)}, ${P(42, -140)} C ${P(44, -178)}, ${P(30, -204)}, ${P(8, -212)} C ${P(-8, -216)}, ${P(-24, -208)}, ${P(-32, -188)} C ${P(-44, -160)}, ${P(-52, -128)}, ${P(-46, -104)} C ${P(-38, -72)}, ${P(-42, -30)}, ${P(-44, 4)} C ${P(-45, 18)}, ${P(-36, 24)}, ${P(-26, 24)} Z`} fill={C.top} />); })()}
      {/* near leg */}
      <Shoe at={heel} toe={toe} />
      <path d={limb([hip[0], hip[1] + 2], 41, knee, 32)} fill={C.trousers} />
      <path d={shin(knee, 32, ankle, 24)} fill={C.trousers} />
      <path d={`M ${hip[0] - 30} ${hip[1] - 28} C ${hip[0] - 34} ${hip[1] - 16}, ${hip[0] - 40} ${hip[1] - 6}, ${hip[0] - 50} ${hip[1]}`} stroke={C.trousersLine} strokeWidth={3} fill="none" opacity={s} />
      {/* head: a profile, no more than its outline, a lowered lid and an ear; hair up in a low knot */}
      <g transform={`rotate(${-nod} ${hx} ${hy})`}>
        <circle cx={hx + 50} cy={hy + 22} r={23} fill={C.hair} />
        <path d={`M ${hx - 28} ${hy - 40} C ${hx - 38} ${hy - 28}, ${hx - 40} ${hy - 16}, ${hx - 38} ${hy - 6} L ${hx - 50} ${hy + 13} C ${hx - 51} ${hy + 17}, ${hx - 46} ${hy + 18}, ${hx - 42} ${hy + 18}
                 L ${hx - 45} ${hy + 25} L ${hx - 41} ${hy + 29} L ${hx - 43} ${hy + 34} C ${hx - 41} ${hy + 40}, ${hx - 42} ${hy + 50}, ${hx - 30} ${hy + 52} C ${hx - 14} ${hy + 52}, ${hx + 4} ${hy + 44}, ${hx + 12} ${hy + 34}
                 L ${hx + 30} ${hy + 30} L ${hx + 34} ${hy - 40} Z`} fill={C.skin} />
        <path d={`M ${hx - 34} ${hy - 32} C ${hx - 22} ${hy - 62}, ${hx + 38} ${hy - 66}, ${hx + 50} ${hy - 14} C ${hx + 54} ${hy + 14}, ${hx + 42} ${hy + 40}, ${hx + 24} ${hy + 44}
                 C ${hx + 22} ${hy + 34}, ${hx + 14} ${hy + 26}, ${hx + 6} ${hy + 22} C ${hx + 8} ${hy + 4}, ${hx - 4} ${hy - 20}, ${hx - 34} ${hy - 32} Z`} fill={C.hair} />
        <path d={`M ${hx - 20} ${hy - 40} C ${hx + 6} ${hy - 42}, ${hx + 28} ${hy - 20}, ${hx + 40} ${hy + 14}`} stroke={C.hairLight} strokeWidth={3} fill="none" />
        <path d={`M ${hx + 4} ${hy + 2} C ${hx + 14} ${hy - 6}, ${hx + 20} ${hy + 6}, ${hx + 12} ${hy + 16} C ${hx + 8} ${hy + 20}, ${hx + 4} ${hy + 16}, ${hx + 4} ${hy + 2} Z`} fill={C.skinShade} />
        <path d={`M ${hx - 32} ${hy + 3} C ${hx - 27} ${hy + 7}, ${hx - 21} ${hy + 7}, ${hx - 17} ${hy + 4}`} stroke={C.hair} strokeWidth={3} fill="none" />
        <path d={`M ${hx - 35} ${hy - 12} C ${hx - 28} ${hy - 16}, ${hx - 20} ${hy - 15}, ${hx - 14} ${hy - 11}`} stroke={C.hairLight} strokeWidth={3} fill="none" />
      </g>
      {/* the phone on her thigh, ringing */}
      {oneHand && u === 0 && (
        <g transform="translate(1238 641)">
          <rect x={-31} y={-7} width={62} height={13} rx={5} fill={C.phone} />
          <rect x={-26} y={-7} width={52} height={4} rx={2} fill={T.slot} />
          {ringing && (
            <g fill="none" stroke={T.slot} strokeWidth={4.5} opacity={Math.floor(f / 6) % 2 === 0 ? 1 : 0.35}>
              <path d="M -20 -24 C -8 -35, 8 -35, 20 -24" />
              <path d="M -36 -38 C -14 -58, 14 -58, 36 -38" />
            </g>
          )}
        </g>
      )}
      {/* the near arm */}
      {oneHand
        ? <path d="M 1218 622 C 1202 612, 1180 613, 1164 624 C 1148 634, 1140 650, 1144 660 C 1148 666, 1156 662, 1160 654 L 1214 644 Z" fill={C.skinShade} />
        : null}
      <path d={limb([sh[0] + 2, sh[1] + 10], 25, [elbow[0] + w1[0] * 0.2, elbow[1] + w1[1] * 0.2], 19)} fill={C.topShade} />
      <path d={limb([elbow[0] + w1[0] * 0.2, elbow[1] + w1[1] * 0.2], 19, [wrist[0] + w1[0], wrist[1] + w1[1]], 13.5)} fill={C.topShade} />
      {!oneHand && <Hands at={[lap[0] - 6, lap[1] + 4]} turn={turn} j={w1} k={w2} />}
      {oneHand && (() => {
        const a = (Math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0]) * 180) / Math.PI;
        // seen from outside: the back of the phone against her cheek, her fingers across it
        const F = (i: number) => `M ${18 + i * 1.5} ${10 - i * 8.5} L ${40 - i * 1.5} ${13 - i * 10}`;
        return u > 0 ? (
          <g transform={`translate(${wrist[0]} ${wrist[1]}) rotate(${a + 10 * u})`} fill="none">
            <g transform={`translate(38 ${-10 * u - 4}) rotate(${70 - 62 * u})`}><rect x={-32} y={-13} width={64} height={26} rx={6} fill={C.phone} /><rect x={-28} y={9} width={54} height={3} rx={1.5} fill={T.slot} /></g>
            <path d="M -8 -12 C 4 -18, 18 -20, 28 -16 C 32 -4, 30 10, 22 16 C 10 18, 0 14, -8 12 Z" fill={C.skin} />
            {[0, 1, 2, 3].map((i) => <g key={i}><path d={F(i)} stroke={C.skinLine} strokeWidth={10.4} /><path d={F(i)} stroke={C.skin} strokeWidth={8.8} /></g>)}
          </g>
        ) : (
          <g transform={`translate(${wrist[0]} ${wrist[1]}) rotate(${a})`}>
            <path d="M -8 -12 C 6 -17, 22 -16, 34 -9 C 44 -4, 50 4, 48 9 C 44 14, 30 13, 18 13 L -8 12 Z" fill={C.skin} />
            <path d="M 20 3 L 44 8" stroke={C.skinLine} strokeWidth={1.8} fill="none" />
          </g>);
      })()}
    </g>
  );
};

/** the shots' frames on the world (x, y, width; 16:9) */
export const LOOK_VIEWS: Record<string, [number, number, number]> = {
  'S10.1': [330, 152, 1400], 'S10.2': [1000, 508, 400], 'S10.3': [884, 330, 720], 'S10.4': [962, 716, 404], 'S10.5': [1030, 746, 340], 'S10.6': [768, 494, 560],
};

export type BridgeLookProps = {shot: string; sitAt?: number; answerAt?: number; taps?: number[]; caption?: string; captionAt?: number;
  tokens?: React.ComponentProps<typeof Counts>['tokens']};

export const BridgeLook: React.FC<BridgeLookProps> = ({shot, sitAt, answerAt, taps, caption, captionAt = 0, tokens}) => {
  const f = useCurrentFrame();
  const [x, y, w] = LOOK_VIEWS[shot], h = (w * H) / W;
  const sit = sitAt === undefined ? 1 : interpolate(f, [sitAt - 14, sitAt + 5], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const phone = answerAt === undefined ? null : interpolate(f, [answerAt - 13, answerAt + 5], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const breath = 2.2 * Math.sin((f / 30) * 2 * Math.PI * 0.42);
  return (
    <Frame bg={T.bridgeWall}>
      <svg width={W} height={H} viewBox={`${x} ${y} ${w} ${h}`} style={{position: 'absolute', inset: 0}}>
        <rect x={-200} y={-200} width={W + 400} height={890} fill={T.bridgeWall} />
        <rect x={-200} y={690} width={W + 400} height={H - 490} fill={T.bridgeFloor} />
        <rect x={-200} y={688} width={W + 400} height={3} fill={T.bridgeFloorLine} />
        {[738, 796, 868, 960].map((v) => <rect key={v} x={-200} y={v} width={W + 400} height={2} fill="#2e2835" />)}
        <SlotLineSvg a={[-60, LINE_Y]} b={[LINE_END, LINE_Y]} wa={5} wb={5} id={`look-${shot.replace('.', '-')}`} />
        <Bag />
        <Chair />
        <Figure f={f} sit={sit} phone={phone} ringing={answerAt !== undefined && f < answerAt - 6} toe={taps ? tapAngle(f, taps) : 0}
          tremble={shot === 'S10.2' ? 1.1 : shot === 'S10.6' ? 1.0 * interpolate(f, [6, 30], [1, 0], clamp) : 0} breath={shot === 'S10.6' ? 0 : breath} />
      </svg>
      {caption && <Caption text={caption} at={captionAt} position="top" />}
      {tokens && <Counts tokens={tokens} position="top" />}
    </Frame>
  );
};
