// Set a channel's banner + profile picture in YouTube Studio (owner's signed-in uploader profile).
// Usage: node brand.mjs <channelId> <banner.jpg> <logo.png> <outDir>
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';
import { ensureChannel } from './chan.mjs';

const [CH, BANNER, LOGO, OUT] = process.argv.slice(2);
fs.mkdirSync(OUT, { recursive: true });
const PROFILE = 'D:\\Ai Video Edit\\_claude\\yt-profile';
const CHROME = ['C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  path.join(process.env.LOCALAPPDATA || '', 'Google\\Chrome\\Application\\chrome.exe')].find(p => fs.existsSync(p));
const log = []; const say = (m) => { const l = new Date().toISOString() + ' ' + m; console.log(l); log.push(l); };
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
let n = 0;
const ctx = await chromium.launchPersistentContext(PROFILE, {
  executablePath: CHROME, headless: false, viewport: { width: 1280, height: 900 },
  ignoreDefaultArgs: ['--enable-automation'], args: ['--disable-blink-features=AutomationControlled', '--no-first-run'],
});
const page = ctx.pages()[0] || await ctx.newPage();
const snap = async (name) => { try { await page.screenshot({ path: path.join(OUT, `${String(++n).padStart(2, '0')}-${name}.png`) }); } catch {} };
let ok = false;
async function done() {
  for (const sel of ['ytcp-button#done-button', '#done-button', 'button:has-text("Done")']) {
    const b = page.locator(sel).filter({ visible: true }).first();
    if (await b.count()) { await b.click(); return true; }
  }
  return false;
}
try {
  const chan = await ensureChannel(page, CH, `https://studio.youtube.com/channel/${CH}/editing/profile`, say);
  await snap('open');
  say('channel ' + chan);
  if (chan !== CH) throw new Error('WRONG_CHANNEL ' + chan);
  await page.locator('ytcp-banner-upload input[type=file]').setInputFiles(BANNER);
  await sleep(6000); await snap('banner-crop'); say('banner done-click ' + await done());
  await sleep(4000);
  await page.locator('ytcp-profile-image-upload input[type=file]').setInputFiles(LOGO);
  await sleep(6000); await snap('logo-crop'); say('logo done-click ' + await done());
  await sleep(4000); await snap('before-publish');
  await page.locator('#publish-button').first().click();
  say('publish clicked'); await sleep(8000); await snap('after-publish');
  ok = true;
} catch (e) { say('ERROR ' + e.message); await snap('error'); }
fs.writeFileSync(path.join(OUT, 'brand-result.json'), JSON.stringify({ ok, log }, null, 1));
await ctx.close();
