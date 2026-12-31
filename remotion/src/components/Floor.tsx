// What is said on the floor, in Jost: the counts, ROTATE, the stat lines, the lower thirds and the captions. Ivory with
// the kit's halo, no boxes. Counts sit lower left with the lower thirds and captions (one type column, never at the same
// time); stats top right; ROTATE alone in the centre; the final "Rotate." lower left, clear of the freeze's couple
// (decisions 241).
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {Pip, Token} from '../config';
import {FLOOR} from '../Fonts';
import {FADE, HALO, HALO_BIG, M, T} from '../theme';
import {BgProps, Frame, useFade} from './Common';

/* ---------- counts ---------- */

/** One count token, typeset: "SUGAR on 3" as the move in tracked caps, a small italic "on", the numeral; "5&6" with a
 * light ampersand. The text is the token's, verbatim. */
const CountText: React.FC<{text: string; size: number}> = ({text, size}) => {
  const m = text.match(/^([A-Z]+) on (\d)$/);
  const num: React.CSSProperties = {fontWeight: 500, fontFeatureSettings: '"tnum"'};
  if (m) {
    return (
      <>
        <span style={{fontWeight: 600, letterSpacing: '0.06em'}}>{m[1]}</span>
        <span style={{fontStyle: 'italic', fontWeight: 400, fontSize: size * 0.42, margin: `0 ${size * 0.12}px 0 ${size * 0.08}px`}}>on</span>
        <span style={num}>{m[2]}</span>
      </>
    );
  }
  return (
    <>
      {[...text].map((c, i) => c === '&'
        ? <span key={i} style={{fontWeight: 300, fontSize: size * 0.78, margin: `0 ${size * 0.03}px`}}>&amp;</span>
        : <span key={i} style={num}>{c}</span>)}
    </>
  );
};

export type CountsProps = BgProps & {
  /** Each token from its frame until the next (one at a time, a hard cut on the sung word). */
  tokens: Token[];
  /** S11: the dancers' 8-count as pips under the token, one lit per beat (the count speeds up). */
  pips?: Pip[];
  size?: number;
  /** 'top': top left instead of lower left (the bridge, where the slot line runs along the bottom). */
  position?: 'bottom' | 'top';
};

export const PIP_Y = 1080 - M.y - 18;
/** The foot of the lower-left labels: above the sung line's row (human interventions 164). */
const LABEL_Y = M.y + 74;

export const Counts: React.FC<CountsProps> = ({bg, tokens, pips, size = 150, position = 'bottom'}) => {
  const f = useCurrentFrame();
  const cur = [...tokens].reverse().find((t) => f >= t.at);
  const beat = pips ? [...pips].reverse().find((p) => f >= p.at) : undefined;
  return (
    <Frame bg={bg}>
      {cur && (
        <div style={{position: 'absolute', left: M.x, ...(position === 'top' ? {top: M.y - 20} : {bottom: M.y + 44}), fontFamily: FLOOR, fontSize: size, lineHeight: 1,
          color: T.ivory, textShadow: HALO_BIG, display: 'flex', alignItems: 'baseline', whiteSpace: 'nowrap'}}>
          <CountText text={cur.text} size={size} />
        </div>
      )}
      {pips && beat && (
        <div style={{position: 'absolute', left: M.x + 6, top: PIP_Y, display: 'flex', gap: 14}}>
          {Array.from({length: 8}, (_, i) => (
            <div key={i} style={{width: 18, height: 18, background: i + 1 <= beat.count ? T.ivory : T.ivoryFaint,
              boxShadow: '0 0 0 1px rgba(10,8,6,0.35), 0 0 10px rgba(10,8,6,0.5)'}} />
          ))}
        </div>
      )}
    </Frame>
  );
};

/* ---------- ROTATE and the final "Rotate." ---------- */

