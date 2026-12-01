import { chromium } from 'playwright-core';
import fs from 'node:fs';
import { ensureChannel } from './chan.mjs';
const OUT=process.argv[2]; fs.mkdirSync(OUT,{recursive:true}); const log=[]; const say=m=>{log.push(new Date().toISOString()+' '+m)};
const ctx = await chromium.launchPersistentContext('D:\\Ai Video Edit\\_claude\\yt-profile', { executablePath:'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', headless:false, viewport:{width:1280,height:900}, ignoreDefaultArgs:['--enable-automation'], args:['--disable-blink-features=AutomationControlled','--no-first-run'] });
const p = ctx.pages()[0]||await ctx.newPage();
for (const ch of ['UCEbKzlOb63pBdElUTl9wRvg','UCQZQ_emoEJPQup9ZBSociBA','UCEbKzlOb63pBdElUTl9wRvg','UCQZQ_emoEJPQup9ZBSociBA']) {
  const got = await ensureChannel(p, ch, `https://studio.youtube.com/channel/${ch}/videos/short`, say);
  say(`WANT ${ch} GOT ${got} ${got===ch?'OK':'FAIL'}`); await p.screenshot({path:OUT+`\\${log.length}.png`});
}
fs.writeFileSync(OUT+'\\log.txt',log.join('\n')); await ctx.close();
