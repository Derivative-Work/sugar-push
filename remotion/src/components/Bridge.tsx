// S10, the bridge: "the only clean frame" of the film, a flat vector world (design stills for the human, M3). A folding
// chair at the end of the slot line, one adult figure sitting out in her dance shoes, no face (a plain head, turned
// in profile, no features), the phone she answers. Drawn once in a 1920x1080 world; each shot is a viewBox on it, so
// the close-ups stay vector-sharp. Palette: the night hall reduced to two flat plums, the slot's mint, ivory.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {H, W} from '../config';
import {T} from '../theme';
import {Frame} from './Common';
import {SlotLineSvg} from './SlotLine';

const C = {
  skin: '#ece4d7', skinShade: '#d3c8b8', hair: '#2b2321', top: '#c4a09a', topShade: '#ad8a85',
  trousers: '#4d4657', trousersShade: '#433d4c', shoe: '#1b1716', shoeFar: '#141110', sole: '#8a7b6d', lace: '#efe8dc',
  metal: '#8e877d', metalDark: '#6f695f', seat: '#a1998d', foot: '#2a2624', bag: '#3e3847', bagShade: '#352f3d',
};
const GROUND = 902;
const LINE_Y = 900;
const LINE_END = 1100;

type V = [number, number];
const rot = ([x, y]: V, deg: number, [ox, oy]: V): V => {
  const r = (deg * Math.PI) / 180, c = Math.cos(r), s = Math.sin(r);
  return [ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c];
};

/** A laced dance shoe in profile, facing left; origin at the back of the heel on the floor; toe up by `toe` degrees. */
const Shoe: React.FC<{x: number; y: number; toe?: number; far?: boolean}> = ({x, y, toe = 0, far}) => {
  const body = 'M0 -12 L1 -30 C 2 -44, -2 -52, -6 -54 L -30 -57 C -42 -50, -58 -42, -76 -34 C -96 -27, -112 -24, -119 -15 C -123 -8, -120 -2, -112 0 L -60 0 C -46 -4, -34 -12, -24 -12 Z';
  const lacePts: V[] = [[-74, -33], [-64, -38], [-54, -43], [-44, -48]];
  return (
    <g transform={`translate(${x} ${y}) rotate(${toe}) scale(0.92)`}>
      <path d={body} fill={far ? C.shoeFar : C.shoe} />
      <rect x={-22} y={-12} width={22} height={12} rx={2} fill={far ? C.shoeFar : '#2a2321'} />
      {!far && (
        <>
          <path d="M -112 0 L -60 0 C -46 -4, -34 -12, -24 -12 L -24 -9 C -36 -8, -48 -1, -60 3 L -110 3 Z" fill={C.sole} />
          <path d="M -30 -57 C -42 -50, -58 -42, -76 -34" fill="none" stroke="#2e2725" strokeWidth={3} />
          {lacePts.map(([lx, ly], i) => (
            <g key={i} stroke={C.lace} strokeWidth={2.4} strokeLinecap="round">
              <line x1={lx - 4} y1={ly + 7} x2={lx + 5} y2={ly - 3} />
              <line x1={lx - 4} y1={ly - 2} x2={lx + 5} y2={ly + 7} />
            </g>
          ))}
          <g fill="none" stroke={C.lace} strokeWidth={2.4} strokeLinecap="round">
            <path d="M -40 -52 C -50 -64, -60 -58, -46 -52" />
            <path d="M -40 -52 C -28 -66, -20 -58, -36 -51" />
            <path d="M -42 -51 L -50 -40 M -40 -51 L -36 -39" />
          </g>
        </>
      )}
    </g>
  );
};

/** The folding chair, side view, facing left: the front leg runs up and back into the back post, the rear leg crosses
 * it under the seat (the classic metal folding chair), the backrest panel at the top of the post. */
const Chair: React.FC = () => (
  <g strokeLinecap="round" strokeLinejoin="round" fill="none">
    <path d="M1452 900 L1306 730" stroke={C.metalDark} strokeWidth={13} />
    <path d="M1282 900 L1430 722 L1466 548" stroke={C.metal} strokeWidth={14} />
    <rect x={1280} y={710} width={170} height={17} rx={7} fill={C.seat} stroke="none" />
    <path d="M1444 560 L1478 566 L1462 654 L1430 648 Z" fill={C.seat} stroke={C.seat} strokeWidth={8} />
    <circle cx={1372} cy={812} r={6} fill={C.metalDark} stroke="none" />
    <rect x={1268} y={895} width={28} height={9} rx={3} fill={C.foot} stroke="none" />
    <rect x={1438} y={895} width={28} height={9} rx={3} fill={C.foot} stroke="none" />
  </g>
);

