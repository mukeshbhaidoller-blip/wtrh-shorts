// Switch the signed-in YouTube session to the wanted channel (all channels live on the same Google account).
export const CHANNEL_NAMES = {
  UCEbKzlOb63pBdElUTl9wRvg: 'Wait, That Really Happened',
  UCQZQ_emoEJPQup9ZBSociBA: 'Sach Mein Aisa Hua',
};
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
export async function ensureChannel(page, CH, url, say = () => {}) {
  const cur = async () => {
    const a = await page.evaluate(() => (window.ytcfg && ytcfg.get && ytcfg.get('CHANNEL_ID')) || '').catch(() => '');
    if (a) return a;
    const t = await page.title().catch(() => '');
    const m = page.url().match(/studio\.youtube\.com\/(?:channel\/)?(UC[\w-]{22})/);
    return (m && !/Oops/i.test(t) && /Studio/i.test(t)) ? m[1] : '';
  };
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 }); await sleep(7000);
  let c = await cur();
  if (c === CH) return c;
  const name = CHANNEL_NAMES[CH];
  if (!name) return c;
  for (let attempt = 1; attempt <= 3; attempt++) {
    say(`switching channel ${c || '(none)'} -> ${name} (try ${attempt})`);
    for (const sw of ['https://www.youtube.com/channel_switcher', 'https://www.youtube.com/account']) {
      try {
        await page.goto(sw, { waitUntil: 'domcontentloaded', timeout: 90000 }); await sleep(8000);
        const item = page.locator('ytd-account-item-renderer, ytd-channel-switcher-page-renderer a, #contents a, tp-yt-paper-item, a').filter({ hasText: name }).first();
        if (await item.count()) { await item.click({ timeout: 20000 }); await sleep(8000); break; }
      } catch (e) { say('switch err ' + e.message.slice(0, 120)); }
    }
    for (const u of ['https://www.youtube.com/', 'https://studio.youtube.com/', url]) {
      try { await page.goto(u, { waitUntil: 'domcontentloaded', timeout: 90000 }); await sleep(6000); } catch {}
    }
    for (let i = 0; i < 4; i++) { c = await cur(); if (c) break; await sleep(5000); }
    say(`after switch: ${c || '(none)'} url=${page.url()} title=${await page.title().catch(() => '')}`);
    if (c === CH) return c;
  }
  return c;
}
