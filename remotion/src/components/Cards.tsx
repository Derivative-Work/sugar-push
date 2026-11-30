// The opening card (S1.1) and the end card (S12.4). Jost, ivory on the dark; the end card laid out for reading in two
// pages ("Derived from", then the disclosure), its length a prop (set at M7).
// Wording: every line marked BRIEF is the brief's (main tab rev 17: "Conflict-of-interest disclosure", "Fit with the
// series", fact card), verbatim or trimmed as noted; lines marked TASK come from the lead agent's M3 brief; lines
// marked INVENTED are the kit's own and need the human's OK; PLACEHOLDER lines are filled at M6-M7.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {FPS, REPO_URL, showUrl} from '../config';
import {FLOOR} from '../Fonts';
import {HALO, T} from '../theme';
import {BgProps, clamp, Frame} from './Common';

/* ---------- S1.1: "Every glitch here is intended" + the repo link ---------- */

export type OpeningCardProps = BgProps & {text?: string; url?: string; inAt?: number; outAt?: number};

export const OpeningCard: React.FC<OpeningCardProps> = ({bg, text = 'Every glitch here is intended', url = REPO_URL, inAt = 8, outAt = 128}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [inAt, inAt + 14, outAt, outAt + 16], [0, 1, 1, 0], clamp);
  return (
    <Frame bg={bg}>
      <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
        fontFamily: FLOOR, color: T.ivory, textShadow: HALO, opacity: o}}>
        <div style={{fontSize: 68, fontWeight: 400, letterSpacing: 0.2}}>{text}</div>
        <div style={{marginTop: 30, fontSize: 32, fontWeight: 400, color: T.ivorySoft, letterSpacing: '0.03em'}}>{showUrl(url)}</div>
      </div>
    </Frame>
  );
};

/* ---------- S12.4: the end card ---------- */

export type Credit = [string, string];
export const CREDITS: Credit[] = [
  ['Influence', 'ZABA-era Glass Animals (2014). No samples, melodies, lyrics or imagery are taken.'], // BRIEF (disclosure, 4th point)
  ['Lyrics', 'Claude (Anthropic)'], // BRIEF ("Claude wrote the lyrics"), as a credit line
  ['Music', 'generated with Suno v6, post-filtered with music-deslop'], // TASK; the post-filter from decisions 7 (INVENTED wording)
  ['Instructor’s voice', 'the creator'], // TASK
  ['Partner’s whispers', 'Suno v6, in the take'], // INVENTED (planning chat: "credit the instructor and whisper voices")
  ['Callbacks', 'the hum from Nine Hundred Acres, the status page from All Systems Operational, the cloned couples from Ghost in the Machine'], // BRIEF ("Callbacks.")
  ['Numbers on screen', 'Pew Research Center, 2015 and 2019 (71 / 100, 50 / 100); The Harris Poll for INTOO, Nov 2025 (7 in 10)'], // INVENTED from fact card F1, F7 (F7 verified at M6: fielded Nov 4-6, 2025; decisions 65)
  ['Dance', 'an original simulation in Blender, built by Claude and corrected by the creator; no video, motion capture or pose tracking of real dancers'], // human interventions 47, decisions 134: draft wording
  ['Video', 'Claude Code, with Blender and Remotion'], // PLACEHOLDER (the route is chosen at M4)
  ['Human interventions', '{interventions}, each logged'], // INVENTED, after the series' end cards; the count at M7
  ['Production log', '{repo}'], // PLACEHOLDER link
  ['Licence', 'video and assets CC BY-NC-SA 4.0 · code MIT'], // decisions 2
];

export const DISCLOSURE: string[] = [
  // BRIEF, verbatim
  'Claude wrote the lyrics. Anthropic is one of the AI companies this public mood is about, and Partner 5 says so on screen.',
  // BRIEF, verbatim
  'Anthropic’s Microsoft 365 connector broke during the November outage, and Claude had its own outages in 2026.',
  // BRIEF, trimmed: the brief's "so the All Systems Operational disclosure carries over" is a note to us, not to viewers
  'The creator worked on Outlook and Word at Microsoft from 2014 to 2017. Microsoft appears in Verse 2 and the breakdown.',
  // BRIEF (rev 43, decisions 65 and human interventions 33), trimmed for the card
  'Anthropic has money ties to companies in the song: Microsoft committed up to $5 billion to it in 2025 and offers Claude in Copilot, and Google and Amazon invest in it too.',
  // PLACEHOLDER (M6): the cross-lab audit, including Microsoft Copilot, ChatGPT and Meta AI (brief rev 43)
  'Before release, [labs] audited the lyrics and captions ([date]).',
];