/** Her dance bag, packed, on the floor behind the chair. */
const Bag: React.FC = () => (
  <g>
    <path d="M1546 852 C 1552 806, 1610 806, 1616 852" fill="none" stroke={C.bagShade} strokeWidth={9} strokeLinecap="round" />
    <rect x={1508} y={846} width={146} height={58} rx={26} fill={C.bag} />
    <path d="M1528 860 L1634 860" stroke={C.bagShade} strokeWidth={4} strokeLinecap="round" />
  </g>
);

export type BridgePose = {
  /** The phone: none, lit on her lap (ringing), or at her ear (answered). */
  phone?: 'none' | 'lap' | 'ear';
  /** Toe lift of the near foot, degrees (the tap). */
  toe?: number;
  /** S10.2: her hands tremble slightly (px). */
  tremble?: number;
};

/** The figure: adult proportions, perched on the front of the seat and leaning in towards the slot, in profile; flat
 * shapes, no features. */
const Figure: React.FC<BridgePose & {f: number}> = ({phone = 'none', toe = 0, tremble = 0, f}) => {
  const j: V = tremble ? [Math.sin(f * 2.3) * tremble, Math.cos(f * 3.1) * tremble] : [0, 0];
  const heel: V = [1214, GROUND];
  const ankle = rot([1194, 852], toe, heel);
  const knee: V = [1178, 702];
  const hip: V = [1352, 698];
  const shoulder: V = [1310, 506];
  const head: V = [1290, 418];
  const ear = phone === 'ear';
  const elbow: V = ear ? [1236, 524] : [1262, 622];
  const hand: V = ear ? [1300, 436] : [1172 + j[0], 650 + j[1]];
  return (
    <g strokeLinecap="round" strokeLinejoin="round">
      {/* far leg, a shade darker, just behind */}
      <line x1={hip[0] + 10} y1={hip[1] + 2} x2={knee[0] + 4} y2={knee[1] + 2} stroke={C.trousersShade} strokeWidth={66} />
      <line x1={knee[0] + 4} y1={knee[1] + 2} x2={1166} y2={850} stroke={C.trousersShade} strokeWidth={46} strokeLinecap="butt" />
      <Shoe x={1186} y={GROUND - 4} far />
      {/* torso: back, shoulders, chest, waist */}
      <path d={`M ${hip[0] + 44} ${hip[1] + 22} C ${hip[0] + 46} ${hip[1] - 70}, ${shoulder[0] + 46} ${shoulder[1] + 60}, ${shoulder[0] + 34} ${shoulder[1] - 6}
               C ${shoulder[0] + 20} ${shoulder[1] - 22}, ${shoulder[0] - 22} ${shoulder[1] - 22}, ${shoulder[0] - 34} ${shoulder[1] - 4}
               C ${shoulder[0] - 44} ${shoulder[1] + 50}, ${hip[0] - 66} ${hip[1] - 100}, ${hip[0] - 40} ${hip[1] + 22} Z`} fill={C.top} />
      {/* near leg */}
      <line x1={hip[0]} y1={hip[1]} x2={knee[0]} y2={knee[1]} stroke={C.trousers} strokeWidth={72} />
      <line x1={knee[0]} y1={knee[1]} x2={ankle[0]} y2={ankle[1] - 2} stroke={C.trousers} strokeWidth={50} strokeLinecap="butt" />
      <circle cx={knee[0]} cy={knee[1]} r={36} fill={C.trousers} />
      <Shoe x={heel[0]} y={heel[1]} toe={toe} />
      {/* neck, head (tipped slightly down), hair in a low bun; no features */}
      <path d={`M ${head[0] - 4} ${head[1] + 30} L ${shoulder[0] + 4} ${shoulder[1] - 14}`} stroke={C.skinShade} strokeWidth={30} />
      <ellipse cx={head[0]} cy={head[1]} rx={40} ry={48} fill={C.skin} transform={`rotate(-10 ${head[0]} ${head[1]})`} />
      <path d={`M ${head[0] - 38} ${head[1] - 24} C ${head[0] - 26} ${head[1] - 60}, ${head[0] + 36} ${head[1] - 66}, ${head[0] + 44} ${head[1] - 12}
               C ${head[0] + 48} ${head[1] + 18}, ${head[0] + 36} ${head[1] + 40}, ${head[0] + 18} ${head[1] + 46}
               C ${head[0] + 22} ${head[1] + 8}, ${head[0] + 2} ${head[1] - 26}, ${head[0] - 38} ${head[1] - 24} Z`} fill={C.hair} />
      <circle cx={head[0] + 44} cy={head[1] + 30} r={22} fill={C.hair} />
      {/* the near arm: elbow on the knee, hands loosely together (or the phone at her ear) */}
      <line x1={shoulder[0]} y1={shoulder[1] + 4} x2={elbow[0]} y2={elbow[1]} stroke={C.topShade} strokeWidth={40} />
      <line x1={elbow[0]} y1={elbow[1]} x2={hand[0]} y2={hand[1]} stroke={C.topShade} strokeWidth={32} />
      <circle cx={hand[0]} cy={hand[1]} r={19} fill={ear ? C.skinShade : C.skin} />
      {phone === 'ear' && (
        <g transform={`translate(${hand[0] - 6} ${hand[1] - 22}) rotate(-12)`}>
          <rect x={-13} y={-30} width={26} height={54} rx={6} fill="#121012" />
          <rect x={-10} y={-26} width={4} height={46} rx={2} fill={T.slot} opacity={0.9} />
        </g>
      )}
    </g>
  );
};

