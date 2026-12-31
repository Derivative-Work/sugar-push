// A Short's frame (human interventions 166; config/shorts.json), 1080 x 1920, after the series' earlier ones: title, a hole
// for the picture with the film's own in-picture layers over it (at the picture's size), the sung line, the band for facts or
// counts, the foot line. The picture, and a dim, soft copy of it behind everything,
// are laid under it by scripts/shorts.py.
import React from 'react';
import {AbsoluteFill, interpolate, Sequence, useCurrentFrame} from 'remotion';
import {H, Token, W} from '../config';
import {clamp} from '../components/Common';
import {FLOOR, Fonts} from '../Fonts';
import {HALO, T} from '../theme';
import {Slice} from './Root';

export const SHORT_W = 1080, SHORT_H = 1920;
const PIC = Math.round((SHORT_W * H) / W);

type Card = {from: number; to: number; kind?: string; text?: string; note?: string; source?: string};
type Line = {from: number; to: number; text: string; whisper: boolean};
export type ShortProps = {frames: number; title: string; foot: string; layout: Record<string, number>; layers: any[]; lines: Line[]; cards: Card[]; counts: {from: number; frames: number; tokens: Token[]}[]};

const colon = (t: string): [string, string] => { const i = t.indexOf(':'); return i < 0 ? ['', t] : [t.slice(0, i + 1), t.slice(i + 1)]; };

/** A fact in the band: the caption large, what it leaves out under it, whose figure it is last. */
const Fact: React.FC<{c: Card; o: number}> = ({c, o}) => {
  const stat = c.kind === 'Stat';
  const [a, b] = stat ? [c.text!.split(' ')[0], ' ' + c.text!.split(' ').slice(1).join(' ')] : colon(c.text ?? '');
  const note = c.kind === 'LowerThird' ? c.note : c.note?.replace(/\n/g, ' '); // (there each line is a sentence of its own)
  const alone = !c.text;
  return (
    <div style={{opacity: o, maxWidth: 960, textAlign: 'center', textWrap: 'balance'} as React.CSSProperties}>
      {c.kind === 'LowerThird' && <div style={{width: 84, height: 6, background: T.slot, margin: '0 auto 26px'}} />}
      {c.text && <div style={{fontSize: stat ? 120 : 62, lineHeight: 1.16}}><span style={{fontWeight: 600}}>{a}</span><span style={{fontWeight: stat || c.kind === 'LowerThird' ? 300 : 400}}>{b}</span></div>}
      {note && <div style={{whiteSpace: 'pre-line', fontSize: alone ? 54 : 44, lineHeight: 1.24, marginTop: c.text ? 20 : 0}}>{note}</div>}
      {c.source && <div style={{fontSize: 38, lineHeight: 1.24, marginTop: 16, color: T.ivorySoft}}>{c.source}</div>}
    </div>
  );
};

/** The count being danced, as large as the band takes. */
const Count: React.FC<{tokens: Token[]}> = ({tokens}) => {
  const f = useCurrentFrame();
  const t = [...tokens].reverse().find((x) => f >= x.at);
  if (!t) return null;
  const m = t.text.match(/^([A-Z]+) on (\d)$/);
  return (
    <div style={{fontSize: m ? 190 : 300, lineHeight: 1, fontWeight: 600, display: 'flex', alignItems: 'baseline', whiteSpace: 'nowrap', fontFeatureSettings: '"tnum"'}}>
      {m ? <><span style={{letterSpacing: '0.05em'}}>{m[1]}</span><span style={{fontStyle: 'italic', fontWeight: 400, fontSize: 84, margin: '0 26px 0 18px'}}>on</span><span>{m[2]}</span></> : t.text}
    </div>
  );
};

export const Short: React.FC<ShortProps> = ({title, foot, layout: Y, layers, lines, cards, counts}) => {
  const f = useCurrentFrame();
  const l = lines.find((x) => f >= x.from && f <= x.to);
  const band: React.CSSProperties = {position: 'absolute', left: 0, top: Y.band_y, width: SHORT_W, height: Y.band_h, display: 'flex', alignItems: 'center', justifyContent: 'center'};
  return (
    <AbsoluteFill style={{fontFamily: FLOOR, color: T.ivory}}>
      <Fonts />
      <div style={{position: 'absolute', left: 0, top: Y.title_y, width: SHORT_W, textAlign: 'center', fontSize: Y.title_px, lineHeight: 1, fontWeight: 500, whiteSpace: 'nowrap'}}>{title}</div>
      <div style={{position: 'absolute', left: 0, top: Y.pic_y, width: SHORT_W, height: PIC, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0', transform: `scale(${SHORT_W / W})`}}><Slice frames={1} layers={layers} /></div>
      </div>
      {l && <div style={{position: 'absolute', left: 40, right: 40, top: Y.lyric_y, textAlign: 'center', fontSize: Y.lyric_px, lineHeight: 1.1, fontWeight: 500, fontStyle: l.whisper ? 'italic' : 'normal', textShadow: HALO, textWrap: 'balance',
        opacity: interpolate(f, [l.from - 1, l.from + 3, l.to - 3, l.to + 1], [0, 1, 1, 0], clamp)} as React.CSSProperties}>{l.text}</div>}
      {cards.filter((c) => f >= c.from && f <= c.to).map((c, i) => <div key={i} style={band}><Fact c={c} o={interpolate(f, [c.from - 1, c.from + 5, c.to - 5, c.to + 1], [0, 1, 1, 0], clamp)} /></div>)}
      {counts.map((c, i) => <Sequence key={i} from={c.from} durationInFrames={c.frames} layout="none"><div style={band}><Count tokens={c.tokens} /></div></Sequence>)}
      <div style={{position: 'absolute', left: 0, top: Y.foot_y, width: SHORT_W, textAlign: 'center', fontSize: Y.foot_px, lineHeight: 1, color: T.ivorySoft, whiteSpace: 'nowrap'}}>{foot}</div>
    </AbsoluteFill>
  );
};
