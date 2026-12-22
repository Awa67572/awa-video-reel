// Record a website being used, as b-roll: smooth cursor moves, clicks, scrolls and typing, with a visible cursor.
// usage: node record.mjs <script.json> <out.mp4>
// script.json: {"url": "https://...", "viewport": [1200, 860], "fps": 30, "seconds": 4.5, "zoom": 1,
//   "hide": ["Star us on GitHub", "css:.promo"],   // pop-ups to keep out of the picture (their text, or css:<selector>)
//   "steps": [
//   {"wait": 800},
//   {"scroll": 900, "ms": 2200},                 // scroll whatever is under the cursor (a page or an open panel)
//   {"move": "Charts", "ms": 700},               // glide the cursor to an element (visible text, aria-label, or "css:<selector>")
//   {"click": "Charts", "after": 700},           // glide there and click
//   {"hover": "css:article video", "ms": 900},   // glide there and rest
//   {"reveal": "Copy", "ms": 900},               // scroll until the element is in view, then continue
//   {"type": "motion", "into": "css:input"}      // click a field and type
// ]}
// Every picture is taken one at a time, at the exact speed it will play, so the clip is smooth even on a busy computer.
// "seconds" is how long the clip must last: the steps are paced to fill it. The page's own videos and animations are
// slowed down to match while the pictures are taken. "live": true records in real time instead (for the rare page that
// misbehaves when slowed down).
// It opens the site as a logged-out visitor in a fresh profile, declines cookies, and never signs in, buys or submits.
import fs from 'node:fs';
import { spawn } from 'node:child_process';
import puppeteer from 'puppeteer-core';
import { CHROME } from './chrome.mjs';

const [scriptPath, out] = process.argv.slice(2);
const S = JSON.parse(fs.readFileSync(scriptPath, 'utf8'));
const [W, H] = S.viewport || [1200, 860];
const FPS = S.fps || 30, LIVE = !!S.live;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

// ---------- pacing: how long the steps take as written, and how much to stretch or squeeze them to fill "seconds" ----------
const GLIDE = 650, HEAD = 250, TAIL = 300;
const stepMs = (s) => s.wait ? s.wait : s.scroll ? (s.ms || 1800) : s.move ? (s.ms || GLIDE) : s.hover ? (s.ms || GLIDE) + (s.rest || 500)
  : s.reveal ? (s.ms || 900) : s.click ? (s.ms || GLIDE) + 210 + (s.after || 700) : s.type ? (s.into ? (s.ms || GLIDE) + 150 : 0) + s.type.length * 70 : 0;
const written = HEAD + TAIL + (S.steps || []).reduce((a, s) => a + stepMs(s), 0);
const pace = S.seconds ? Math.min(2.2, Math.max(0.6, written / (S.seconds * 1000))) : 1;   // above 1 = faster than written
const goal = S.seconds ? Math.round(S.seconds * FPS) : 0;
const count = (ms) => Math.max(1, Math.round((ms / pace) * FPS / 1000));

// ---------- the page side: a clock that can be slowed down, and the cursor ----------
// "Copy" buttons show their "Copied" state, and the clipboard of the person at the computer is left alone
const COPY = `(() => {
  try { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async () => {}, write: async () => {}, readText: async () => '', read: async () => [] } }); } catch {}
  const run = Document.prototype.execCommand; Document.prototype.execCommand = function (c, ...a) { return /^(copy|cut)$/i.test(c) ? true : run.call(this, c, ...a); };
})();`;
const CLOCK = `(() => {
  const now = performance.now.bind(performance), date = Date.now.bind(Date), raf = window.requestAnimationFrame.bind(window);
  let k = 1, last = now(), v = last; const off = date() - last;
  const tick = () => { const n = now(); v += (n - last) * k; last = n; return v; };
  window.__speed = (x) => { tick(); k = x; };
  performance.now = tick; Date.now = () => Math.round(tick() + off);
  window.requestAnimationFrame = (f) => raf(() => f(tick()));
  window.open = (u) => { if (u) location.href = u; return null; };
})();`;