/** The phone on her lap, lit and ringing (two arcs that pulse). */
const LapPhone: React.FC<{f: number}> = ({f}) => {
  const ring = Math.floor(f / 8) % 2 === 0;
  return (
    <g transform="translate(1306 668)">
      <rect x={-30} y={-10} width={60} height={20} rx={6} fill="#121012" transform="rotate(-2)" />
      <rect x={-26} y={-8} width={52} height={5} rx={2} fill={T.slot} transform="rotate(-2)" />
      <g fill="none" stroke={T.slot} strokeWidth={4} strokeLinecap="round" opacity={ring ? 1 : 0.45}>
        <path d="M -24 -30 C -10 -44, 10 -44, 24 -30" />
        <path d="M -42 -46 C -16 -70, 16 -70, 42 -46" />
      </g>
    </g>
  );
};

export type BridgeProps = BridgePose & {
  /** wide: S10.1-S10.3; shoes: S10.4-S10.5 (a viewBox on the same drawing). */
  view?: 'wide' | 'shoes';
  /** S10.1's first beat: the chair alone at the end of the slot, before she sits. */
  empty?: boolean;
  /** S10.5: toe-up per frame from the taps (frames); overrides toe. */
  taps?: number[];
};

const VIEWS = {wide: [0, 0, W, H], shoes: [1022, 742, 360, 202.5]};

export const tapAngle = (f: number, taps: number[], lift = 8, max = 16) => {
  for (const t of taps) if (f >= t - lift && f < t) return max * Math.sin((Math.PI / 2) * (f - (t - lift)) / lift);
  return 0;
};

export const Bridge: React.FC<BridgeProps> = ({view = 'wide', empty, phone = 'none', toe = 0, tremble = 0, taps}) => {
  const f = useCurrentFrame();
  const vb = VIEWS[view];
  const toeNow = taps ? tapAngle(f, taps) : toe;
  return (
    <Frame bg={T.bridgeWall}>
      <svg width={W} height={H} viewBox={vb.join(' ')} style={{position: 'absolute', inset: 0}}>
        <rect x={-200} y={-200} width={W + 400} height={690 + 200} fill={T.bridgeWall} />
        <rect x={-200} y={690} width={W + 400} height={H - 690 + 200} fill={T.bridgeFloor} />
        <rect x={-200} y={688} width={W + 400} height={4} fill={T.bridgeFloorLine} />
        {[738, 796, 868, 960].map((y) => <rect key={y} x={-200} y={y} width={W + 400} height={2} fill="#2e2835" />)}
        <SlotLineSvg a={[-60, LINE_Y]} b={[LINE_END, LINE_Y]} wa={5} wb={5} id={`bridge-${view}`} />
        <Bag />
        <Chair />
        {!empty && <Figure phone={phone} toe={toeNow} tremble={tremble} f={f} />}
        {!empty && phone === 'lap' && <LapPhone f={f} />}
      </svg>
    </Frame>
  );
};
