// stills.mjs <outdir> <id:frame> ...: single frames of the kit at full size, one bundle
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import {bundle} from '@remotion/bundler'; import {renderStill, selectComposition} from '@remotion/renderer';
const root = '/home/antiai-aiclub/Projects/sugar-push', out = process.argv[2]; fs.mkdirSync(out, {recursive: true});
const browserExecutable = path.join(os.homedir(), '.cache/puppeteer/chrome-headless-shell/linux-148.0.7778.97/chrome-headless-shell-linux64/chrome-headless-shell'), chromiumOptions = {gl: 'swangle'};
const serveUrl = await bundle({entryPoint: path.join(root, 'remotion/src/index.ts'), publicDir: path.join(root, 'remotion/public')});
await Promise.all(process.argv.slice(3).map(async (q) => { const [id, f] = q.split(':'); const composition = await selectComposition({serveUrl, id, browserExecutable, chromiumOptions});
  await renderStill({composition, serveUrl, frame: Number(f), output: path.join(out, `${id}_${f}.png`), browserExecutable, chromiumOptions, overwrite: true}); }));
