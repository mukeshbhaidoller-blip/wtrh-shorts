// Gemini (free/Pro API, key in _claude\gemini.json) writes a three.js Short as one HTML file with window.renderAt(t);
// headless Chrome renders it frame by frame to MP4.  node gem_make.mjs <jobdir>   (jobdir has prompt.txt, length in seconds in len.txt)
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
import { chromium } from 'playwright-core';
const dir = path.resolve(process.argv[2]); const log = (...a) => { const s = new Date().toISOString().slice(11, 19) + ' ' + a.join(' '); console.log(s); fs.appendFileSync(path.join(dir, 'gem-log.txt'), s + '\n'); };
const KEY = JSON.parse(fs.readFileSync('D:\\Ai Video Edit\\_claude\\gemini.json', 'utf8').replace(/^\uFEFF/, '')).key;
const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const FF = 'C:\\Users\\Mukesh\\.clip-studio\\ffmpeg\\bin\\ffmpeg.exe';
const MODELS = (process.env.GEM_MODELS || 'gemini-4-hydrogen,gemini-3.8-flash,gemini-3.5-flash,gemini-4-hydrogen').split(',');
const LEN = +(fs.existsSync(path.join(dir, 'len.txt')) ? fs.readFileSync(path.join(dir, 'len.txt'), 'utf8') : 35), FPS = 30;

async function ask(model, prompt) {
  const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${KEY}`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, signal: AbortSignal.timeout(15 * 60000),
    body: JSON.stringify({ contents: [{ role: 'user', parts: [{ text: prompt }] }], generationConfig: { maxOutputTokens: 65536, temperature: 0.7 } }) });
  const j = await r.json(); if (!r.ok) throw new Error(`${r.status} ${JSON.stringify(j.error || j).slice(0, 300)}`);
  const txt = (j.candidates?.[0]?.content?.parts || []).map(p => p.text || '').join('');
  const m = txt.match(/<!DOCTYPE html[\s\S]*<\/html>/i) || txt.match(/<html[\s\S]*<\/html>/i); if (!m) throw new Error('no html in answer (' + txt.length + ' chars)');
  return m[0];
}

async function render(htmlFile, out) {
  const b = await chromium.launch({ executablePath: CHROME, headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file:///' + htmlFile.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 120000 });
  await p.waitForFunction(() => typeof window.renderAt === 'function', null, { timeout: 60000 });
  await p.evaluate(() => document.fonts && document.fonts.ready); await p.waitForTimeout(1500);
  const ff = spawn(FF, ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]);
  const N = Math.round(LEN * FPS); const t0 = Date.now();
  for (let f = 0; f < N; f++) {
    await p.evaluate(t => window.renderAt(t), f / FPS);
    const buf = await p.screenshot({ type: 'jpeg', quality: 92, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) log(`frame ${f}/${N}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  log(`render ${N} frames in ${Math.round((Date.now() - t0) / 1000)} s; page errors: ${errs.length}`); if (errs.length) log('first error: ' + errs[0].slice(0, 300));
  return errs;
}

const prompt = fs.readFileSync(path.join(dir, 'prompt.txt'), 'utf8');
let html = null;
if (fs.existsSync(path.join(dir, 'anim.html'))) html = fs.readFileSync(path.join(dir, 'anim.html'), 'utf8');
for (const m of MODELS) for (let a = 0; a < 3 && !html; a++) { const t = Date.now();
  if (a) await new Promise(r => setTimeout(r, 60000 * a));
  try { html = await ask(m, prompt); log(`model ${m} OK, ${html.length} chars, ${Math.round((Date.now() - t) / 1000)} s`); fs.writeFileSync(path.join(dir, 'model.txt'), m); }
  catch (e) { log(`model ${m} try ${a + 1} failed: ${String(e.message).slice(0, 200)}`); if (/ 429 | 404 /.test(' ' + e.message)) a = 9; } }
if (!html) { log('NO HTML'); process.exit(1); }
fs.writeFileSync(path.join(dir, 'anim.html'), html);
await render(path.join(dir, 'anim.html'), path.join(dir, 'video.mp4'));
log(fs.existsSync(path.join(dir, 'video.mp4')) ? 'VIDEO OK' : 'NO VIDEO');
