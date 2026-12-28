// Helpers for Facebook's own "Edit reel" page: text and AI label in one go. "Boost post" stands right below the label and must stay off.
window.frWait = ms => new Promise(r => setTimeout(r, ms));
window.frSeen = e => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
window.frUntil = async (f, s) => { for (let i = 0; i < s * 4; i++) { let v; try { v = f(); } catch (e) { v = null; } if (v) return v; await frWait(250); } return null; };
window.frPlain = s => s.replace(/\s+/g, ' ').trim();
window.frShut = why => { const r = document.createElement('div'); r.style.cssText = 'position:fixed;inset:0;z-index:2147483647;background:#a00;color:#fff;font:24px sans-serif;padding:40px'; r.textContent = 'STOP: ' + why; document.body.appendChild(r); return 'STOP ' + why; };
window.frHere = e => { const b = e.getBoundingClientRect(), y = b.y + b.height / 2; return b.width > 0 && y > 0 && y < innerHeight; };
window.frVideo = () => [...document.querySelectorAll('video')].filter(frHere).find(x => x.duration > 1);
window.frBox = () => [...document.querySelectorAll('[contenteditable=true][role=textbox]')].filter(frSeen).find(e => /Describe your reel/i.test((e.getAttribute('aria-label') || '') + (e.getAttribute('aria-placeholder') || '')));
window.frSwitch = name => [...document.querySelectorAll('[role=switch],input[type=checkbox]')].filter(e => new RegExp('^' + name).test(frPlain(e.innerText || e.getAttribute('aria-label') || '')))[0];
window.frOn = e => String(e.getAttribute('aria-checked') ?? e.checked) === 'true';
window.frText = async (key, kind) => JSON.parse(await (await (await caches.open('so')).match('/so/posts3.json')).text())[key][kind];
window.frStart = async (key, secs) => {
  const v = await frUntil(frVideo, 15);
  if (!v || Math.abs(v.duration - secs) > 0.12) return frShut('other video for ' + key + ': ' + (v && v.duration));
  const more = await frUntil(() => [...document.querySelectorAll('[aria-haspopup=menu]')].filter(frHere).filter(e => /^More options$/i.test(e.getAttribute('aria-label') || ''))[0], 8);
  if (!more) return frShut('no menu button: ' + [...document.querySelectorAll('[aria-haspopup=menu]')].filter(frSeen).map(e => e.getAttribute('aria-label')).join('|'));
  more.click();
  const edit = await frUntil(() => { const m = [...document.querySelectorAll('[role=menuitem],[role=menu] [role=button]')].filter(frSeen).filter(e => e.innerText.trim() === 'Edit reel'); return m.length === 1 && m[0]; }, 8);
  if (!edit) return frShut('no Edit reel'); edit.click();
  if (!await frUntil(() => frBox() && frSwitch('Add AI label'), 15)) return frShut('no edit page');
  const w = await frUntil(frVideo, 10); if (!w || Math.abs(w.duration - secs) > 0.12) return frShut('the edit page has another video: ' + (w && w.duration));
  await frWait(1200); const b = frBox().getBoundingClientRect();
  if (!(b.left < 200 && b.right > 200 && b.top < 230 && b.bottom > 175)) return frShut('box is elsewhere ' + [b.left, b.top, b.right, b.bottom].map(Math.round));
  return [key, Math.round(v.duration * 100) / 100, 'old: ' + frPlain(frBox().innerText).slice(0, 40), 'label ' + frOn(frSwitch('Add AI label'))];
};
window.frReady = async (key, kind) => {
  const t = await frText(key, kind), b = frBox(); b.focus();
  if (frPlain(b.innerText) !== frPlain(t)) {
    document.execCommand('selectAll'); await frWait(200);
    const d = new DataTransfer(); d.setData('text/plain', t); b.dispatchEvent(new ClipboardEvent('paste', {clipboardData: d, bubbles: true, cancelable: true})); await frWait(1500);
  }
  const ai = frSwitch('Add AI label'); if (!frOn(ai)) { ai.click(); await frWait(900); }
  const save = [...document.querySelectorAll('[role=button]')].filter(frSeen).filter(e => e.innerText.trim() === 'Save'), r = save.length ? save[0].getBoundingClientRect() : {x: 0, y: 0, width: 0, height: 0};
  const at = [Math.round(r.x + r.width / 2), Math.round(r.y + r.height / 2)], boost = frSwitch('Boost post');
  const s = {same: frPlain(frBox().innerText) === frPlain(t), label: frOn(frSwitch('Add AI label')), boost: boost ? frOn(boost) : 'none', free: save.length === 1 && save[0].getAttribute('aria-disabled') !== 'true', at};
  if (!s.same || !s.label || s.boost === true || !s.free || Math.abs(at[0] - 256) > 60 || Math.abs(at[1] - 575) > 8) return frShut(key + JSON.stringify(s));
  return [key, 'ready', t.length, JSON.stringify(s)];
};
window.frSaved = async () => { const ok = await frUntil(() => !frBox(), 35); await frWait(1500); return [ok ? 'saved' : 'STILL OPEN', location.pathname, frPlain(document.body.innerText).match(/AI info|AI label|AI content/i)?.[0] || '']; };