export type RotateProps = BgProps & {
  text?: string;
  /** The instructor's call (tracked caps) or the final, quiet "Rotate." on the freeze. */
  variant?: 'call' | 'final';
  at?: number;
  /** Frames held after `at` before it fades (default: to the end of the composition). */
  hold?: number;
  /** 'lowerLeft': on the left margin, its baseline level with the year stamp's foot (S12.3, decisions 241). */
  place?: 'center' | 'lowerLeft';
};

/** Jost at line height 1: the baseline's height above the line box's bottom, in em (measured on a still). */
const JOST_FOOT = 0.152;

export const Rotate: React.FC<RotateProps> = ({bg, text, variant = 'call', at = 0, hold, place = 'center'}) => {
  const call = variant === 'call';
  const o = useFade(at, hold === undefined ? undefined : at + hold, call ? 3 : 10);
  const size = call ? 128 : 104;
  const track = call ? 0.32 : 0.01;
  const box: React.CSSProperties = place === 'lowerLeft'
    ? {position: 'absolute', left: M.x, bottom: M.y - JOST_FOOT * size, opacity: o}
    : {position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: o};
  return (
    <Frame bg={bg}>
      <div style={box}>
        <div style={{fontFamily: FLOOR, fontSize: size, fontWeight: call ? 500 : 400, letterSpacing: `${track}em`,
          paddingLeft: `${track}em`, color: T.ivory, textShadow: HALO_BIG, lineHeight: 1}}>
          {text ?? (call ? 'ROTATE' : 'Rotate.')}
        </div>
      </div>
    </Frame>
  );
};

/* ---------- stat lines: small, factual, unexplained ---------- */

export type StatProps = BgProps & {text: string; at?: number; note?: string; source?: string; shade?: number};

/** What a number counts or what a caption leaves out, and whose figure it is: small, under the text (human interventions 158). */
const Note: React.FC<{note?: string; source?: string; right?: boolean}> = ({note, source, right}) => (
  <div style={{marginTop: 14, whiteSpace: note?.includes('\n') ? 'pre' : undefined, fontSize: 36, lineHeight: 1.25, fontWeight: 400, letterSpacing: '0.01em', textAlign: right ? 'right' : 'left'}}>
    {right ? <>{note && <div>{note}</div>}{source && <div style={{color: T.ivorySoft}}>{source}</div>}</>
      : <>{note}{note && source && <span style={{color: T.ivorySoft}}>{' · '}</span>}{source && <span style={{color: T.ivorySoft}}>{source}</span>}</>}
  </div>
);

/** A small line alone: under a caption that is part of the picture (the drawn bridge's), or lower left, for what a lyric refers to. */
export const SourceNote: React.FC<BgProps & {note?: string; source?: string; at?: number; x?: number; y?: number}> = ({bg, note, source, at = 0, x = M.x, y}) => {
  const o = useFade(at);
  return (
    <Frame bg={bg}>
      <div style={{position: 'absolute', left: x, ...(y === undefined ? {bottom: LABEL_Y} : {top: y - 14}), fontFamily: FLOOR, color: T.ivory, textShadow: HALO, opacity: o}}><Note note={note} source={source} /></div>
    </Frame>
  );
};

/** The sung line, burned in: centred at the foot of the picture, between the labels' column and the year (human interventions 164). A whisper is
 * the partner's, so it is set in italics. The fades are the edit's (scripts/m5/look_edit.py). */
export const Lyric: React.FC<BgProps & {text: string; whisper?: boolean}> = ({bg, text, whisper}) => (
  <Frame bg={bg}>
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 58, textAlign: 'center', fontFamily: FLOOR, fontSize: 54, lineHeight: 1, fontWeight: 500, letterSpacing: '0.005em',
      fontStyle: whisper ? 'italic' : 'normal', color: T.ivory, textShadow: '0 2px 2px rgba(10,8,6,0.75), 0 0 5px rgba(10,8,6,0.8), 0 0 14px rgba(10,8,6,0.7), 0 0 40px rgba(10,8,6,0.65)', whiteSpace: 'nowrap'}}>{text}</div>
  </Frame>
);

