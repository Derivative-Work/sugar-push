// M5 animatic: render one of the M3 overlay kit's own compositions (remotion/src/Root.tsx: the bridge's vector world
// S10.1-S10.5, the end card S12.4) as an opaque H.264 picture at the animatic's size, CPU only (swangle), niced by the
// caller. Usage: node remotion/kit_render.mjs <composition id> <out.mp4> [scale] [input props json]
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const id = process.argv[2];
const out = process.argv[3];
const scale = Number(process.argv[4] ?? 0.5);
const inputProps = process.argv[5] ? JSON.parse(process.argv[5]) : {};
const browserExecutable = path.join(os.homedir(),
  '.cache/puppeteer/chrome-headless-shell/linux-148.0.7778.97/chrome-headless-shell-linux64/chrome-headless-shell');
const chromiumOptions = {gl: 'swangle'};
const t0 = Date.now();
const serveUrl = await bundle({entryPoint: path.join(root, 'remotion/src/index.ts'), publicDir: path.join(root, 'remotion/public')});
const comp = await selectComposition({serveUrl, id, inputProps, browserExecutable, chromiumOptions});
fs.mkdirSync(path.dirname(out), {recursive: true});
await renderMedia({composition: comp, serveUrl, codec: 'h264', crf: 16, imageFormat: 'png', outputLocation: out, inputProps, scale,
  concurrency: Number(process.env.ANIM_CONCURRENCY ?? 4), browserExecutable, chromiumOptions, overwrite: true});
console.log(`${out}  (${id}, ${comp.durationInFrames} f, scale ${scale}, ${((Date.now() - t0) / 1000).toFixed(1)} s)`);
