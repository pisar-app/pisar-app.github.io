#!/usr/bin/env node
// Проверка вёрстки после сборки: один headless Chrome проходит страницы сайта на нескольких ширинах и ищет
//   hscroll  горизонтальную прокрутку страницы;
//   overflow текст, вылезающий из кнопки или заголовка (scrollWidth > clientWidth, дети за краем кнопки);
//   row      кнопки в одном ряду разной высоты, значки магазинов в одном блоке разной ширины (больше 2 px);
//   header   элемент шапки ближе 16 px к правому краю экрана или за ним (шапка fixed, прокрутку не даёт);
//   asym     несимметричный внутренний отступ у кнопки (слева и справа разница больше 2 px);
//   gap      пустое место по вертикали между соседними видимыми блоками больше порога;
//   cover    кнопка, ссылка, поле, строка текста или выноска тура закрыта другим видимым элементом (страница листается
//            экранами, в каждой точке проверяется, что сверху сам элемент; в «туре» каждая глава отдельно, выноски
//            после увеличения не должны налезать друг на друга).
// Зависимостей нет: свой маленький сервер для папки сайта и Chrome DevTools Protocol через встроенный WebSocket (Node 22+).
// Запуск из корня сайта:  node tools/layout_check.mjs [--widths=360,375] [--pages=/,/ru/pro/] [--max=20] [--cover=375,1280]
// Код выхода 1, если нашлись ошибки. Chrome и сервер закрываются в любом случае.
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { readFileSync, existsSync, statSync, readdirSync, mkdtempSync, rmSync } from 'node:fs';
import { join, extname, relative, sep } from 'node:path';
import { tmpdir } from 'node:os';

const ROOT = process.cwd();
const arg = (k, d) => { const a = process.argv.find(x => x.startsWith(`--${k}=`)); return a ? a.slice(k.length + 3) : d; };
const WIDTHS = arg('widths', '360,375,414,570,768,1024,1280,1440').split(',').map(Number);
const MAX = Number(arg('max', '25'));
const COVER = arg('cover', '375,1280').split(',').map(Number);  // наложения: страница листается целиком, поэтому две ширины (телефон и ПК)
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
// Порог пустоты: на телефоне 64 px (секция 32 + 32), на планшете 112, на ПК 144 (секция 64 + 64 и поля карточек)
const GAP = w => (w < 768 ? 64 : w < 1100 ? 112 : 144);

// ---------- страницы ----------
const SKIP_DIRS = new Set(['.git', '.worktrees', 'tools', 'assets', 'node_modules', '_src']);
function listPages(dir = ROOT, out = []) {
  for (const n of readdirSync(dir)) {
    const p = join(dir, n);
    if (statSync(p).isDirectory()) { if (!SKIP_DIRS.has(n)) listPages(p, out); }
    else if (n === 'index.html') out.push('/' + relative(ROOT, dir).split(sep).filter(Boolean).map(s => s + '/').join(''));
  }
  return out.sort();
}
const PAGES = arg('pages', '') ? arg('pages', '').split(',') : listPages();

// ---------- сервер ----------
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png', '.svg': 'image/svg+xml',
  '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.txt': 'text/plain' };
