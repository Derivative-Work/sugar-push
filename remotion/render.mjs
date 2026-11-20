// M3 overlay kit: bundle once, then render a list of stills and videos (the CLI would rebundle for every still).
// Usage: node remotion/render.mjs <jobs.json>
//   jobs.json: {"stills": [{"id", "frame", "out", "props"?}], "videos": [{"id", "out", "codec", "props"?}]}
// CPU only: swangle GL, concurrency 2 (the Blender parts of M3 share the machine). Browser: Puppeteer's headless shell.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const browserExecutable = path.join(os.homedir(),
  '.cache/puppeteer/chrome-headless-shell/linux-148.0.7778.97/chrome-headless-shell-linux64/chrome-headless-shell');
const chromiumOptions = {gl: 'swangle'};

const t0 = Date.now();
const serveUrl = await bundle({entryPoint: path.join(root, 'remotion/src/index.ts'), publicDir: path.join(root, 'remotion/public')});
console.log(`bundled in ${((Date.now() - t0) / 1000).toFixed(1)} s`);

const pick = (id, props) => selectComposition({serveUrl, id, inputProps: props ?? {}, browserExecutable, chromiumOptions});
for (const s of jobs.stills ?? []) {
  const comp = await pick(s.id, s.props);
  fs.mkdirSync(path.dirname(s.out), {recursive: true});
  await renderStill({composition: comp, serveUrl, output: s.out, frame: s.frame ?? 0, imageFormat: 'png', inputProps: s.props ?? {},
    browserExecutable, chromiumOptions, overwrite: true});
  console.log(`${s.out}  (${s.id} f${s.frame ?? 0}, ${comp.width}x${comp.height})`);
}
for (const v of jobs.videos ?? []) {
  const t = Date.now();
  const comp = await pick(v.id, v.props);
  fs.mkdirSync(path.dirname(v.out), {recursive: true});
  await renderMedia({composition: comp, serveUrl, codec: v.codec ?? 'h264', crf: v.crf ?? 18, outputLocation: v.out, inputProps: v.props ?? {},
    imageFormat: 'jpeg', jpegQuality: 95, concurrency: 2, browserExecutable, chromiumOptions, overwrite: true});
  console.log(`${v.out}  (${v.id}, ${comp.durationInFrames} f, ${((Date.now() - t) / 1000).toFixed(1)} s)`);
}
console.log(`done in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