function paint(mx, my, press, rip, speed, hide) {      // runs in the page before every picture
  if (window.__speed) window.__speed(speed);
  for (const v of document.querySelectorAll('video')) v.playbackRate = Math.max(0.0625, speed);
  for (const a of document.getAnimations()) if (a.playbackRate > 0) a.playbackRate = speed;
  for (const h of hide) {
    const hit = h.startsWith('css:') ? [...document.querySelectorAll(h.slice(4))]
      : [...document.querySelectorAll('p,h1,h2,h3,h4,div,span,button,a')].filter((e) => e.childElementCount === 0 && e.textContent.toLowerCase().includes(h.toLowerCase()));
    for (const e of hit) {
      let c = e; while (c && c !== document.body && !/fixed|sticky/.test(getComputedStyle(c).position) && c.getAttribute('role') !== 'dialog') c = c.parentElement;
      (c && c !== document.body ? c : e).style.setProperty('display', 'none', 'important');
    }
  }
  let c = document.getElementById('__er_cur');
  if (!c) {
    c = document.createElement('div'); c.id = '__er_cur';
    c.innerHTML = '<i></i><svg width="44" height="44" viewBox="0 0 24 24"><path d="M4 2 L4 19 L8.6 14.6 L11.7 21.5 L14.6 20.2 L11.6 13.5 L18 13.5 Z" fill="#fff" stroke="#111" stroke-width="1.3" stroke-linejoin="round"/></svg>';
    c.style.cssText = 'all:initial;position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))';
    c.firstChild.style.cssText = 'position:absolute;left:-23px;top:-24px;width:60px;height:60px;border-radius:50%;border:4px solid #fff;box-shadow:0 0 0 2px rgba(0,0,0,.25),0 0 14px rgba(0,0,0,.35);box-sizing:border-box;opacity:0';
    c.lastChild.style.transformOrigin = '7px 4px';
    document.documentElement.appendChild(c);
  }
  c.style.transform = `translate(${mx - 7}px,${my - 4}px)`;
  c.lastChild.style.transform = `scale(${press ? 0.84 : 1})`;
  c.firstChild.style.opacity = rip == null ? 0 : 1 - rip;
  c.firstChild.style.transform = `scale(${0.35 + 1.05 * (rip || 0)})`;
}

// find an element by visible text / aria-label (or css:selector): where it is, and what covers it if something does
function locate(q) {
  const box = (e) => e.getBoundingClientRect();
  const over = (e) => {      // what sits on top of it (parts of the same card, like a preview over its title, don't count)
    const r = box(e), t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    if (!t || e.contains(t) || t.contains(e)) return null;
    let c = e.parentElement; while (c && !c.contains(t)) c = c.parentElement;
    const b = c && c !== document.body && c !== document.documentElement ? box(c) : null;
    return b && b.width * b.height < 0.45 * innerWidth * innerHeight && getComputedStyle(c).position !== 'fixed' ? null : t;
  };
  const onTop = (e) => { const r = box(e), t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !t || e.contains(t) || t.contains(e); };
  const inView = (r) => r.top >= 0 && r.bottom <= innerHeight && r.left >= 0 && r.left < innerWidth;
  let el = null;
  if (q.startsWith('css:')) el = [...document.querySelectorAll(q.slice(4))].find((e) => box(e).width > 4);
  else {
    const norm = (s) => (s || '').replace(/\s+/g, ' ').trim().toLowerCase(), want = norm(q);
    let best = 1e9;
    for (const e of document.querySelectorAll('a,button,[role=button],[role=tab],input,textarea,label,h1,h2,h3,h4,span,p,li,div')) {
      if (e.closest('#__er_cur')) continue;
      const r = box(e); if (r.width < 4 || r.height < 4) continue;
      const t = [norm(e.getAttribute('aria-label')), norm(e.innerText), norm(e.getAttribute('placeholder'))].find((x) => x.includes(want));
      if (!t) continue;
      const st = getComputedStyle(e); if (st.visibility === 'hidden' || st.display === 'none' || +st.opacity === 0) continue;
      const score = (t === want ? 0 : 1000) + t.length + (inView(r) ? (onTop(e) ? 0 : 1500) : 400) + (['A', 'BUTTON'].includes(e.tagName) ? 0 : 5);
      if (score < best) { best = score; el = e; }
    }
  }
  if (!el) return null;
  window.__el = el;
  const r = box(el), t = inView(r) ? over(el) : null;
  return { x: r.left + r.width / 2, y: r.top + Math.min(r.height / 2, innerHeight / 2), inView: inView(r) || (r.height > innerHeight && r.top <= innerHeight / 2 && r.bottom > innerHeight / 2),
    covered: t ? (t.innerText || t.className || t.tagName).toString().trim().slice(0, 60) : null };
}

let page, enc, rec, n = 0, mx = W * 0.62, my = H * 0.7, press = 0, rip = null, wall = 1000 / FPS, debt = 0;

