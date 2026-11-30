// Switch the signed-in YouTube session to the wanted channel (all channels live on the same Google account).
export const CHANNEL_NAMES = {
  UCEbKzlOb63pBdElUTl9wRvg: 'Wait, That Really Happened',
  UCQZQ_emoEJPQup9ZBSociBA: 'Sach Mein Aisa Hua',
};
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
export async function ensureChannel(page, CH, url, say = () => {}) {
  const cur = () => page.evaluate(() => (window.ytcfg && ytcfg.get && ytcfg.get('CHANNEL_ID')) || '').catch(() => '');
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 }); await sleep(7000);
  let c = await cur();
  if (c === CH) return c;
  const name = CHANNEL_NAMES[CH];
  if (!name) return c;
  say(`switching channel ${c || '(none)'} -> ${name}`);
  await page.goto('https://www.youtube.com/channel_switcher', { waitUntil: 'domcontentloaded', timeout: 90000 }); await sleep(6000);
  const item = page.locator('ytd-account-item-renderer, #contents a, tp-yt-paper-item').filter({ hasText: name }).first();
  await item.click({ timeout: 20000 });
  await sleep(7000);
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 }); await sleep(7000);
  return await cur();
}
