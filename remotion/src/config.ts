import seeds from '../../config/seeds.json';
import shotTimes from '../../timing/shot_times.json';
import cuesJson from './data/overlay_cues.json';

export const SEED: number = seeds.main;
export const FPS = 30;
export const W = 1920;
export const H = 1080;

/* ---------- shots (timing/shot_times.json, scripts/shot_times.py): lengths and in-shot marks ---------- */
type Mark = {what: string; frame_in_shot: number; song_t: number};
type ShotT = {start_frame: number; end_frame: number; frames: number; year: string; marks?: Mark[]};
const SH = shotTimes.shots as unknown as Record<string, ShotT>;
/** A shot's length in frames, as the edit cuts it. */
export const shotFrames = (id: string) => SH[id].frames;
/** The frame (from the shot's start) of a shot's i-th M2 mark. */
export const mark = (id: string, i = 0) => (SH[id].marks ?? [])[i].frame_in_shot;
/** Frames from the start of shot a to the end of shot b (a span of consecutive shots). */
export const spanFrames = (a: string, b: string) => SH[b].end_frame - SH[a].start_frame;

/* ---------- derived cues (remotion/src/data/overlay_cues.json, scripts/m3_overlay_cues.py) ---------- */
export type Token = {text: string; at: number; word?: string};
export type Pip = {at: number; count: number};
type Cues = {
  counts: Record<string, {frames: number; tokens: Token[]; pips?: Pip[]}>;
  bridge: {sit: {at: number}; answer: {at: number}};
  year: {roll: {from: string; to: string; frames: number; ticks: {at: number; year: number}[]}; per_shot: Record<string, number | 'roll' | null>};
};
export const CUES = cuesJson as unknown as Cues;

/** Deterministic PRNG (mulberry32) seeded from config/seeds.json (All Systems Operational's config.ts, 701009f). */
export const rng = (salt: number) => {
  let a = (SEED * 1000003 + salt) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

/** The repo link: a PLACEHOLDER until the repo is public (flagged in log/drafts/m3_overlays.md). */
export const REPO_URL = 'https://github.com/Derivative-Work/sugar-push';
export const showUrl = (u: string) => u.replace(/^https?:\/\//, '');
