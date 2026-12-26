/* Puts the words, picture, playlists and links of an old video on its new version, on the owner's own Studio pages. It presses the page's own
   buttons and fills its own fields. Used on 27 December 2026 for 23 films and 28 Shorts. It never answers YouTube's questions about children,
   paid promotion or altered content. How to use it: docs/studio-upload/README.md, "A new version of a video that is online". */
(() => {
const W = ms => new Promise(r => setTimeout(r, ms));
const until = async (test, s = 15) => { for (let k = 0; k < s * 5; k++) { const x = test(); if (x) return x; await W(200); } return null; };
const seen = e => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
const btn = (label, within) => [...(within || document).querySelectorAll('ytcp-button, button')].filter(b => seen(b) && b.innerText.trim() === label).pop();
const set = (el, text) => { el.focus(); const r = document.createRange(); r.selectNodeContents(el); const s = getSelection(); s.removeAllRanges(); s.addRange(r); document.execCommand('insertText', false, text); el.dispatchEvent(new Event('input', {bubbles: true})); };
const box = q => document.querySelector(q + ' #textbox');
const text = q => box(q).innerText.replace(/\u00a0/g, ' ').replace(/\n+$/, '');
const id = () => location.pathname.split('/')[2];
const tags = () => [...document.querySelectorAll('ytcp-free-text-chip-bar ytcp-chip')].map(c => c.innerText.trim());
const NEW = JSON.parse(localStorage.getItem('swMap') || '{}');
const more = async () => { const b = await until(() => [...document.querySelectorAll('#toggle-button, ytcp-button')].find(x => seen(x) && /^show (more|less)$/i.test(x.innerText.trim())), 10); if (b && /more/i.test(b.innerText)) { b.click(); await until(() => document.querySelector('ytcp-free-text-chip-bar input'), 8); await W(500); } };
const ready = async () => { const ok = await until(() => box('#title-textarea') && box('#title-textarea').innerText.trim() && document.querySelector('ytcp-video-metadata-visibility'), 25); if (ok) await W(700); return ok; };
const visible = () => document.querySelector('ytcp-video-metadata-visibility').innerText.replace(/\s+/g, ' ').replace('Visibility', '').trim();
/* the playlists, with their ticks */
const listTrigger = () => document.querySelector('ytcp-video-metadata-playlists ytcp-dropdown-trigger');
const openLists = async () => { const t = listTrigger(); t.scrollIntoView({block: 'center'}); (t.querySelector('[role=button]') || t).click(); const d = await until(() => [...document.querySelectorAll('ytcp-playlist-dialog, tp-yt-paper-dialog')].find(x => seen(x) && x.querySelector('[role=checkbox]') && btn('Done', x)), 10); await W(600); return d; };
const rows = d => [...d.querySelectorAll('[role=checkbox]')].filter(seen).map(c => { let p = c; for (let k = 0; k < 10 && p && !p.innerText.trim(); k++) p = p.parentElement; return [p ? p.innerText.trim().split('\n')[0] : '', c]; });
const S = window.sw = {
  W, until, seen, btn, text, tags, visible, NEW,
  /* on the page of the old video */
  async read() { if (!await ready()) return 'not ready'; await more(); const o = {t: text('#title-textarea'), d: text('#description-textarea'), tags: tags(), v: visible()}; const now = listTrigger() ? listTrigger().innerText.replace(/\s+/g, ' ').trim() : ''; o.lists = []; if (now && !/^Select/.test(now)) { const d = await openLists(); if (d) { o.lists = rows(d).filter(([, c]) => c.getAttribute('aria-checked') === 'true').map(([n]) => n); btn('Done', d).click(); await W(500); } } localStorage.setItem('sw:' + id(), JSON.stringify(o)); return id() + ' | ' + o.t.slice(0, 60) + ' | ' + o.d.length + ' | tags ' + o.tags.length + ' | ' + o.lists.join(', ') + ' | ' + o.v; },
  /* what has to change in a description: the voice, and links to videos that have a new version */
  words(d) { let x = d.replace(/ \((Kokoro|Piper|Chatterbox|Kyutai)[^)]*open[- ]source[^)]*\)/gi, '').replace(/\nVoice: [^\n]*/g, ''); for (const [a, b] of Object.entries(NEW)) x = x.split(a).join(b); return x; },
  async tick(names) { const d = await openLists(); if (!d) return 'no playlists'; const got = []; for (const [n, c] of rows(d)) if (names.includes(n)) { if (c.getAttribute('aria-checked') !== 'true') c.click(); await W(250); got.push(n + (c.getAttribute('aria-checked') === 'true' ? ' yes' : ' NO')); } btn('Done', d).click(); await W(600); return got.join(', '); },
  async thumb(name) { const c = await caches.open('sw'); const r = await c.match('/sw/' + name + '.jpg'); if (!r) return 'no picture ' + name; const f = new File([await r.blob()], name + '.jpg', {type: 'image/jpeg'}); const i = document.querySelector('ytcp-thumbnail-uploader input[type=file], ytcp-thumbnails-compact-editor-uploader input[type=file], #file-loader'); if (!i) return 'no place for a picture'; const dt = new DataTransfer(); dt.items.add(f); i.files = dt.files; i.dispatchEvent(new Event('change', {bubbles: true})); await W(2500); return 'picture ' + [...document.querySelectorAll('ytcp-thumbnail-editor img, ytcp-thumbnails-compact-editor img, ytcp-thumbnail-uploader img')].map(x => x.naturalWidth + 'x' + x.naturalHeight).slice(0, 3).join(' '); },
  /* on the page of the new version; the Return key has to follow, it turns the typed tags into tags */
  async write(old, picture) { if (!await ready()) return 'not ready'; const o = JSON.parse(localStorage.getItem('sw:' + old) || 'null'); if (!o) return 'nothing read for ' + old; if (NEW[old] !== id()) return 'WRONG PAGE ' + id(); await more(); set(box('#title-textarea'), o.t); set(box('#description-textarea'), S.words(o.d)); const out = []; if (picture) out.push(await S.thumb(old)); if (o.lists.length) out.push(await S.tick(o.lists)); const have = tags(); const rest = o.tags.filter(t => !have.includes(t)); if (rest.length) { const i = document.querySelector('ytcp-free-text-chip-bar input'); i.focus(); document.execCommand('insertText', false, rest.join(',') + ','); i.dispatchEvent(new Event('input', {bubbles: true})); } return out.join(' | ') + ' | press Return'; },
  async see(name) { if (visible().toLowerCase() === name.toLowerCase()) return visible(); const v = document.querySelector('ytcp-video-metadata-visibility'); v.scrollIntoView({block: 'center'}); (v.querySelector('#select-button, ytcp-icon-button, [role=button]') || v).click(); const r = await until(() => [...document.querySelectorAll('tp-yt-paper-radio-button[name="' + name.toUpperCase() + '"]')].find(seen), 8); if (!r) return 'no such choice'; await W(300); r.click(); await W(500); const d = btn('Done'); if (!d) return 'no Done'; d.click(); await W(900); return visible(); },
  async save() { const b = await until(() => { const x = btn('Save'); return x && x.getAttribute('aria-disabled') !== 'true' && !x.hasAttribute('disabled') ? x : null; }, 12); if (!b) return 'nothing to save'; b.click(); const ok = await until(() => [...document.querySelectorAll('tp-yt-paper-toast')].some(t => /Changes saved/.test(t.innerText)) || (btn('Save') && (btn('Save').getAttribute('aria-disabled') === 'true' || btn('Save').hasAttribute('disabled'))), 20); await W(700); const bad = [...document.querySelectorAll('ytcp-form-input-container[invalid], .error-short, ytcp-uploads-review-section')].filter(seen).map(x => x.innerText.trim().slice(0, 80)).filter(Boolean).join(' / '); return (ok ? 'saved' : 'NOT SAVED') + (bad ? ' ' + bad : ''); },
  /* compares the page with what was meant */
  async finish(old, how) { const o = JSON.parse(localStorage.getItem('sw:' + old)); await W(600); const t = tags(); const right = {title: text('#title-textarea') === o.t, text: text('#description-textarea') === S.words(o.d), tags: t.length + '/' + o.tags.length}; if (!right.title || !right.text) return 'NOT RIGHT, not saved: ' + JSON.stringify(right); const v = how ? await S.see(how) : visible(); const s = await S.save(); return [id(), JSON.stringify(right), v, s].join(' | '); },
};
})();

