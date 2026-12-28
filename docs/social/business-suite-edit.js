// Helpers for "Edit published post" in Meta Business Suite. The page keeps a new text only after a real click into the box.
window.fbWait = ms => new Promise(r => setTimeout(r, ms));
window.fbSeen = e => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
window.fbUntil = async (f, s) => { for (let i = 0; i < s * 4; i++) { let v; try { v = f(); } catch (e) { v = null; } if (v) return v; await fbWait(250); } return null; };
window.fbBox = () => [...document.querySelectorAll('[contenteditable=true]')].filter(fbSeen)[0];
window.fbPlain = s => s.replace(/\s+/g, ' ').trim();
window.fbShut = why => { const r = document.createElement('div'); r.style.cssText = 'position:fixed;inset:0;z-index:2147483647;background:#a00;color:#fff;font:24px sans-serif;padding:40px'; r.textContent = 'STOP: ' + why; document.body.appendChild(r); return 'STOP ' + why; };
window.fbMid = e => { const b = e.getBoundingClientRect(); return [Math.round(b.x + b.width / 2), Math.round(b.y + b.height / 2)]; };
window.fbText = async (key, kind) => JSON.parse(await (await (await caches.open('so')).match('/so/posts3.json')).text())[key][kind];
window.fbStart = async (key, secs) => {
  if (!await fbUntil(() => /Edit published post/.test(document.body.innerText) && fbBox(), 15)) return fbShut('no edit page');
  if (secs && !new RegExp('0:' + secs + ' secs|' + secs).test(document.body.innerText)) return fbShut('another video for ' + key);
  fbBox().scrollIntoView({block: 'center'}); await fbWait(900);
  const b = fbBox().getBoundingClientRect();
  if (!(b.left < 380 && b.right > 380 && b.top < 300 && b.bottom > 288)) return fbShut('box is elsewhere ' + [b.left, b.top, b.right, b.bottom].map(Math.round));
  return [key, 'old text: ' + fbPlain(fbBox().innerText).slice(0, 40)];
};
window.fbReady = async (key, kind) => {
  const t = await fbText(key, kind), b = fbBox(); b.focus();
  document.execCommand('selectAll'); await fbWait(200);
  const d = new DataTransfer(); d.setData('text/plain', t); b.dispatchEvent(new ClipboardEvent('paste', {clipboardData: d, bubbles: true, cancelable: true})); await fbWait(1500);
  const same = fbPlain(fbBox().innerText) === fbPlain(t), p = [...document.querySelectorAll('[role=button],button')].filter(fbSeen).filter(e => e.innerText.trim() === 'Publish'), at = p.length === 1 ? fbMid(p[0]) : [0, 0];
  const free = p.length === 1 && p[0].getAttribute('aria-disabled') !== 'true' && !p[0].disabled;
  const shown = fbPlain(document.body.innerText).split(fbPlain(t).slice(0, 30)).length - 1;
  if (!same || !free || Math.abs(at[0] - 626) > 14 || Math.abs(at[1] - 558) > 9) return fbShut(JSON.stringify([key, same, free, at, shown]));
  return [key, 'ready', t.length, 'seen ' + shown + ' times'];
};
window.fbSaved = async () => { const r = await fbUntil(() => !/Edit published post/.test(document.body.innerText) || /has been|was updated|couldn.t|error/i.test(document.body.innerText), 20); await fbWait(500); return [!!r, location.pathname, (fbPlain(document.body.innerText).match(/.{0,40}(has been|was updated|couldn.t|went wrong).{0,60}/i) || [''])[0]]; };
