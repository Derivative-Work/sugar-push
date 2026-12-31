// Saves the pages docs/sources.md rests on, for the fact check: the words of each page as headless Chrome shows them, docs/sources/<name>.txt
// (.html beside it, not in git), with address, title and time in docs/sources/index.json. A page that refuses is noted, not tried again.
// Usage: node scripts/fetch_pages.mjs   (reads docs/sources/pages.json: {name: url}; pages already saved are skipped)
import puppeteer from 'puppeteer';
import fs from 'fs';
const D = 'docs/sources/', P = JSON.parse(fs.readFileSync(D + 'pages.json')), I = fs.existsSync(D + 'index.json') ? JSON.parse(fs.readFileSync(D + 'index.json')) : {};
const todo = Object.entries(P).filter(([n]) => !I[n]);
const browser = await puppeteer.launch({headless: 'shell', args: ['--no-sandbox']});
async function one([n, url]) {
  const page = await browser.newPage();
  try {
    const r = await page.goto(url, {waitUntil: 'networkidle2', timeout: 60000}).catch(async (e) => { if (!/timeout/i.test(e.message)) throw e; return null; });
    await new Promise((s) => setTimeout(s, 1500));
    const text = await page.evaluate(() => document.body.innerText), st = r ? r.status() : 0;
    I[n] = {url, title: await page.title(), final_url: page.url(), status: st, read: new Date().toISOString(), chars: text.length};
    if (st < 400 && text.length > 400) { fs.writeFileSync(D + n + '.txt', text); fs.writeFileSync(D + n + '.html', await page.content()); } else I[n].refused = true;
  } catch (e) { I[n] = {url, refused: true, error: e.message.slice(0, 160), read: new Date().toISOString()}; }
  console.log(I[n].refused ? 'NOT SAVED' : 'saved', n, I[n].status, I[n].chars, (I[n].title || I[n].error || '').slice(0, 80)); await page.close();
}
for (let i = 0; i < todo.length; i += 4) await Promise.all(todo.slice(i, i + 4).map(one));
await browser.close(); fs.writeFileSync(D + 'index.json', JSON.stringify(I, null, 1) + '\n');