/** "71 / 100", "50 / 100", "7 in 10": the first number set heavier, the rest lighter; top right. */
/** shade: a soft dark patch behind the text, where lights run through it (S7.3). */
export const Stat: React.FC<StatProps> = ({bg, text, at = 0, note, source, shade}) => {
  const o = useFade(at);
  const [head, ...rest] = text.split(' ');
  return (
    <Frame bg={bg}>
      {shade && <div style={{position: 'absolute', right: M.x - 70, top: M.y - 60, width: 700, height: 290, borderRadius: 120, background: '#0a0806', opacity: o * shade, filter: 'blur(45px)'}} />}
      <div style={{position: 'absolute', right: M.x, top: M.y - 8, fontFamily: FLOOR, fontSize: 64, lineHeight: 1, color: T.ivory,
        textShadow: HALO, opacity: o, fontFeatureSettings: '"tnum"', whiteSpace: 'nowrap', textAlign: 'right'}}>
        <span style={{fontWeight: 600}}>{head}</span>
        <span style={{fontWeight: 300}}> {rest.join(' ')}</span>
        {(note || source) && <Note note={note} source={source} right />}
      </div>
    </Frame>
  );
};

/* ---------- lower thirds and captions ---------- */

const splitColon = (text: string): [string, string] => {
  const i = text.indexOf(':');
  return i < 0 ? ['', text] : [text.slice(0, i + 1), text.slice(i + 1)];
};

export type LabelProps = BgProps & {text: string; at?: number; position?: 'bottom' | 'top'};

/** A partner named by grievance: "Partner 3:" light, the grievance heavier, a short mint rule above. Lower left. */
export const LowerThird: React.FC<LabelProps & {note?: string; source?: string}> = ({bg, text, at = 0, note, source}) => {
  const f = useCurrentFrame();
  const o = useFade(at);
  const [label, rest] = splitColon(text);
  const rule = Math.round(Math.min(1, Math.max(0, (f - at) / FADE)) * 64);
  return (
    <Frame bg={bg}>
      <div style={{position: 'absolute', left: M.x, bottom: LABEL_Y, fontFamily: FLOOR, color: T.ivory}}>
        <div style={{width: rule, height: 5, background: T.slot, marginBottom: 22, boxShadow: '0 0 12px rgba(10,8,6,0.5)'}} />
        <div style={{fontSize: 64, lineHeight: 1.1, textShadow: HALO, opacity: o, whiteSpace: 'nowrap'}}>
          <span style={{fontWeight: 300}}>{label}</span>
          <span style={{fontWeight: 600}}>{rest}</span>
          {(note || source) && <Note note={note} source={source} />}
        </div>
      </div>
    </Frame>
  );
};

/** A factual caption: the date or subject before the colon heavier, the claim after; wraps at maxWidth. Lower left. */
export const Caption: React.FC<LabelProps & {maxWidth?: number; note?: string; source?: string}> = ({bg, text, at = 0, maxWidth = 1420, position = 'bottom', note, source}) => {
  const o = useFade(at);
  const [label, rest] = splitColon(text);
  return (
    <Frame bg={bg}>
      <div style={{position: 'absolute', left: M.x, ...(position === 'top' ? {top: M.y} : {bottom: LABEL_Y}), maxWidth, fontFamily: FLOOR, fontSize: 50, lineHeight: 1.22,
        color: T.ivory, textShadow: HALO, opacity: o, textWrap: 'balance'} as React.CSSProperties}>
        <span style={{fontWeight: 600}}>{label}</span>
        <span style={{fontWeight: 400}}>{rest}</span>
        {(note || source) && <Note note={note} source={source} />}
      </div>
    </Frame>
  );
};
