// Helpers for posting a finished Short on Instagram, Facebook, Threads and LinkedIn through the owner's own browser, after his yes.
// They give the page's own fields a file and a text and look whether everything is there. The buttons that publish are pressed for real, one by one, never from here.
window.soWait = ms => new Promise(r => setTimeout(r, ms));
window.soSeen = e => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
window.soP = window.soP || {};                                   // name of a piece: its bytes
window.soLoader = () => {                                        // a file input of our own, because the browser tool carries 3.8 MB a call
  let i = document.getElementById('so-piece');
  if (!i) {
    i = document.createElement('input'); i.type = 'file'; i.multiple = true; i.id = 'so-piece'; i.setAttribute('aria-label', 'piece loader');
    i.style.cssText = 'position:fixed;left:8px;top:8px;z-index:2147483647;background:#fff;color:#000;width:200px';
    document.body.appendChild(i);
    i.addEventListener('change', async () => { for (const f of i.files) window.soP[f.name] = await f.arrayBuffer(); });
  }
  i.style.display = ''; return 'loader ready';
};
window.soHold = () => {                                          // a button that opens a file window gives us its input instead: soLast
  if (!window.soClick) {
    window.soClick = HTMLInputElement.prototype.click;
    HTMLInputElement.prototype.click = function () { if (this.type === 'file') { window.soLast = this; return; } return window.soClick.call(this); };
  }
  window.soLast = null; return 'holding';
};
window.soJoin = async (key, n, sha, name) => {                   // the pieces become one file again, and only if it is exactly the right one
  const parts = [];
  for (let k = 0; k < n; k++) { const p = window.soP[`${key}.${String(k).padStart(2, '0')}.bin`]; if (!p) return 'piece ' + k + ' is missing'; parts.push(p); }
  const f = new File(parts, name, {type: 'video/mp4'});
  const h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', await f.arrayBuffer()))].map(b => b.toString(16).padStart(2, '0')).join('');
  if (h !== sha) return 'WRONG FILE ' + h;
  window.soFile = f; return 'joined ' + f.size;
};
window.soGive = i => {
  i = i || window.soLast; if (!i) return 'no input';
  const dt = new DataTransfer(); dt.items.add(window.soFile); i.files = dt.files;
  i.dispatchEvent(new Event('input', {bubbles: true})); i.dispatchEvent(new Event('change', {bubbles: true}));
  return 'given ' + window.soFile.name;
};
window.soPlain = s => s.replace(/\s+/g, ' ').trim();
window.soPaste = (box, t) => {                                   // Meta and Threads take a pasted text
  box.scrollIntoView({block: 'center'}); box.focus();
  const d = new DataTransfer(); d.setData('text/plain', t); box.dispatchEvent(new ClipboardEvent('paste', {clipboardData: d, bubbles: true, cancelable: true}));
};
window.soType = (box, t) => {                                    // LinkedIn doesn't: here line by line, as if typed
  box.focus(); document.execCommand('selectAll');
  t.split('\n').forEach((l, i) => { if (i) document.execCommand('insertParagraph'); if (l) document.execCommand('insertText', false, l); });
};
window.soGuard = (ok, why) => {                                  // if something is wrong, a red sheet lies over the page and the next click on "Post" hits nothing
  document.getElementById('so-guard')?.remove();
  if (!ok) { const g = document.createElement('div'); g.id = 'so-guard'; g.style.cssText = 'position:fixed;inset:0;z-index:2147483646;background:rgba(200,0,0,.25)'; document.body.appendChild(g); }
  return (ok ? 'OK ' : 'STOPPED ') + why;
};
window.soReady = async (key, words, at, label) => {              // text the same, video there, the button where the click will go, and (Threads) the AI label on
  const d = [...document.querySelectorAll('[role=dialog], dialog')].filter(soSeen).pop(); if (!d) return soGuard(false, 'no dialog');
  const box = d.querySelector('[contenteditable=true]'), same = !!box && soPlain(box.innerText) === soPlain(words);
  const b = [...d.querySelectorAll('button, [role=button]')].filter(soSeen).filter(e => e.innerText.trim() === 'Post').pop(), r = b && b.getBoundingClientRect();
  const near = r && Math.hypot(r.left + r.width / 2 - at[0], r.top + r.height / 2 - at[1]) < 16, video = !!d.querySelector('video, [class*=video]');
  const ai = !label || [...d.querySelectorAll('span,div')].some(e => !e.childElementCount && e.textContent.trim() === label);
  return soGuard(same && near && video && ai, `${key} text ${same} video ${video} button ${near} label ${ai}`);
};
window.soLabel = async at => {                                   // "Add AI label" in Edit, on Instagram and on Facebook: brings the switch into view and says where it is
  const el = [...document.querySelectorAll('span,div')].filter(e => !e.childElementCount && e.textContent.trim() === 'Add AI label').pop(); if (!el) return soGuard(false, 'no label row');
  el.scrollIntoView({block: 'center'}); await soWait(900);
  let p = el, s = null; for (let i = 0; i < 9 && p && !s; i++) { p = p.parentElement; s = p && p.querySelector('[role=switch], input[type=checkbox]'); }
  if (!s) return soGuard(false, 'no switch');
  const r = s.getBoundingClientRect(), x = Math.round(r.left + r.width / 2), y = Math.round(r.top + r.height / 2);
  return soGuard(!at || Math.hypot(x - at[0], y - at[1]) < 10, `${s.getAttribute('aria-checked') || s.checked} at ${x},${y}`);
};