const server = createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]);
  let f = join(ROOT, p);
  if (!f.startsWith(ROOT)) { res.writeHead(403); return res.end(); }
  if (existsSync(f) && statSync(f).isDirectory()) f = join(f, 'index.html');
  if (!existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': TYPES[extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' });
  res.end(readFileSync(f));
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}`;

// ---------- Chrome ----------
const profile = mkdtempSync(join(tmpdir(), 'pisar-layout-'));
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run',
  '--no-default-browser-check', '--disable-gpu', '--hide-scrollbars', '--mute-audio', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let closed = false;
function cleanup() {
  if (closed) return; closed = true;
  try { chrome.kill('SIGTERM'); } catch {}
  try { server.close(); } catch {}
  setTimeout(() => { try { rmSync(profile, { recursive: true, force: true }); } catch {} }, 300);
}
process.on('exit', cleanup);
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => { cleanup(); process.exit(130); });

const wsUrl = await new Promise((resolve, reject) => {
  let buf = '';
  const t = setTimeout(() => reject(new Error('Chrome не ответил за 20 с')), 20000);
  chrome.stderr.on('data', d => { buf += d; const m = buf.match(/DevTools listening on (ws:\/\/\S+)/); if (m) { clearTimeout(t); resolve(m[1]); } });
  chrome.on('exit', c => reject(new Error('Chrome закрылся, код ' + c)));
});
const ws = new WebSocket(wsUrl);
await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
let seq = 0; const pending = new Map(); const waiters = [];
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { const { resolve, reject } = pending.get(m.id); pending.delete(m.id); m.error ? reject(new Error(m.error.message)) : resolve(m.result); }
  else if (m.method) for (const w of [...waiters]) if (w.method === m.method && (!w.session || w.session === m.sessionId)) { waiters.splice(waiters.indexOf(w), 1); w.resolve(m.params); }
};
const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
  const id = ++seq; pending.set(id, { resolve, reject }); ws.send(JSON.stringify({ id, method, params, sessionId }));
});
const once = (method, session, ms = 15000) => new Promise(resolve => {
  const w = { method, session, resolve }; waiters.push(w);
  setTimeout(() => { const i = waiters.indexOf(w); if (i >= 0) { waiters.splice(i, 1); resolve(null); } }, ms);
});

const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
const { sessionId: S } = await send('Target.attachToTarget', { targetId, flatten: true });
await send('Page.enable', {}, S);
await send('Runtime.enable', {}, S);

// ---------- проверка внутри страницы ----------
function pageCheck(GAPMAX) {
  const W = innerWidth, out = [];
  const css = e => getComputedStyle(e);
  // placed: элемент занимает место (прозрачный до прокрутки тоже: он проявится); shown: ещё и не прозрачный
  const placed = (e, op) => { const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false;
    for (let x = e; x && x !== document.documentElement; x = x.parentElement) { const c = css(x); if (c.display === 'none' || c.visibility === 'hidden' || (op && c.opacity === '0')) return false; } return true; };
  const shown = e => placed(e, true);
  const name = e => { const t = (e.innerText || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 30);
    return e.tagName.toLowerCase() + (e.classList.length ? '.' + [...e.classList].slice(0, 2).join('.') : '') + (t ? ` «${t}»` : ''); };
  const Y = r => Math.round(r.top + scrollY);

  // hscroll
  const sw = document.documentElement.scrollWidth;
  if (sw > W + 1) {
    const wide = [...document.body.querySelectorAll('*')].filter(e => { const r = e.getBoundingClientRect(); return r.right > W + 1 && r.width > 0 && css(e).position !== 'fixed'; })
      .filter(e => !e.parentElement || e.parentElement.getBoundingClientRect().right <= W + 1).slice(0, 3).map(name);
    out.push(['hscroll', `ширина ${sw} > ${W}: ${wide.join(', ')}`]);
  }
  // header: шапка закреплена (fixed), прокрутку страницы не даёт, поэтому отдельно: всё в ней не ближе 16 px к правому краю
  for (const e of document.querySelectorAll('header.hd .hd-bar > *')) { const r = e.getBoundingClientRect();
    if (r.width > 0 && css(e).display !== 'none' && r.right > W - 16 + 0.5) out.push(['header', `${name(e)}: правый край ${Math.round(r.right)} при ширине ${W} (нужно поле 16 px)`]); }
  const BTN = '.sbtn,.btn,a.getbtn,button:not(.burger):not(.lbtn):not(.tbtn),.badge,summary';
  const buttons = [...document.querySelectorAll(BTN)].filter(shown);
  // overflow
  for (const e of [...buttons, ...[...document.querySelectorAll('h1,h2,h3')].filter(shown)]) {
    const cs = css(e);
    if (e.scrollWidth > e.clientWidth + 1 && cs.overflowX !== 'auto' && cs.overflowX !== 'scroll') { out.push(['overflow', `${name(e)} у ${Y(e.getBoundingClientRect())}: текст ${e.scrollWidth} > ${e.clientWidth}`]); continue; }
    if (e.matches(BTN)) {
      const r = e.getBoundingClientRect();
      const kid = [...e.querySelectorAll('*')].find(k => { const q = k.getBoundingClientRect(); return q.width > 0 && (q.right > r.right + 0.5 || q.left < r.left - 0.5); });
      if (kid) out.push(['overflow', `${name(e)} у ${Y(r)}: ${name(kid)} за краем кнопки`]);
    }
  }
  // row: кнопки одной группы на одной высоте
  const groups = new Map();
  for (const e of buttons.filter(e => e.matches('.sbtn,.btn'))) {
    const box = e.closest('.sbadges,.cta,.btns,.hero-cta') || e.parentElement;
    const k = box; if (!groups.has(k)) groups.set(k, []); groups.get(k).push(e);
  }
  for (const [, list] of groups) {
    if (list.length < 2) continue;
    const rows = new Map();
    for (const e of list) { const t = Math.round(e.getBoundingClientRect().top); const k = [...rows.keys()].find(x => Math.abs(x - t) < 4) ?? t; if (!rows.has(k)) rows.set(k, []); rows.get(k).push(e); }
    const all = list.map(e => e.getBoundingClientRect());
    const ws_ = all.map(r => Math.round(r.width)), hs = all.map(r => Math.round(r.height));
    if (list.every(e => e.matches('.sbtn')) && (Math.max(...ws_) - Math.min(...ws_) > 2 || Math.max(...hs) - Math.min(...hs) > 1))  // значки в блоке одной ширины и высоты
      out.push(['row', `${list.length} значка магазинов у ${Y(all[0])}: ширины ${[...new Set(ws_)].join('/')}, высоты ${[...new Set(hs)].join('/')}`]);
    else for (const [, row] of rows) {
      if (row.length < 2) continue;
      const rr = row.map(e => e.getBoundingClientRect()), w2 = rr.map(r => Math.round(r.width)), h2 = rr.map(r => Math.round(r.height));
      if (Math.max(...h2) - Math.min(...h2) > 1)
        out.push(['row', `${row.map(name).join(' | ')} у ${Y(rr[0])}: ширины ${w2.join('/')}, высоты ${h2.join('/')}`]);
    }
  }
  // asym: содержимое кнопки по центру её внутреннего поля
  for (const e of buttons.filter(e => e.matches('.sbtn,.btn,a.getbtn'))) {
    const r = e.getBoundingClientRect(), cs = css(e);
    const rects = [];
    const walk = n => { for (const c of n.childNodes) {
      if (c.nodeType === 3 && c.textContent.trim()) { const g = document.createRange(); g.selectNodeContents(c); rects.push(...g.getClientRects()); }
      else if (c.nodeType === 1 && shown(c)) { if (c.children.length || /^(IMG|SVG|svg|I|SPAN)$/.test(c.tagName) && !c.childNodes.length) rects.push(c.getBoundingClientRect()); walk(c); } } };
    walk(e);
    if (!rects.length) continue;
    const L = Math.min(...rects.map(q => q.left)), R = Math.max(...rects.map(q => q.right));
    const l = L - r.left - parseFloat(cs.borderLeftWidth), rt = r.right - R - parseFloat(cs.borderRightWidth);
    if (Math.abs(l - rt) > 2) out.push(['asym', `${name(e)} у ${Y(r)}: слева ${Math.round(l)}, справа ${Math.round(rt)}`]);
  }
  // gap: вертикальные промежутки между видимыми блоками (шапка и закреплённое не в счёт; «тур» целиком один блок)
  const iv = [];
  const hd = document.querySelector('header.hd');
  const top0 = hd && css(hd).position === 'fixed' ? hd.getBoundingClientRect().bottom + scrollY : 0;
  iv.push([0, top0, hd || document.body]);
  const tour = document.querySelector('.tour'); if (tour && shown(tour)) { const r = tour.getBoundingClientRect(); iv.push([r.top + scrollY, r.bottom + scrollY, tour]); }
  const skip = e => (hd && hd.contains(e)) || (tour && tour.contains(e));
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: n => n.textContent.trim() ? 1 : 2 });
  for (let n; (n = tw.nextNode());) { const p = n.parentElement; if (!p || skip(p) || !placed(p)) continue;
    // строка текста по высоте строки (line-height), а не только букв: межстрочный интервал не пустота
    const lh = parseFloat(css(p).lineHeight);
    const g = document.createRange(); g.selectNodeContents(n);
    for (const q of g.getClientRects()) if (q.width > 0) { const d = lh > q.height ? (lh - q.height) / 2 : 0; iv.push([q.top + scrollY - d, q.bottom + scrollY + d, p]); } }
  for (const e of document.body.querySelectorAll('img,svg,video,canvas,input,select,textarea,iframe,picture,*')) {
    if (skip(e)) continue;
    const isMedia = /^(IMG|svg|VIDEO|CANVAS|INPUT|SELECT|TEXTAREA|IFRAME|PICTURE)$/.test(e.tagName);
    let boxy = false;
    if (!isMedia) { const c = css(e); const r = e.getBoundingClientRect(); if (r.width >= W * 0.98 || r.width < 8) continue;
      boxy = c.position === 'sticky' || (c.backgroundColor !== 'rgba(0, 0, 0, 0)' && c.backgroundColor !== 'transparent') || c.backgroundImage !== 'none' || (parseFloat(c.borderTopWidth) + parseFloat(c.borderBottomWidth) + parseFloat(c.borderLeftWidth)) > 0 || c.boxShadow !== 'none'; }
    if (!isMedia && !boxy) continue;
    if (css(e).position === 'fixed' || !placed(e)) continue;
    const r = e.getBoundingClientRect();
    // закреплённый (sticky) блок при прокрутке проходит до низа родителя: весь путь занят
    const pr = css(e).position === 'sticky' && e.parentElement ? e.parentElement.getBoundingClientRect().bottom : r.bottom;
    iv.push([r.top + scrollY, Math.max(r.bottom, pr) + scrollY, e]);
  }
  iv.sort((a, b) => a[0] - b[0]);
  let end = iv[0][1], last = iv[0][2];
  const where = e => { const s = e.closest('section,footer,main,header,.hero,.legal') ; return (s && s !== e ? (s.id ? s.tagName.toLowerCase() + '#' + s.id : s.tagName.toLowerCase() + (s.classList.length ? '.' + s.classList[0] : '')) + ' › ' : '') + name(e).slice(0, 40); };
  for (const [a, b, e] of iv.slice(1)) {
    if (a - end > GAPMAX) out.push(['gap', `${Math.round(a - end)} px между ${where(last)} и ${where(e)} (y ${Math.round(end)})`]);
    if (b >= end) { end = b; last = e; }
  }
  return out;
}

// ---------- наложения (асинхронно: страница листается) ----------
async function coverCheck() {
  const W = innerWidth, H = innerHeight, out = [], seen = new Set();
  const css = e => getComputedStyle(e);
  const shown = e => { const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false;
    for (let x = e; x && x !== document.documentElement; x = x.parentElement) { const c = css(x); if (c.display === 'none' || c.visibility === 'hidden' || parseFloat(c.opacity) < 0.05) return false; } return true; };
  const name = e => { const t = (e.innerText || e.getAttribute('aria-label') || e.getAttribute('data-src') || '').trim().replace(/\s+/g, ' ').slice(0, 30);
    return e.tagName.toLowerCase() + (e.classList.length ? '.' + [...e.classList].slice(0, 2).join('.') : '') + (t ? ` «${t}»` : ''); };
  const frame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const hd = document.querySelector('header.hd');
  const fixedTop = () => { let b = 0; for (const e of document.querySelectorAll('header.hd,.lhint')) if (shown(e) && css(e).position === 'fixed') b = Math.max(b, e.getBoundingClientRect().bottom); return b; };
  const INTER = 'a[href],button,input,select,textarea,summary,.sbtn,img.tour-pop';
  const targets = () => { const set = new Set([...document.querySelectorAll(INTER)]);
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: n => n.textContent.trim() ? 1 : 2 });
    for (let n; (n = tw.nextNode());) if (n.parentElement && !/^(SCRIPT|STYLE|NOSCRIPT|TITLE)$/.test(n.parentElement.tagName)) set.add(n.parentElement);
    return [...set].filter(e => !(hd && hd.contains(e)) && css(e).position !== 'fixed'); };
  const pts = e => {  // точки внутри: у текста середины строк, у остального середина и четыре точки на четверти от краёв
    const own = [...e.childNodes].filter(c => c.nodeType === 3 && c.textContent.trim());
    if (own.length && !e.matches(INTER)) { const p = []; for (const c of own) { const g = document.createRange(); g.selectNodeContents(c);
      for (const q of g.getClientRects()) if (q.width > 4) p.push([q.left + q.width / 2, q.top + q.height / 2], [q.left + 2, q.top + q.height / 2], [q.right - 2, q.top + q.height / 2]); } return p; }
    const rs = [...e.getClientRects()].filter(q => q.width > 4);  // ссылка в тексте на две строки: каждая строка отдельно, пустое место рядом не в счёт
    if (rs.length > 1) return rs.map(q => [q.left + q.width / 2, q.top + q.height / 2]);
    const r = e.getBoundingClientRect(), p = [[.5, .5], [.25, .25], [.75, .25], [.25, .75], [.75, .75]].map(([a, b]) => [r.left + r.width * a, r.top + r.height * b]);
    if (e.matches('img.tour-pop')) for (let x = r.left + 3; x < r.right - 2; x += 2) for (const b of [.3, .5, .7]) p.push([x, r.top + r.height * b]);  // выноска: частая сетка, узкие полосы тоже ловятся
    return p; };
  const test = (e, top) => {
    if (seen.has(e) || !shown(e) || css(e).pointerEvents === 'none') return;
    const dt = e.closest('details'); if (dt && !dt.open && !e.closest('summary')) return;  // текст закрытого ответа не нарисован
    const r = e.getBoundingClientRect(); if (r.top < top || r.bottom > H || r.left < 0 || r.right > W) return;
    seen.add(e);
    for (const [x, y] of pts(e)) {
      if (y < top || y > H) continue;
      const h = document.elementFromPoint(x, y);
      if (!h || h === e || e.contains(h) || !shown(h)) continue;
      if (h.contains(e)) { if (css(h).pointerEvents !== 'none') { out.push(['cover', `${name(e)} у ${Math.round(r.top + scrollY)}: сверху рисуется часть ${name(h)} (рамка, ::before/::after)`]); break; } continue; }
      out.push(['cover', `${name(e)} у ${Math.round(r.top + scrollY)}: закрыт ${name(h)}`]); break;
    }
  };
  // тур: каждая глава отдельно, выноски после увеличения
  const tour = document.querySelector('.tour');
  if (tour && shown(tour)) {
    const dots = [...tour.querySelectorAll('.tour-dots button')];
    tour.scrollIntoView(); await frame();
    for (let i = 0; i < dots.length; i++) {
      dots[i].click(); await sleep(900);  // выноски встают за 0,5 с после задержки
      const pops = [...tour.querySelectorAll('.tour-ch.on .tour-pop')].filter(shown);
      for (let a = 0; a < pops.length; a++) for (let b = a + 1; b < pops.length; b++) {
        const p = pops[a].getBoundingClientRect(), q = pops[b].getBoundingClientRect();
        const ix = Math.min(p.right, q.right) - Math.max(p.left, q.left), iy = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
        if (ix > 0 && iy > -4) out.push(['cover', `тур, глава ${i + 1}: ${name(pops[a])} и ${name(pops[b])} ${iy > 0 ? 'налезают друг на друга на ' + Math.round(iy) : 'ближе 4'} px`]);
      }
      const top = fixedTop();
      for (const e of targets()) if (tour.contains(e)) { seen.delete(e); test(e, top); }
    }
    for (const e of tour.querySelectorAll('*')) seen.add(e);
  }
  // остальная страница: экран за экраном
  const step = Math.max(200, H - 140);
  for (let y = 0; ; y += step) {
    scrollTo(0, y); await frame();
    const top = fixedTop();
    for (const e of targets()) test(e, top);
    if (y + H >= document.documentElement.scrollHeight) break;
  }
  scrollTo(0, 0);
  return out;
}

// ---------- прогон ----------
const found = [];
const t0 = Date.now();
for (const w of WIDTHS) {
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: 800, deviceScaleFactor: 1, mobile: w < 768 }, S);
  for (const p of PAGES) {
    const load = once('Page.loadEventFired', S);
    await send('Page.navigate', { url: BASE + p }, S);
    await load;
    await new Promise(r => setTimeout(r, 350));
    const r = await send('Runtime.evaluate', { expression: `(${pageCheck})(${GAP(w)})`, returnByValue: true }, S);
    if (r.exceptionDetails) { found.push(['error', w, p, r.exceptionDetails.exception?.description?.split('\n')[0] || 'ошибка скрипта']); continue; }
    for (const [k, msg] of r.result.value) found.push([k, w, p, msg]);
    if (!COVER.includes(w)) continue;
    const c = await send('Runtime.evaluate', { expression: `(${coverCheck})()`, awaitPromise: true, returnByValue: true }, S);
    if (c.exceptionDetails) { found.push(['error', w, p, c.exceptionDetails.exception?.description?.split('\n')[0] || 'ошибка скрипта']); continue; }
    for (const [k, msg] of c.result.value) found.push([k, w, p, msg]);
  }
}
cleanup();

// ---------- отчёт ----------
const by = {};
for (const f of found) (by[f[0]] ||= []).push(f);
const NAMES = { hscroll: 'горизонтальная прокрутка', overflow: 'текст за краем', row: 'разный размер в ряду', asym: 'несимметричный отступ', gap: 'пустота по вертикали', cover: 'наложение', error: 'ошибка проверки', header: 'шапка за краем' };
console.log(`layout_check: ${PAGES.length} стр. × ${WIDTHS.length} ширин, ${Math.round((Date.now() - t0) / 1000)} с, ошибок ${found.length}`);
for (const k of Object.keys(by)) {
  console.log(`\n${NAMES[k] || k}: ${by[k].length}`);
  for (const [, w, p, m] of by[k].slice(0, MAX)) console.log(`  ${String(w).padStart(4)} ${p}  ${m}`);
  if (by[k].length > MAX) console.log(`  … ещё ${by[k].length - MAX}`);
}
process.exitCode = found.length ? 1 : 0;