async function frame() {
  const t0 = Date.now(), speed = LIVE ? 1 : Math.min(1, 1000 / FPS / wall);
  await page.evaluate(paint, mx, my, press, rip, speed, S.hide || []).catch(() => {});
  if (LIVE) await sleep(Math.max(0, 1000 / FPS - (Date.now() - t0)));
  else {
    const buf = await page.screenshot({ type: 'jpeg', quality: 95, captureBeyondViewport: false, optimizeForSpeed: true });
    if (!enc.stdin.write(buf)) await new Promise((r) => enc.stdin.once('drain', r));
    wall = 0.8 * wall + 0.2 * (Date.now() - t0);
  }
  n++;
}
const hold = async (ms) => {
  let k = count(ms); const pay = Math.min(debt, Math.floor(k * 0.7)); k -= pay; debt -= pay;   // win back time an extra scroll took
  for (let i = 0; i < k; i++) await frame();
};

// scroll whatever scrolls at that spot (a panel or the page), one picture at a time
async function scrollBy(d, ms, at) {
  const k = count(ms);
  await page.evaluate((x, y, own) => {
    let e = own && window.__el ? window.__el.parentElement : document.elementFromPoint(x, y);
    while (e && e !== document.body && e !== document.documentElement && !(e.scrollHeight > e.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(e).overflowY))) e = e.parentElement;
    window.__scr = e && e !== document.body && e !== document.documentElement ? e : document.scrollingElement; window.__y0 = window.__scr.scrollTop;
  }, mx, my, at === 'element');
  let done = 0, wheel = false;
  for (let i = 1; i <= k; i++) {
    const want = d * ease(i / k);
    if (!wheel) {
      const moved = await page.evaluate((y) => { window.__scr.scrollTo({ top: window.__y0 + y, behavior: 'instant' }); return window.__scr.scrollTop - window.__y0; }, want).catch(() => want);
      if (Math.abs(want) > 60 && Math.abs(moved) < 2 && i < k * 0.6) wheel = true;               // the site steers its own scrolling: use the wheel
      done = moved;
    }
    if (wheel) { await page.mouse.wheel({ deltaY: want - done }); done = want; }
    await frame();
  }
}

async function glide(x, y, ms) {
  const k = count(ms), x0 = mx, y0 = my, bow = Math.min(40, Math.hypot(x - x0, y - y0) * 0.08);   // a slight arc reads as a hand, not a robot
  for (let i = 1; i <= k; i++) {
    const e = ease(i / k); mx = x0 + (x - x0) * e; my = y0 + (y - y0) * e - Math.sin(Math.PI * i / k) * bow;
    await page.mouse.move(mx, my); await frame();
  }
}

async function target(q, ms, press_) {
  let p = await page.evaluate(locate, q);
  if (!p) { await sleep(1500); p = await page.evaluate(locate, q); }                              // it may still be loading
  if (!p) throw new Error(`could not find "${q}" on ${page.url()}`);
  if (!p.inView) { const before = n; await scrollBy(p.y - H / 2, 700, 'element'); debt += n - before; p = await page.evaluate(locate, q) || p; }
  if (p.covered && press_) {                                                                       // a pop-up is in the way: move it out, then look again
    const gone = await page.evaluate(() => { const r = window.__el.getBoundingClientRect(); let c = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      while (c && c !== document.body && getComputedStyle(c).position !== 'fixed') c = c.parentElement;
      if (!c || c === document.body || c.contains(window.__el)) return false; c.style.setProperty('display', 'none', 'important'); return true; });
    if (gone) console.error(`moved a pop-up out of the way: ${p.covered}`);
    p = await page.evaluate(locate, q) || p;
    if (p.covered) throw new Error(`"${q}" is covered by "${p.covered}" on ${page.url()}: add it to "hide", or click something else first`);
  }
  await glide(p.x, p.y, ms || GLIDE);
}

async function click(q, ms, after) {
  await target(q, ms, true);
  await page.evaluate(() => { const a = window.__el && window.__el.closest('a[target]'); if (a) a.removeAttribute('target'); });   // stay in this tab
  await hold(60); press = 1; rip = 0.05; await hold(45); rip = 0.25; await hold(45);
  const moved = page.waitForNavigation({ waitUntil: 'load', timeout: 900 }).catch(() => {});
  await page.mouse.click(mx, my); press = 0;
  if (!LIVE) { await moved; await page.waitForNetworkIdle({ idleTime: 300, timeout: 3500 }).catch(() => {}); }   // loading time isn't filmed
  const k = count(after || 700);
  for (let i = 0; i < k; i++) { rip = i < 4 ? 0.45 + 0.18 * i : null; await frame(); }
  rip = null;
}

