// After All Systems Operational's remotion/src/Fonts.tsx (701009f, MIT): load the fonts, hold the render until ready.
import React, {useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';

// All SIL OFL 1.1 (remotion/public/fonts; SOURCES.md has the URL and sha256 of each).
const FACES: [string, string, string, string][] = [
  ['Jost', 'fonts/Jost-VF.ttf', '100 900', 'normal'], // the floor: counts, ROTATE, stats, lower thirds, captions, cards
  ['Jost', 'fonts/Jost-Italic-VF.ttf', '100 900', 'italic'], // the "on" in "SUGAR on 3"
  ['Inter', 'fonts/Inter-VF.ttf', '100 900', 'normal'], // the status-page callback only (as in All Systems Operational)
];

export const FLOOR = "'Jost', sans-serif";
export const UI = "'Inter', sans-serif";

export const Fonts: React.FC = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all(FACES.map(([family, file, weight, style]) => {
      const f = new FontFace(family, `url(${staticFile(file)})`, {weight, style});
      return f.load().then((loaded) => document.fonts.add(loaded));
    })).then(() => continueRender(handle)).catch((e) => { console.error(e); continueRender(handle); });
  }, [handle]);
  return null;
};
