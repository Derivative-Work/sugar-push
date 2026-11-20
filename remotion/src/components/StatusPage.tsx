// S9.6, the callback: the DJ laptop's green status page. Adapted from All Systems Operational's
// remotion/src/components/StatusPage.tsx (commit 701009f, MIT): that project's own made-up, unlabeled page (no company
// name, logo or real layout; generic service names; every row stamped with the same stale time), kept as it was so the
// callback reads, in its all-green state only. Its status colours and Inter are that project's too.
import React from 'react';
import {UI} from '../Fonts';
import {T} from '../theme';
import {BgProps, Frame} from './Common';

export const SERVICES = ['Mail', 'Calendar', 'Chat', 'Meetings', 'Files', 'Sign-in', 'Assistant'];
export const BANNER = 'All systems operational';
const OPERATIONAL = 'Operational';
/** All Systems Operational's stale stamp (its config.ts STAMP): a page that can't load can't update. */
export const STAMP = 'Last updated: Thu 11:15 a.m.';

const INK = '#1f2a2e', INK_SOFT = '#56636a';

const Check: React.FC<{size: number; c?: string}> = ({size, c = '#fff'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><circle cx={12} cy={12} r={11} fill="none" stroke={c} strokeWidth={2} />
    <path d="M7 12.5 L10.5 16 L17 8.5" fill="none" stroke={c} strokeWidth={2.4} strokeLinecap="round" strokeLinejoin="round" /></svg>
);

const Pill: React.FC = () => (
  <div style={{display: 'flex', alignItems: 'center', gap: 14, padding: '10px 22px', borderRadius: 999, background: T.okSoft,
    color: T.ok, fontSize: 26, fontWeight: 600}}>
    <div style={{width: 16, height: 16, borderRadius: '50%', background: T.ok, boxShadow: `0 0 10px ${T.ok}`}} />
    {OPERATIONAL}
  </div>
);

/** The page at 1920 wide; `tall` (1920x1200, a 16:10 laptop screen for the Blender booth) adds room below. */
export const StatusPage: React.FC<BgProps & {banner?: string}> = ({banner = BANNER}) => (
  <Frame bg="#eef0ec">
    <div style={{position: 'absolute', inset: 0, fontFamily: UI, color: INK}}>
      <div style={{height: 92, background: '#fff', borderBottom: '1px solid #dfe2dc', display: 'flex', alignItems: 'center', padding: '0 120px', gap: 22}}>
        <svg width={42} height={42} viewBox="0 0 42 42"><circle cx={21} cy={21} r={17} fill="none" stroke={INK} strokeWidth={5} /><circle cx={21} cy={21} r={6} fill={INK} /></svg>
        <div style={{fontSize: 36, fontWeight: 700}}>Service status</div>
      </div>
      <div style={{width: 1500, margin: '36px auto 0'}}>
        <div style={{background: T.ok, color: '#fff', borderRadius: 18, padding: '26px 40px', display: 'flex', alignItems: 'center', gap: 24,
          fontSize: 46, fontWeight: 700}}><Check size={54} />{banner}</div>
        <div style={{marginTop: 26, background: '#fff', borderRadius: 18, border: '1px solid #dfe2dc', overflow: 'hidden'}}>
          {SERVICES.map((name, i) => (
            <div key={name} style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '13px 40px',
              borderTop: i ? '1px solid #eceee9' : 'none'}}>
              <div>
                <div style={{fontSize: 32, fontWeight: 600}}>{name}</div>
                <div style={{fontSize: 21, color: INK_SOFT, marginTop: 2}}>{STAMP}</div>
              </div>
              <Pill />
            </div>
          ))}
        </div>
      </div>
    </div>
  </Frame>
);