const browser = await puppeteer.launch({
  executablePath: CHROME, headless: true, defaultViewport: { width: W, height: H, deviceScaleFactor: 1 },
  args: ['--autoplay-policy=no-user-gesture-required', '--hide-scrollbars', '--mute-audio', `--window-size=${W},${H}`, '--lang=en-US'],
});
try {
  page = await browser.newPage();
  if (S.scheme) await page.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: S.scheme }]);   // "light" or "dark"
  await page.evaluateOnNewDocument(COPY);
  if (!LIVE) await page.evaluateOnNewDocument(CLOCK);
  await page.goto(S.url, { waitUntil: 'networkidle2', timeout: 45000 }).catch(() => {});
  await sleep(1500);
  // a cookie banner: decline it when there is a button for that, otherwise just take it out of the picture
  // (a real mouse click, because some sites ignore a scripted one)
  const no = await page.evaluateHandle(() => [...document.querySelectorAll('button,a,[role=button]')].find((e) => e.getBoundingClientRect().width > 4 && getComputedStyle(e).visibility !== 'hidden' &&
    /^((reject|decline|deny|refuse)( all| optional| non-?essential| additional)?( cookies)?|no,? thanks|(only|use) (necessary|essential)( cookies)?( only)?|necessary( cookies)? only|essential only|continue without accepting)$/i.test((e.innerText || '').trim())));
  if (no.asElement()) { await no.asElement().click().catch(() => {}); await sleep(700); }
  await page.evaluate(() => {
    let left = false;
    for (const e of document.querySelectorAll('div,section,aside,dialog,form')) {
      const st = getComputedStyle(e);
      if (/fixed|sticky/.test(st.position) && st.display !== 'none' && /cookie|consent/i.test(e.innerText || '') && (e.innerText || '').length < 1500) { left = true; e.style.setProperty('display', 'none', 'important'); }
    }
    if (left) for (const e of [document.documentElement, document.body]) if (/hidden|clip/.test(getComputedStyle(e).overflowY)) e.style.setProperty('overflow', 'auto', 'important');
  });
  await sleep(500);
  const far = Math.min(5000, (S.steps || []).reduce((a, s) => a + Math.max(0, s.scroll || 0), 0));   // load pictures further down before filming
  if (far) { for (let y = 0; y <= far; y += 600) { await page.evaluate((y) => scrollTo({ top: y, behavior: 'instant' }), y); await sleep(250); } await page.evaluate(() => scrollTo({ top: 0, behavior: 'instant' })); await sleep(600); }
  if (S.zoom) { await page.evaluate((z) => { document.documentElement.style.zoom = z; }, S.zoom); await sleep(500); }   // bigger text at the same size
  await page.mouse.move(mx, my);
  if (LIVE) { await page.evaluate(paint, mx, my, 0, null, 1, S.hide || []); rec = await page.screencast({ path: out, format: 'mp4', fps: FPS, quality: 18 }); }
  else enc = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(FPS), '-i', '-', '-vf', 'scale=in_range=full:out_range=tv,format=yuv420p,crop=trunc(iw/2)*2:trunc(ih/2)*2',
    '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-g', String(FPS), '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  await hold(HEAD);
  for (const s of S.steps || []) {
    if (s.wait) await hold(s.wait);
    else if (s.scroll) await scrollBy(s.scroll, s.ms || 1800);
    else if (s.move) await target(s.move, s.ms);
    else if (s.hover) { await target(s.hover, s.ms); await hold(s.rest || 500); }
    else if (s.reveal) { const p = await page.evaluate(locate, s.reveal); if (!p) throw new Error(`could not find "${s.reveal}" on ${page.url()}`); await scrollBy(p.y - H / 2, s.ms || 900, 'element'); }
    else if (s.click) await click(s.click, s.ms, s.after);
    else if (s.type) {
      if (s.into) await click(s.into, s.ms, 150);
      for (const ch of s.type) { await page.keyboard.type(ch); await hold(70); }
    }
  }
  if (goal) while (n < goal) await frame();
  else await hold(TAIL);
  if (LIVE) await rec.stop();
  else { enc.stdin.end(); await new Promise((r) => enc.on('close', r)); }
  console.log(JSON.stringify({ ok: true, out, viewport: [W, H], frames: n, seconds: +(n / FPS).toFixed(2), pace: +(S.seconds ? written / (S.seconds * 1000) : 1).toFixed(2), late: goal ? Math.max(0, n - goal) : 0, last_page: page.url() }));
} finally {
  await browser.close();
}
