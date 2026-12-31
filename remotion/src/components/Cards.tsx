// The opening card (S1.1) and the end card (S12.4). Jost, ivory on the dark; the end card laid out for reading in three
// pages: "Derived from", the disclosure, and the series' card; how long each is held is a prop (END_HOLD).
// Wording: every line marked BRIEF is the brief's (main tab rev 17: "Conflict-of-interest disclosure", "Fit with the
// series", fact card), verbatim or trimmed as noted; lines marked TASK come from the lead agent's M3 brief; lines
// marked INVENTED are the kit's own and need the human's OK; PLACEHOLDER lines are filled at M6-M7.
import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {FPS, H, REPO_URL, showUrl, W} from '../config';
import {FLOOR} from '../Fonts';
import {HALO, T} from '../theme';
import {BgProps, clamp, Frame} from './Common';
import {SlotLineSvg} from './SlotLine';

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
  ['Music and whispers', 'Suno v6, post-filtered with music-deslop'], // TASK; the whispers are in the take; one row since human interventions 159
  ['Instructor’s voice', 'the creator'], // TASK
  ['Numbers on screen', 'Pew Research Center, 2015 and 2019; The Harris Poll for INTOO, Nov 2025'], // INVENTED from fact card F1, F7 (F7 verified at M6: fielded Nov 4-6, 2025; decisions 65)
  ['Dance', 'an original simulation in Blender, built by Claude and corrected by the creator; no video, motion capture or pose tracking of real dancers'], // human interventions 47, decisions 134: draft wording
  ['Production', 'Claude (Anthropic), in Claude Code, with Blender and Remotion'], // human interventions 159: the tools and their makers by name
  ['Photographic look', 'Wan 2.2 (Alibaba), LTX-2.5 (Lightricks), FLUX.2 [dev] (Black Forest Labs), over our renders'],
  ['Bridge, clothes, hair', 'GPT-6.3 Astra (OpenAI), in Codex; the bridge’s outlines from SAM 3.1 (Meta)'],
  ['Sources and log', '{repo} (every fact: docs/sources.md)'], // the fact card's home (human interventions 158, decisions 276)
  ['License', 'video and assets CC BY-NC-SA 4.0 · code MIT'], // decisions 2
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
  // human interventions 159: the tools' makers that are in the song
  'Companies in the song made tools used here. OpenAI (Verse 3’s ads), a competitor of Anthropic, made Codex, which drew the bridge and made clothes, hair and a coat. Meta (the breakdown’s verdict) made SAM 3.1, which traced outlines for the bridge.',
  // PLACEHOLDER (M6): the cross-lab audit, including Microsoft Copilot, ChatGPT and Meta AI (brief rev 43)
  'Before release, [labs] audited the lyrics and captions ([date]).',
];

/** The series' card, as at the end of the series' other videos (human interventions 162): its name and its links. */
export const SERIES = {title: 'Derivative Work', links: ['youtube.com/@DerivativeWork', 'github.com/Derivative-Work']};

/** Seconds for the credits, the disclosure and the series' card (human interventions 162, decisions 279). The last is the
 * shortest end screen YouTube allows. */
export const END_HOLD: [number, number, number] = [8, 12, 5];

export type EndCardProps = BgProps & {
  hold?: [number, number, number];
  credits?: Credit[];
  disclosure?: string[];
  repoUrl?: string;
  /** Show one page only (for stills): 0 = Derived from, 1 = disclosure, 2 = the series' card. */
  page?: 0 | 1 | 2;
};

const NB = '\u00a0';
const fill = (v: string, p: EndCardProps) => v.replace('{repo}', showUrl(p.repoUrl ?? REPO_URL));
export const endCardFrames = (p: EndCardProps) => Math.round((p.hold ?? END_HOLD).reduce((a, b) => a + b, 0) * FPS);

const Heading: React.FC<{children: React.ReactNode}> = ({children}) => (
  <div style={{fontSize: 28, fontWeight: 600, letterSpacing: '0.24em', textTransform: 'uppercase', color: T.slot, marginBottom: 18}}>{children}</div>
);

const CreditsPage: React.FC<EndCardProps> = (p) => (
  <div style={{position: 'absolute', inset: '96px 160px', display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
    <div style={{fontSize: 64, fontWeight: 500, letterSpacing: -0.5, marginBottom: 30}}>Sugar Push</div>
    <Heading>Derived from</Heading>
    <div style={{display: 'grid', gridTemplateColumns: 'max-content 1fr', columnGap: 48, rowGap: 16, fontSize: 31, lineHeight: 1.3}}>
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
    <div style={{display: 'flex', flexDirection: 'column', gap: 24, marginTop: 12, fontSize: 38, lineHeight: 1.36, fontWeight: 400, maxWidth: 1560}}>
      {(p.disclosure ?? DISCLOSURE).map((t) => (
        <div key={t} style={{display: 'flex', gap: 30}}>
          <div style={{width: 12, height: 12, background: T.slot, marginTop: 21, flexShrink: 0}} />
          <div>{t}</div>
        </div>
      ))}
    </div>
  </div>
);

/** Above the middle, so that YouTube's end-screen elements fit under it. The slot line draws itself under the name. */
const SeriesPage: React.FC<{at: number}> = ({at}) => {
  const f = useCurrentFrame() - at;
  const k = interpolate(f, [4, 34], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  return (
    <>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}><SlotLineSvg a={[W / 2 - 470, 424]} b={[W / 2 + 470, 424]} wa={4} wb={4} k={k} id="series" /></svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: 296, textAlign: 'center'}}>
        <div style={{fontSize: 84, fontWeight: 500, lineHeight: 1, letterSpacing: '0.16em', paddingLeft: '0.16em', textTransform: 'uppercase', whiteSpace: 'nowrap'}}>{SERIES.title}</div>
        <div style={{marginTop: 88, display: 'flex', flexDirection: 'column', gap: 14, fontSize: 40, lineHeight: 1.2, color: T.ivorySoft}}>
          {SERIES.links.map((s) => <div key={s}>{s}</div>)}
        </div>
      </div>
    </>
  );
};

export const EndCard: React.FC<EndCardProps> = (p) => {
  const f = useCurrentFrame();
  const {durationInFrames: d} = useVideoConfig();
  const [a, b] = p.hold ?? END_HOLD;
  const c1 = Math.round(a * FPS), c2 = Math.round((a + b) * FPS); // where the disclosure and the series' card start
  const x = 12; // each page fades out, then the next fades in
  const o = (i: 0 | 1 | 2, from: number, to: number, out: number) => (p.page === undefined ? interpolate(f, [from, from + x, to - out, to], [0, 1, 1, 0], clamp) : Number(p.page === i));
  return (
    <Frame bg={T.endBg}>
      <AbsoluteFill style={{fontFamily: FLOOR, color: T.ivory}}>
        <AbsoluteFill style={{opacity: o(0, 0, c1, x)}}><CreditsPage {...p} /></AbsoluteFill>
        <AbsoluteFill style={{opacity: o(1, c1, c2, x)}}><DisclosurePage {...p} /></AbsoluteFill>
        <AbsoluteFill style={{opacity: o(2, c2, d, 18)}}><SeriesPage at={p.page === undefined ? c2 : -999} /></AbsoluteFill>
      </AbsoluteFill>
    </Frame>
  );
};
