// M5 animatic: render one slice's overlay layer (remotion/src/animatic) as a transparent ProRes 4444 at the animatic's
// size (ANIM_COMP=Short: a Short's frame, scripts/shorts.py), CPU only (swangle), niced by the caller. Usage: node remotion/animatic_render.mjs <layers.json> <out.mov> [scale]
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const props = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = process.argv[3];
const scale = Number(process.argv[4] ?? 0.5);
const browserExecutable = path.join(os.homedir(),
  '.cache/puppeteer/chrome-headless-shell/linux-148.0.7778.97/chrome-headless-shell-linux64/chrome-headless-shell');
const chromiumOptions = {gl: 'swangle'};
const t0 = Date.now();
const serveUrl = await bundle({entryPoint: path.join(root, 'remotion/src/animatic/index.ts'), publicDir: path.join(root, 'remotion/public')});
console.log(`bundled in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
const comp = await selectComposition({serveUrl, id: process.env.ANIM_COMP ?? 'AnimaticOverlay', inputProps: props, browserExecutable, chromiumOptions});
fs.mkdirSync(path.dirname(out), {recursive: true});
await renderMedia({composition: comp, serveUrl, codec: 'prores', proResProfile: '4444', imageFormat: 'png', pixelFormat: 'yuva444p10le',
  outputLocation: out, inputProps: props, scale, concurrency: Number(process.env.ANIM_CONCURRENCY ?? 4), browserExecutable, chromiumOptions,
  overwrite: true});
console.log(`${out}  (${comp.durationInFrames} f, scale ${scale}, ${((Date.now() - t0) / 1000).toFixed(1)} s)`);
