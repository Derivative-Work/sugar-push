// Sugar Push's overlay kit (M3). Every composition is 1920x1080 at 30 fps unless it is a texture; overlays are
// transparent (bg 'none'; pass {"bg":"grey"} or {"bg":"busy"} to review over a plate). Lengths and cue frames come from
// timing/shot_times.json and remotion/src/data/overlay_cues.json (scripts/m3_overlay_cues.py), never typed by hand.
import React from 'react';
import {AbsoluteFill, Composition, Sequence} from 'remotion';
import {CUES, FPS, H, mark, shotFrames, spanFrames, W} from './config';
import {Bg, Frame} from './components/Common';
import {Rec, YearStamp} from './components/Camcorder';
import {Caption, Counts, LowerThird, Rotate, Stat} from './components/Floor';
import {Banner, Modal} from './components/Prompts';
import {StatusPage} from './components/StatusPage';
import {DoorSignOverlay, DoorSignTexture, SIGN_H, SIGN_W} from './components/DoorSign';
import {EndCard, endCardFrames, EndCardProps, OpeningCard} from './components/Cards';
import {SlotLine} from './components/SlotLine';
import {Bridge} from './components/Bridge';
import {BridgeLook} from './components/BridgeLook';

const full = {fps: FPS, width: W, height: H};
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Any = React.FC<any>;
/** One composition per shot: id "<Piece>-<shot>", the shot's exact length. */
const shot = (piece: string, id: string, C: Any, props: Record<string, unknown> = {}) => (
  <Composition key={`${piece}-${id}`} id={`${piece}-${id.replace('.', '-')}`} component={C} durationInFrames={shotFrames(id)} {...full}
    defaultProps={{bg: 'none', ...props}} />
);

const counts = (id: string) => ({tokens: CUES.counts[id].tokens, pips: CUES.counts[id].pips});
const R = CUES.year.roll;

/* ---------- previews (MP4s over the busy plate; audio muxed by scripts/m3_remotion.sh) ---------- */
const ChorusCounts: React.FC<{bg?: Bg; shots: string[]}> = ({bg = 'busy', shots}) => {
  let from = 0;
  return (
    <Frame bg={bg}>
      {shots.map((s) => {
        const el = <Sequence key={s} from={from} durationInFrames={shotFrames(s)}><Counts {...counts(s)} /></Sequence>;
        from += shotFrames(s);
        return el;
      })}
      <YearStamp year={2015} />
    </Frame>
  );
};
const YearRollPreview: React.FC<{bg?: Bg}> = ({bg = 'busy'}) => (
  <Frame bg={bg}>
    <YearStamp ticks={R.ticks} />
    <Sequence durationInFrames={shotFrames('S5.1')}><Stat text="50 / 100" at={mark('S5.1')} /></Sequence>
    <Sequence from={shotFrames('S5.1')}><DoorSignOverlay at={mark('S5.2')} /></Sequence>
  </Frame>
);

/* ---------- the bridge, with the kit's overlays where the cut list puts them ---------- */
const BridgeShot: React.FC<{sitAt?: number; answerAt?: number; caption?: string; captionAt?: number; view?: 'wide' | 'shoes';
  tremble?: number; taps?: boolean}> = ({sitAt, answerAt, caption, captionAt = 0, view = 'wide', tremble, taps}) => {
  const tapFrames = CUES.counts['S10.5'].tokens.map((t) => t.at);
  return (
    <AbsoluteFill>
      {sitAt !== undefined && (
        <>
          <Sequence durationInFrames={sitAt}><Bridge empty /></Sequence>
          <Sequence from={sitAt}><Bridge /></Sequence>
        </>
      )}
      {sitAt === undefined && (answerAt === undefined
        ? <Bridge view={view} tremble={tremble} taps={taps ? tapFrames : undefined} />
        : (
          <>
            <Sequence durationInFrames={answerAt}><Bridge phone="lap" /></Sequence>
            <Sequence from={answerAt}><Bridge phone="ear" /></Sequence>
          </>
        ))}
      {caption && <Caption text={caption} at={captionAt} position="top" />}
      {taps && <Counts tokens={CUES.counts['S10.5'].tokens} position="top" />}
    </AbsoluteFill>
  );
};