export type EndCardProps = BgProps & {
  /** Length in seconds (set at M7); null: the reading time below. */
  seconds?: number | null;
  credits?: Credit[];
  disclosure?: string[];
  interventions?: string;
  repoUrl?: string;
  /** Show one page only (for stills): 0 = Derived from, 1 = disclosure. */
  page?: 0 | 1;
};

const NB = ' ';
const words = (t: string) => t.split(/\s+/).filter(Boolean).length;
const fill = (v: string, p: EndCardProps) => v.replace('{interventions}', p.interventions ?? '[n]').replace('{repo}', showUrl(p.repoUrl ?? REPO_URL));
/** Reading times (All Systems Operational's end-card rule, config/end_cards_m7.json: 160 wpm prose, 260 wpm for a
 * scanned credits list, plus 2 s to find the start). */
export const readSeconds = (p: EndCardProps) => {
  const c = (p.credits ?? CREDITS).reduce((n, [k, v]) => n + words(k) + words(fill(v, p)), 2);
  const d = (p.disclosure ?? DISCLOSURE).reduce((n, t) => n + words(t), 3);
  return {credits: c / 260 * 60 + 2, disclosure: d / 160 * 60 + 2, words: [c, d]};
};
export const endCardFrames = (p: EndCardProps) => {
  const r = readSeconds(p);
  return Math.ceil((p.seconds ?? r.credits + r.disclosure + 1) * FPS);
};

const Heading: React.FC<{children: React.ReactNode}> = ({children}) => (
  <div style={{fontSize: 28, fontWeight: 600, letterSpacing: '0.24em', textTransform: 'uppercase', color: T.slot, marginBottom: 18}}>{children}</div>
);

const CreditsPage: React.FC<EndCardProps> = (p) => (
  <div style={{position: 'absolute', inset: '96px 160px', display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
    <div style={{fontSize: 64, fontWeight: 500, letterSpacing: -0.5, marginBottom: 30}}>Sugar Push</div>
    <Heading>Derived from</Heading>
    <div style={{display: 'grid', gridTemplateColumns: 'max-content 1fr', columnGap: 48, rowGap: 11, fontSize: 31, lineHeight: 1.3}}>
      {(p.credits ?? CREDITS).map(([k, v]) => (
        <React.Fragment key={k}>
          <div style={{color: T.ivorySoft, fontWeight: 400}}>{k}</div>
          <div style={{color: T.ivory, fontWeight: 450, maxWidth: 1240}}>{fill(v, p).replace(/ \/ /g, `${NB}/${NB}`).replace(/ in 10/g, `${NB}in${NB}10`)}</div>
        </React.Fragment>
      ))}
    </div>
  </div>
);

const DisclosurePage: React.FC<EndCardProps> = (p) => (
  <div style={{position: 'absolute', inset: '92px 160px', display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
    <Heading>Conflict-of-interest disclosure</Heading>
    <div style={{display: 'flex', flexDirection: 'column', gap: 34, marginTop: 22, fontSize: 46, lineHeight: 1.4, fontWeight: 400, maxWidth: 1500}}>
      {(p.disclosure ?? DISCLOSURE).map((t) => (
        <div key={t} style={{display: 'flex', gap: 30}}>
          <div style={{width: 12, height: 12, background: T.slot, marginTop: 27, flexShrink: 0}} />
          <div>{t}</div>
        </div>
      ))}
    </div>
  </div>
);

export const EndCard: React.FC<EndCardProps> = (p) => {
  const f = useCurrentFrame();
  const {durationInFrames: d} = useVideoConfig();
  const r = readSeconds(p);
  // the credits page gets its share of the length by reading time; 12-frame cross-fade between pages
  const cut = Math.round(d * r.credits / (r.credits + r.disclosure));
  const x = 12;
  const o0 = p.page === 0 ? 1 : p.page === 1 ? 0 : interpolate(f, [0, x, cut - x, cut], [0, 1, 1, 0], clamp);
  const o1 = p.page === 1 ? 1 : p.page === 0 ? 0 : interpolate(f, [cut - x, cut, d - 18, d], [0, 1, 1, 0], clamp);
  return (
    <Frame bg={T.endBg}>
      <AbsoluteFill style={{fontFamily: FLOOR, color: T.ivory}}>
        <AbsoluteFill style={{opacity: o0}}><CreditsPage {...p} /></AbsoluteFill>
        <AbsoluteFill style={{opacity: o1}}><DisclosurePage {...p} /></AbsoluteFill>
      </AbsoluteFill>
    </Frame>
  );
};
