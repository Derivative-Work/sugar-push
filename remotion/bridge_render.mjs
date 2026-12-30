// The bridge's vector shots (S10, BridgeLook) as they go into the video: PNG frames named by song frame, 1920x1080, CPU only.
// Usage: node remotion/bridge_render.mjs <out folder> <shot>:<first song frame> ...   e.g. S10.1:5782
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import {bundle} from '@remotion/bundler'; import {renderFrames, selectComposition} from '@remotion/renderer';
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'), out = path.resolve(process.argv[2]);
const browserExecutable = path.join(os.homedir(), '.cache/puppeteer/chrome-headless-shell/linux-148.0.7778.97/chrome-headless-shell-linux64/chrome-headless-shell'), chromiumOptions = {gl: 'swangle'};
const serveUrl = await bundle({entryPoint: path.join(root, 'remotion/src/index.ts'), publicDir: path.join(root, 'remotion/public')});
await Promise.all(process.argv.slice(3).map(async (q) => {
  const [s, a] = q.split(':'), id = `BridgeLook-${s.replace('.', '-')}`, tmp = path.join(out, `_${s}`), to = path.join(out, s);
  if (fs.existsSync(to)) throw new Error(`${to} exists`);
  const composition = await selectComposition({serveUrl, id, browserExecutable, chromiumOptions});
  await renderFrames({composition, serveUrl, outputDir: tmp, imageFormat: 'png', inputProps: {}, concurrency: 3, browserExecutable, chromiumOptions, onStart: () => {}, onFrameUpdate: () => {}});
  const F = fs.readdirSync(tmp).filter((x) => x.endsWith('.png')).sort((x, y) => Number(x.match(/(\d+)\.png/)[1]) - Number(y.match(/(\d+)\.png/)[1]));
  if (F.length !== composition.durationInFrames) throw new Error(`${s}: ${F.length} of ${composition.durationInFrames}`);
  F.forEach((x, i) => fs.renameSync(path.join(tmp, x), path.join(tmp, `${Number(a) + i}.png.t`))); fs.readdirSync(tmp).forEach((x) => fs.renameSync(path.join(tmp, x), path.join(tmp, x.replace(/\.t$/, ''))));
  fs.renameSync(tmp, to); console.log('BRIDGE', s, F.length);
}));
