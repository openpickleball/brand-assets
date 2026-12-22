import { chromium } from 'playwright-core';
import fs from 'fs';
import path from 'path';
import os from 'os';
import { fileURLToPath } from 'url';
import { execFileSync } from 'child_process';

// Renders the drafts in drafts/ to PNG and MP4 files in promo/.
// Usage: node tools/render.mjs images | story | ivory | black | channel
//   images  the 8 PNG posts and carousel slides (1080x1350)
//   story   the two 9:16 reveal videos (1080x1920, 9 s)
//   ivory   the 16:9 YouTube video, light theme (1920x1080, 75 s)
//   black   the 16:9 YouTube video, dark theme
//   channel the YouTube channel logo (800 x 800 and 1600 x 1600)
//   walk-ivory, walk-black  the walkthrough video (promo/walkthrough-*-1920x1080.mp4)
// Needs ffmpeg on PATH and a Chromium browser. Set CHROME_PATH to override the browser.
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = `${ROOT}/promo`;
const TMP = process.env.FRAMES_DIR || path.join(os.tmpdir(), 'open-promo-frames');
const EDGE = process.env.CHROME_PATH || [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
].find(p => fs.existsSync(p));
if (!EDGE) throw new Error('No Chromium browser found. Set CHROME_PATH.');
const FPS = 30;
const mode = process.argv[2];
fs.mkdirSync(OUT, { recursive: true });

function encode(dir, out) {
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', `${dir}/%05d.png`,
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow', '-movflags', '+faststart', out]);
}

const browser = await chromium.launch({ executablePath: EDGE, headless: true });

if (mode === 'images') {
  const page = await browser.newPage({ viewport: { width: 1300, height: 1500 } });
  await page.goto(`file://${ROOT}/drafts/open-promo-drafts.html`);
  await page.evaluate(() => { document.querySelectorAll('.frame').forEach(f => f.style.zoom = 1); return document.fonts.ready; });
  const posts = await page.$$('.post');
  const names = ['post-black', 'post-ivory', 'carousel-ivory-1', 'carousel-ivory-2', 'carousel-ivory-3',
                 'carousel-black-1', 'carousel-black-2', 'carousel-black-3'];
  if (posts.length !== names.length) throw new Error('expected 8 posts, got ' + posts.length);
  for (let i = 0; i < posts.length; i++) {
    await posts[i].screenshot({ path: `${OUT}/${names[i]}-1080x1350.png` });
    console.log('image', names[i]);
  }
}

if (mode === 'channel') {
  const dir0 = `${OUT}/youtube-channel`; fs.mkdirSync(dir0, { recursive: true });
  // YouTube channel logo: 800x800 and a 1600x1600 high-resolution copy, plus a circle-crop preview.
  const dir = `${OUT}/youtube-channel`; fs.mkdirSync(dir, { recursive: true });
  for (const [scale, name] of [[1, '800x800'], [2, '1600x1600']]) {
    const ctx = await browser.newContext({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: scale });
    const page = await ctx.newPage();
    await page.goto(`file://${ROOT}/drafts/open-promo-youtube-logo.html`);
    await page.evaluate(() => document.fonts.ready);
    await (await page.$('#logo')).screenshot({ path: `${dir}/youtube-channel-logo-${name}.png` });
    if (scale === 1) await (await page.$('#preview')).screenshot({ path: `${TMP}-channel-circle-preview.png`, omitBackground: true });
    await ctx.close();
  }
  // Banner: 2560 x 1440, black and ivory. A second pass draws the safe-area guide, for checking only.
  const bp = await browser.newPage({ viewport: { width: 2700, height: 3100 } });
  for (const guides of [false, true]) {
    await bp.goto(`file://${ROOT}/drafts/open-promo-youtube-banner.html${guides ? '?guides' : ''}`);
    await bp.evaluate(() => document.fonts.ready);
    for (const t of ['black', 'ivory']) {
      const out = guides ? `${TMP}-channel-banner-${t}-guides.png` : `${dir0}/youtube-channel-banner-${t}-2560x1440.png`;
      await (await bp.$('#banner-' + t)).screenshot({ path: out });
    }
  }
  await bp.close();
  // Thumbnail: 1280 x 720, ivory.
  const tp = await browser.newPage({ viewport: { width: 1400, height: 800 } });
  await tp.goto(`file://${ROOT}/drafts/open-promo-youtube-thumbnail.html`);
  await tp.evaluate(() => document.fonts.ready);
  await (await tp.$('#thumb')).screenshot({ path: `${dir0}/youtube-thumbnail-ivory-1280x720.png` });
  await (await tp.$('#thumb-walk')).screenshot({ path: `${dir0}/youtube-thumbnail-walkthrough-ivory-1280x720.png` });
  await tp.close();
  console.log('channel logo, banner and thumbnail');
}

