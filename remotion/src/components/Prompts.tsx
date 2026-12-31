// The generic interruptions: a notification banner (S4.6) and a retention modal (S5.6). Made up and unlabeled: no app
// name, no time stamp, no OS chrome or frosted glass, no real app's colours; the kit's ivory card, Jost, and the slot's
// mint, so they read as the slot calling her back, not as any phone.
import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {FLOOR} from '../Fonts';
import {T} from '../theme';
import {BgProps, clamp, Frame} from './Common';

const easeOut = (k: number) => 1 - Math.pow(1 - k, 3);

/** The banner's glyph: a sugar cube in line, on a mint tile (invented; not any app's icon). */
const SugarCube: React.FC<{size: number}> = ({size}) => (
  <svg width={size} height={size} viewBox="0 0 64 64">
    <rect x={0} y={0} width={64} height={64} rx={14} fill={T.slot} />
    <g fill="none" stroke={T.ink} strokeWidth={3.2} strokeLinejoin="round">
      <path d="M32 14 L49 23.5 L49 42 L32 51.5 L15 42 L15 23.5 Z" />
      <path d="M15 23.5 L32 33 L49 23.5 M32 33 L32 51.5" />
    </g>
  </svg>
);

export type BannerProps = BgProps & {text?: string; at?: number; /** its upper edge, at 1080p */ top?: number};

/** "1 new dance request": an ivory card that drops in from the top centre and holds. */
export const Banner: React.FC<BannerProps> = ({bg, text = '1 new dance request', at = 0, top = 64}) => {
  const f = useCurrentFrame();
  const k = easeOut(interpolate(f, [at, at + 9], [0, 1], clamp));
  const y = Math.round(-170 + (top + 170) * k);
  return (
    <Frame bg={bg}>
      {f >= at && (
        <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 26, padding: '22px 44px 22px 24px', borderRadius: 14,
            background: T.card, boxShadow: '0 2px 0 rgba(0,0,0,0.18), 0 16px 40px rgba(0,0,0,0.42)', fontFamily: FLOOR,
            fontSize: 44, fontWeight: 500, color: T.ink, lineHeight: 1}}>
            <SugarCube size={68} />
            <div style={{paddingBottom: 3}}>{text}</div>
          </div>
        </div>
      )}
    </Frame>
  );
};

export type ModalProps = BgProps & {
  title?: string;
  /** INVENTED wording (the brief gives only the title): a big "Yes", a small grey "No". */
  yes?: string;
  no?: string;
  at?: number;
};

/** "Wait! Keep your old price?": a dimmed frame, a centred ivory card, the asymmetric buttons of every retention flow. */
export const Modal: React.FC<ModalProps> = ({bg, title = 'Wait! Keep your old price?', yes = 'Yes', no = 'No', at = 0}) => {
  const f = useCurrentFrame();
  const scrim = interpolate(f, [at, at + 6], [0, 0.5], clamp);
  const k = easeOut(interpolate(f, [at, at + 8], [0, 1], clamp));
  return (
    <Frame bg={bg}>
      {f >= at && (
        <>
          <div style={{position: 'absolute', inset: 0, background: `rgba(10,8,6,${scrim})`}} />
          <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{width: 900, padding: '64px 64px 44px', borderRadius: 20, background: T.card, opacity: k,
              transform: `translateY(${Math.round(20 * (1 - k))}px)`, boxShadow: '0 24px 60px rgba(0,0,0,0.45)',
              fontFamily: FLOOR, color: T.ink, textAlign: 'center'}}>
              <div style={{fontSize: 60, fontWeight: 600, lineHeight: 1.12, letterSpacing: -0.5}}>{title}</div>
              <div style={{margin: '48px auto 0', width: 360, height: 92, borderRadius: 46, background: T.slot, display: 'flex',
                alignItems: 'center', justifyContent: 'center', fontSize: 40, fontWeight: 600}}>{yes}</div>
              <div style={{marginTop: 26, fontSize: 28, fontWeight: 400, color: T.inkSoft, opacity: 0.75}}>{no}</div>
            </div>
          </div>
        </>
      )}
    </Frame>
  );
};