(() => {
const S = window.sw, W = S.W, until = S.until, seen = S.seen;
const FILM = JSON.parse(localStorage.getItem('swFilm') || '{}');   // id: title, the public films
const OLD = JSON.parse(localStorage.getItem('swOldT') || '{}');    // title of a film that is gone: id of the new one
const key = t => t.replace(/ \| Fatal Flaws$/, '').replace(/[^a-z0-9]/gi, '').toLowerCase();
const byTitle = Object.fromEntries(Object.entries(FILM).map(([i, t]) => [key(t), i]));
const idOf = c => (c.innerHTML.match(/\/vi(?:_webp)?\/([\w-]{11})\//) || [])[1];
const short = t => t.replace(/[^\w\s'-]/g, ' ').split(/\s+/).slice(0, 5).join(' ');
/* "From our full video: TITLE" and its address, for the film that is online now */
S.links = d => { let x = d; for (const [a, b] of Object.entries(S.NEW)) x = x.split(a).join(b);
  x = x.replace(/From our full video: [^\n]*\nhttps:\/\/youtu\.be\/([\w-]{11})/g, (m, i) => FILM[i] ? 'From our full video: ' + FILM[i] + '\nhttps://youtu.be/' + i : m);
  x = x.split('\n').map(l => { const m = l.match(/^(.*full video: )(.*)$/i), i = m && OLD[m[2].trim()]; return i ? m[1] + FILM[i] + '\nhttps://youtu.be/' + i : l; }).join('\n');
  return x.replace(/From our full video: ([^\n]*)\n(?!https:\/\/youtu)/g, (m, t) => byTitle[key(t.trim())] ? m + 'https://youtu.be/' + byTitle[key(t.trim())] + '\n' : m); };
const words = S.words; S.words = d => S.links(words(d)).trim();
const pick = async (film, w) => { const i = await until(() => [...document.querySelectorAll('#search-yours')].find(seen), 10); if (!i) return 'no search'; await W(500); i.focus(); i.select(); document.execCommand('insertText', false, w); i.dispatchEvent(new Event('input', {bubbles: true})); const c = await until(() => [...document.querySelectorAll('ytcp-entity-card')].filter(seen).find(x => idOf(x) === film), 12); if (!c) return 'not offered'; c.click(); await W(1500); return 'ok'; };
/* the related video of a Short */
S.relate = async f => { const P = document.querySelector('ytcp-shorts-content-links-picker'); if (!P || !FILM[f]) return 'no place, or unknown film'; P.scrollIntoView({block: 'center'}); await W(300); const t = P.querySelector('ytcp-dropdown-trigger'); (t.querySelector('[role=button]') || t).click(); const r = await pick(f, short(FILM[f])); return r + ' ' + document.querySelector('ytcp-shorts-content-links-picker').innerText.replace(/\s+/g, ' ').trim(); };
/* a Short that stays: only its link and the line about the film */
S.relink = async f => { await until(() => document.querySelector('#title-textarea #textbox') && document.querySelector('#title-textarea #textbox').innerText.trim() && document.querySelector('ytcp-shorts-content-links-picker'), 20); await W(700); const d = S.text('#description-textarea'), n = S.links(d); if (n !== d) { S.put('#description-textarea', n); await W(300); if (S.text('#description-textarea') !== n) return 'TEXT NOT RIGHT'; } return (n !== d ? 'text changed | ' : 'text same | ') + await S.relate(f) + ' | ' + S.visible() + ' | ' + await S.save(); };
S.put = (q, text) => { const el = document.querySelector(q + ' #textbox'); el.focus(); const r = document.createRange(); r.selectNodeContents(el); const s = getSelection(); s.removeAllRanges(); s.addRange(r); document.execCommand('insertText', false, text); el.dispatchEvent(new Event('input', {bubbles: true})); };
/* a new Short, after `write` and the Return key */
S.done = async (old, film) => await S.relate(film) + ' || ' + await S.finish(old, 'Public');
/* end screen: take it from another film (`src`), then choose the next film; save with the button at the top right */
S.end = async (src, w) => { const e = await until(() => document.querySelector('#endscreen-editor-link'), 20); await W(800); (e.querySelector('[role=button]') || e).click(); const b = await until(() => [...document.querySelectorAll('ytcp-button')].find(x => x.innerText.trim() === 'Import from video' && seen(x)), 20); if (!b) return 'it has an end screen already'; await W(800); b.click(); return await pick(src, w); };
S.endFilm = async f => { const k = [...document.querySelectorAll('ytve-endscreen-editor-video-element-options yt-icon')].find(b => /edit$/.test(b.getAttribute('icon') || '')); if (!k) return 'no pencil'; k.click(); return await pick(f, short(FILM[f])) + ' ' + document.querySelector('#choose-video').innerText.replace(/\s+/g, ' '); };
/* on /video/ID/translations: takes the machine's translations of an old title away, one language after the other (about 1.6 s each) */
const rows = () => [...document.querySelectorAll('ytgn-video-translation-row')], cell = r => [...r.querySelectorAll('td')].find(t => /metadata/.test(t.className)), has = r => cell(r) && /Published|Draft/.test(cell(r).innerText);
S.left = () => rows().filter(has).length;
S.wipe = async (sec = 43) => { const t0 = Date.now(); await until(() => rows().length, 15); await W(900); let n = 0, bad = 0; while (Date.now() - t0 < sec * 1000 - 7000 && bad < 4) { const r = rows().find(has); if (!r) break; for (const e of ['pointerenter', 'mouseenter', 'mouseover']) { r.dispatchEvent(new MouseEvent(e, {bubbles: true})); r.firstElementChild.dispatchEvent(new MouseEvent(e, {bubbles: true})); } const b = await until(() => r.querySelector('ytcp-icon-button[aria-label="Title and Description Actions Menu"]'), 3); if (!b) { bad++; continue; } b.click(); const it = await until(() => [...document.querySelectorAll('tp-yt-paper-item')].filter(seen).find(e => e.innerText.trim() === 'Delete'), 4); if (!it) { bad++; continue; } it.click(); const d = await until(() => S.btn('Delete'), 4); if (!d) { bad++; continue; } d.click(); if (await until(() => !r.isConnected || !has(r), 8)) n++; else bad++; await W(200); } return 'deleted ' + n + ', left ' + S.left(); };
})();
'swap ready';