if (mode === 'story') {
  for (const [id, name] of [['d', 'reveal-ivory'], ['d2', 'reveal-black']]) {
    const page = await browser.newPage({ viewport: { width: 1200, height: 2000 } });
    await page.goto(`file://${ROOT}/drafts/open-promo-drafts.html`);
    await page.evaluate(({ id }) => {
      document.querySelectorAll('.frame').forEach(f => f.style.zoom = 1);
      document.querySelectorAll('.story').forEach(s => { if (s.id !== id) s.closest('.row').style.display = 'none'; });
      document.querySelectorAll('h2, h1, p.note, .post').forEach(e => e.style.display = 'none');
      const el = document.getElementById(id);
      el.replaceWith(el.cloneNode(true));
      return document.fonts.ready;
    }, { id });
    const dir = `${TMP}/${name}`;
    fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    await page.evaluate(({ id }) => {
      const el = document.getElementById(id);
      window.__anims = document.getAnimations().filter(a => el.contains(a.effect.target));
      window.__anims.forEach(a => a.pause());
    }, { id });
    const el = await page.$('#' + id);
    const frames = FPS * 9;
    for (let f = 0; f < frames; f++) {
      await page.evaluate(ms => window.__anims.forEach(a => { a.currentTime = ms; }), (f / FPS) * 1000);
      await el.screenshot({ path: `${dir}/${String(f).padStart(5, '0')}.png` });
    }
    encode(dir, `${OUT}/${name}-1080x1920.mp4`);
    console.log('story', name);
    await page.close();
  }
}

const VIDEO = {
  ivory: ['youtube', 'youtube'], black: ['youtube', 'youtube'],
  'walk-ivory': ['walkthrough', 'walkthrough'], 'walk-black': ['walkthrough', 'walkthrough'],
};
if (VIDEO[mode]) {
  const [page0, outName] = VIDEO[mode];
  const theme = mode.endsWith('black') ? 'black' : 'ivory';
  const page = await browser.newPage({ viewport: { width: 2000, height: 1200 } });
  await page.goto(`file://${ROOT}/drafts/open-promo-${page0}.html`);
  await page.evaluate(theme => {
    playing = false;
    const st = document.getElementById('stage');
    st.classList.toggle('dark', theme === 'black'); st.classList.toggle('ivory', theme !== 'black');
    return document.fonts.ready;
  }, theme);
  const total = await page.evaluate(() => total);
  const dir = `${TMP}/${outName}-${theme}`;
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const el = await page.$('#stage');
  // STILLS="scene:seconds,..." (scene numbers from 1) saves single frames to ${dir}-stills and skips the video.
  const stills = process.env.STILLS ? process.env.STILLS.split(',').map(x => x.split(':').map(Number)) : null;
  const frameAt = async (t) => {
    const info = await page.evaluate(t => { let i = 0; while (i < starts.length - 1 && t >= starts[i + 1]) i++; return { i, start: starts[i] }; }, t);
    if (info.i !== cur) {
      cur = info.i;
      await page.evaluate(i => {
        seek(starts[i]); void document.body.offsetWidth;
        const st = document.getElementById('stage');
        window.__anims = document.getAnimations().filter(a => a.effect && a.effect.target && st.contains(a.effect.target));
        window.__anims.forEach(a => a.pause());
      }, cur);
    }
    await page.evaluate(ms => window.__anims.forEach(a => { try { a.currentTime = ms; } catch (e) {} }), (t - info.start) * 1000);
  };
  let cur = -1;
  if (stills) {
    const sd = `${dir}-stills`; fs.rmSync(sd, { recursive: true, force: true }); fs.mkdirSync(sd, { recursive: true });
    for (const [sc, sec] of stills) {
      const st = await page.evaluate(n => starts[n - 1], sc);
      await frameAt(st + sec);
      await el.screenshot({ path: `${sd}/s${sc}-${sec}.png` });
    }
    console.log('stills in', sd);
  } else {
    const frames = Math.floor(total * FPS);
    for (let f = 0; f < frames; f++) {
      await frameAt(f / FPS);
      await el.screenshot({ path: `${dir}/${String(f).padStart(5, '0')}.png` });
      if (f % 150 === 0) console.log(mode, f, '/', frames);
    }
    encode(dir, `${OUT}/${outName}-${theme}-1920x1080.mp4`);
    console.log(outName, theme, 'done');
  }
}

await browser.close();
