import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Fonts} from '../Fonts';
import {FADE} from '../theme';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Review backgrounds: none (transparent, the default for every overlay), mid-grey, or the dark busy test plate
 * (scripts/m3_overlay_bg.py; never footage, never the reference photos). */
export type Bg = 'none' | 'grey' | 'busy' | 'black';
export type BgProps = {bg?: Bg};

/** Every composition renders inside this (after All Systems Operational's Common.tsx, 701009f): fonts first, then an
 * optional review background. */
export const Frame: React.FC<{bg?: Bg | string; children: React.ReactNode}> = ({bg = 'none', children}) => (
  <AbsoluteFill style={{background: bg === 'grey' ? '#808080' : bg === 'black' ? '#000' : bg === 'none' || bg === 'busy' ? undefined : bg}}>
    <Fonts />
    {bg === 'busy' && <Img src={staticFile('gen/busy_dark.png')} style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}} />}
    {children}
  </AbsoluteFill>
);

/** Opacity for a label: 0 before `at`, a FADE-frame ramp in, held; optionally out over FADE frames from `outAt`. */
export const useFade = (at: number, outAt?: number, fade = FADE) => {
  const f = useCurrentFrame();
  const inn = interpolate(f, [at, at + fade], [0, 1], clamp);
  const out = outAt === undefined ? 1 : interpolate(f, [outAt, outAt + fade], [1, 0], clamp);
  return f < at ? 0 : inn * out;
};

/** Fetch a JSON file from remotion/public, holding the render until it arrives. */
export function useJson<T>(src: string | undefined): T | null {
  const [data, setData] = useState<T | null>(null);
  const [handle] = useState(() => (src ? delayRender(`json ${src}`) : null));
  useEffect(() => {
    if (!src || handle === null) return;
    fetch(staticFile(src)).then((r) => r.json()).then((j) => { setData(j as T); continueRender(handle); })
      .catch((e) => { console.error(e); continueRender(handle); });
  }, [src, handle]);
  return data;
}

/** The entry of a per-frame array for frame f (nearest; holds the ends). */
export const atFrame = <T,>(arr: T[], f: number): T => arr[Math.max(0, Math.min(arr.length - 1, Math.round(f)))];