export const Root: React.FC = () => (
  <>
    {/* 1. the year counter: a camcorder date stamp */}
    {shot('YearStamp', 'S1.2', YearStamp, {year: 2015})}
    <Composition id="YearStamp-roll-S5-1-S5-2" component={YearStamp as Any} durationInFrames={R.frames} {...full}
      defaultProps={{bg: 'none', ticks: R.ticks}} />
    {shot('YearStamp', 'S6.1', YearStamp, {year: 2025})}
    {shot('YearStamp', 'S7.1', YearStamp, {year: 2026})}

    {/* 2. counts, on the sung words; S11 with the beat pips; the bridge's foot taps */}
    {['S4.1', 'S4.2', 'S4.3', 'S6.3', 'S6.4', 'S6.5', 'S11.1', 'S11.2', 'S11.3', 'S10.5'].map((s) => shot('Counts', s, Counts, counts(s)))}

    {/* 3. ROTATE on the instructor's call; the final "Rotate." on the freeze */}
    {shot('Rotate', 'S3.1', Rotate, {at: mark('S3.1'), hold: 54})}
    {shot('Rotate', 'S6.1', Rotate, {at: mark('S6.1'), hold: 54})}
    {shot('Rotate', 'S12.3', Rotate, {variant: 'final', at: mark('S12.3'), place: 'lowerLeft'})}

    {/* 4. stat lines */}
    {shot('Stat', 'S2.4', Stat, {text: '71 / 100', at: mark('S2.4')})}
    {shot('Stat', 'S5.1', Stat, {text: '50 / 100', at: mark('S5.1')})}
    {shot('Stat', 'S7.3', Stat, {text: '7 in 10', at: mark('S7.3')})}

    {/* 5. lower thirds */}
    {shot('LowerThird', 'S7.1', LowerThird, {text: 'Partner 3: sponsored', at: mark('S7.1')})}
    {shot('LowerThird', 'S7.3', LowerThird, {text: 'Partner 4: efficiency', at: mark('S7.3')})}
    {shot('LowerThird', 'S8.3', LowerThird, {text: 'Partner 5: the one writing this song', at: mark('S8.3')})}

    {/* 6. the banner and the retention modal */}
    {shot('Banner', 'S4.6', Banner, {at: mark('S4.6')})}
    {shot('Modal', 'S5.6', Modal, {at: mark('S5.6', 0)})}

    {/* 7. REC: in the corner (S1.4), and tracking her (S2.2, a made-up path until Blender exports hers) */}
    {shot('Rec', 'S1.4', Rec, {})}
    {shot('Rec', 'S2.2', Rec, {trackSrc: 'data/rec_demo_S2.2.json', trackFrom: mark('S2.2')})}

    {/* 8. captions */}
    {shot('Caption', 'S9.1', Caption, {text: 'Mar 2026: first social media addiction verdict', at: mark('S9.1')})}
    {shot('Caption', 'S9.3', Caption, {text: 'Nov 3: data center measures', at: mark('S9.3')})}
    {shot('Caption', 'S10.3', Caption, {text: 'Sitting out: France’s civil service, off US meeting apps by 2027', at: mark('S10.3'), position: 'top'})}

    {/* 9. the status page: full frame, and the 16:10 laptop-screen texture for the Blender booth */}
    {shot('StatusPage', 'S9.6', StatusPage, {})}
    <Composition id="StatusScreen-texture" component={StatusPage as Any} durationInFrames={1} fps={FPS} width={1920} height={1200} defaultProps={{}} />

    {/* 10. the door sign: the Blender texture and the pinned overlay */}
    <Composition id="DoorSign-texture" component={DoorSignTexture} durationInFrames={1} fps={FPS} width={SIGN_W} height={SIGN_H} />
    {shot('DoorSign', 'S5.2', DoorSignOverlay, {at: mark('S5.2')})}

    {/* 11-12. the cards */}
    {shot('OpeningCard', 'S1.1', OpeningCard, {})}
    <Composition id="EndCard-S12-4" component={EndCard as Any} durationInFrames={endCardFrames({})} {...full}
      defaultProps={{seconds: null, interventions: '[n]'} as EndCardProps}
      calculateMetadata={({props}) => ({durationInFrames: endCardFrames(props as EndCardProps)})} />

    {/* 13. the slot line, from per-frame camera endpoints (made-up moves until Blender exports them) */}
    {shot('SlotLine', 'S1.2', SlotLine, {src: 'data/slot_demo_S1.2.json', reveal: {at: 0, frames: 20}})}
    {shot('SlotLine', 'S8.2', SlotLine, {src: 'data/slot_demo_S8.2.json'})}

    {/* 14. the bridge's clean vector world (design stills) */}
    {shot('Bridge', 'S10.1', BridgeShot, {sitAt: CUES.bridge.sit.at})}
    {shot('Bridge', 'S10.2', BridgeShot, {tremble: 1.5})}
    {shot('Bridge', 'S10.3', BridgeShot, {answerAt: CUES.bridge.answer.at, caption: 'Sitting out: France’s civil service, off US meeting apps by 2027', captionAt: mark('S10.3')})}
    {shot('Bridge', 'S10.4', BridgeShot, {view: 'shoes'})}
    {shot('Bridge', 'S10.5', BridgeShot, {view: 'shoes', taps: true})}

    {/* the bridge as it goes into the video, with its own caption and counts (the slices' overlays are empty here) */}
    {shot('BridgeLook', 'S10.1', BridgeLook, {shot: 'S10.1', sitAt: CUES.bridge.sit.at})}
    {shot('BridgeLook', 'S10.2', BridgeLook, {shot: 'S10.2'})}
    {shot('BridgeLook', 'S10.3', BridgeLook, {shot: 'S10.3', answerAt: CUES.bridge.answer.at, caption: 'Sitting out: France’s civil service, off US meeting apps by 2027', captionAt: mark('S10.3')})}
    {shot('BridgeLook', 'S10.4', BridgeLook, {shot: 'S10.4'})}
    {shot('BridgeLook', 'S10.5', BridgeLook, {shot: 'S10.5', taps: CUES.counts['S10.5'].tokens.map((t) => t.at), tokens: CUES.counts['S10.5'].tokens})}
    {shot('BridgeLook', 'S10.6', BridgeLook, {shot: 'S10.6'})}

    {/* previews */}
    <Composition id="Preview-YearRoll" component={YearRollPreview as Any} durationInFrames={spanFrames('S5.1', 'S5.2')} {...full} defaultProps={{bg: 'busy'}} />
    <Composition id="Preview-Chorus1Counts" component={ChorusCounts as Any} durationInFrames={spanFrames('S4.1', 'S4.3')} {...full}
      defaultProps={{bg: 'busy', shots: ['S4.1', 'S4.2', 'S4.3']}} />
  </>
);
