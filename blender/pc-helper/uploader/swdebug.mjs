import { chromium } from 'playwright-core';
import fs from 'node:fs';
const OUT=process.argv[2]; fs.mkdirSync(OUT,{recursive:true});
const ctx = await chromium.launchPersistentContext('D:\\Ai Video Edit\\_claude\\yt-profile', { executablePath:'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', headless:false, viewport:{width:1280,height:900}, ignoreDefaultArgs:['--enable-automation'], args:['--disable-blink-features=AutomationControlled','--no-first-run'] });
const p = ctx.pages()[0]||await ctx.newPage(); const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const res={};
for (const [k,u] of [['switcher','https://www.youtube.com/channel_switcher'],['account','https://www.youtube.com/account'],['studioHi','https://studio.youtube.com/channel/UCQZQ_emoEJPQup9ZBSociBA'],['studio','https://studio.youtube.com/']]) {
  try { await p.goto(u,{waitUntil:'domcontentloaded',timeout:90000}); await sleep(9000);
    res[k]={url:p.url(), ch: await p.evaluate(()=>window.ytcfg&&ytcfg.get?ytcfg.get('CHANNEL_ID'):null).catch(()=>null), text:(await p.evaluate(()=>document.body.innerText)).slice(0,1500),
      links: await p.evaluate(()=>[...document.querySelectorAll('a,ytd-account-item-renderer,tp-yt-paper-item')].map(a=>a.tagName+'|'+(a.innerText||'').replace(/\s+/g,' ').slice(0,60)+'|'+(a.getAttribute&&a.getAttribute('href')||'')).filter(s=>/Sach|Wait|Fandom/.test(s)).slice(0,20))};
    await p.screenshot({path:OUT+'\\'+k+'.png'}); } catch(e){ res[k]={err:e.message}; }
}
fs.writeFileSync(OUT+'\\sw.json',JSON.stringify(res,null,1)); await ctx.close();
