// Read YouTube Studio analytics for the owner's channels (signed-in uploader profile) and save JSON.
// Usage: node analytics.mjs <outDir> [maxVideosPerChannel]
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';
import { ensureChannel, CHANNEL_NAMES } from './chan.mjs';

const OUT = process.argv[2] || 'D:\\Ai Video Edit\\_claude\\analytics';
const MAXV = Number(process.argv[3] || 25);
fs.mkdirSync(OUT, { recursive: true });
const PROFILE = 'D:\\Ai Video Edit\\_claude\\yt-profile';
const CHROME = ['C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  path.join(process.env.LOCALAPPDATA || '', 'Google\\Chrome\\Application\\chrome.exe')].find(p => fs.existsSync(p));
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const log = []; const say = (m) => { const l = new Date().toISOString() + ' ' + m; console.log(l); log.push(l); };

const before = (txt, label) => { const m = txt.match(new RegExp('([^\\n]+)\\n\\s*' + label, 'i')); return m ? m[1].trim() : null; };
const pick = (txt, labels) => {
  for (const lab of labels) {
    const re = new RegExp(lab + '\\s*\\n\\s*([^\\n]+)', 'i');
    const m = txt.match(re); if (m) return m[1].trim();
  }
  return null;
};

const ctx = await chromium.launchPersistentContext(PROFILE, {
  executablePath: CHROME, headless: false, viewport: { width: 1400, height: 1000 },
  ignoreDefaultArgs: ['--enable-automation'], args: ['--disable-blink-features=AutomationControlled', '--no-first-run'],
});
const page = ctx.pages()[0] || await ctx.newPage();
const result = { at: new Date().toISOString(), channels: {} };

for (const CH of Object.keys(CHANNEL_NAMES)) {
  const ch = { name: CHANNEL_NAMES[CH], videos: [], overview: null, audience: null };
  result.channels[CH] = ch;
  try {
    const got = await ensureChannel(page, CH, `https://studio.youtube.com/channel/${CH}/videos/short`, say);
    if (got !== CH) { say(`skip ${CH}: on ${got}`); ch.error = 'WRONG_CHANNEL ' + got; continue; }
    await sleep(5000);
    // list rows (Shorts tab, newest first)
    const rows = await page.evaluate(() => {
      const out = [];
      document.querySelectorAll('ytcp-video-row').forEach(r => {
        const a = r.querySelector('a[href*="/video/"]');
        const id = a ? (a.getAttribute('href').match(/video\/([\w-]{11})/) || [])[1] : null;
        const cell = (c) => { const e = r.querySelector('.tablecell-' + c); return e ? e.innerText.replace(/\s+/g, ' ').trim() : null; };
        const t = r.querySelector('#video-title');
        out.push({ id, title: t ? t.innerText.trim() : null, visibility: cell('visibility'), date: cell('date'),
          views: cell('views'), comments: cell('comments'), likes: cell('likes') });
      });
      return out;
    });
    say(`${ch.name}: ${rows.length} rows`);
    ch.videos = rows;
    // per-video analytics for published ones
    let n = 0;
    for (const v of rows) {
      if (!v.id || !/Public|Published/i.test((v.visibility || '') + (v.date || ''))) continue;
      if (++n > MAXV) break;
      try {
        await page.goto(`https://studio.youtube.com/video/${v.id}/analytics/tab-overview/period-default`, { waitUntil: 'domcontentloaded', timeout: 90000 });
        await sleep(9000);
        const txt = await page.evaluate(() => (document.querySelector('ytcp-app') || document.body).innerText);
        v.avg_view_duration = pick(txt, ['Average view duration']);
        v.avg_pct_viewed = pick(txt, ['Average percentage viewed']);
        v.stayed_to_watch = before(txt, 'Stayed to watch');
        v.views_period = pick(txt, ['Views']);
        v.subs_gained = pick(txt, ['Subscribers']);
        v.raw = txt.slice(0, 2500);
        try {
          await page.goto(`https://studio.youtube.com/video/${v.id}/analytics/tab-engagement/period-default`, { waitUntil: 'domcontentloaded', timeout: 90000 });
          await sleep(8000);
          const e2 = await page.evaluate(() => (document.querySelector('ytcp-app') || document.body).innerText);
          v.avg_view_duration = v.avg_view_duration || pick(e2, ['Average view duration']);
          v.avg_pct_viewed = v.avg_pct_viewed || pick(e2, ['Average percentage viewed']);
          v.raw_engagement = e2.slice(e2.indexOf('Key metrics'), e2.indexOf('Key metrics') + 1500);
        } catch {}
        say(`  ${v.id} avd=${v.avg_view_duration} pct=${v.avg_pct_viewed} stay=${v.stayed_to_watch}`);
      } catch (e) { v.error = e.message; }
    }
    // channel overview + audience
    for (const [k, tab] of [['overview', 'tab-overview'], ['audience', 'tab-build_audience']]) {
      try {
        await page.goto(`https://studio.youtube.com/channel/${CH}/analytics/${tab}/period-default`, { waitUntil: 'domcontentloaded', timeout: 90000 });
        await sleep(10000);
        ch[k] = (await page.evaluate(() => (document.querySelector('ytcp-app') || document.body).innerText)).slice(0, 5000);
      } catch (e) { ch[k] = 'ERROR ' + e.message; }
    }
  } catch (e) { say(`ERROR ${CH} ${e.message}`); ch.error = e.message; }
}
result.log = log;
const day = new Date().toISOString().slice(0, 10);
fs.writeFileSync(path.join(OUT, `analytics-${day}.json`), JSON.stringify(result, null, 1));
fs.writeFileSync(path.join(OUT, 'latest.json'), JSON.stringify(result, null, 1));
await ctx.close();
