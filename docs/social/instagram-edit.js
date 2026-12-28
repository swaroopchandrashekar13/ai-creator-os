// Helpers for Instagram's "Edit info" dialog on /p/CODE/. Loaded as a blob script, because the page forbids eval.
(() => {
  const w = ms => new Promise(r => setTimeout(r, ms));
  const seen = e => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
  const dlg = () => [...document.querySelectorAll('[role=dialog]')].filter(seen).pop();
  const btn = (r, t) => [...r.querySelectorAll('button,[role=button]')].filter(seen).filter(e => e.innerText.trim() === t);
  const until = async (f, s) => { for (let i = 0; i < s * 5; i++) { let v; try { v = f(); } catch (e) { v = null; } if (v) return v; await w(200); } return null; };
  const box = () => { const d = dlg(); return d && [...d.querySelectorAll('[contenteditable=true],textarea')].filter(seen)[0]; };
  const text = () => { const b = box(); return b.value !== undefined ? b.value : b.innerText; };
  const count = () => { const m = dlg().innerText.match(/([\d,]+)\s*\/\s*2,200/); return m ? +m[1].replace(',', '') : -1; };
  const sw = () => [...dlg().querySelectorAll('[role=switch],input[type=checkbox]')].find(x => /AI label/.test(x.getAttribute('aria-label') || ''));
  const on = () => String(sw().getAttribute('aria-checked') ?? sw().checked) === 'true';
  const squash = s => s.replace(/\s+/g, ' ').trim();
  window.igWait = w;
  // What the page itself shows: beginning of the caption, and whether it says that AI was used.
  window.igSee = () => { const t = squash(document.body.innerText); return [location.pathname.slice(3, -1), /AI (content|info)/.test(t), (t.match(/fatalflawsdocs (?!AI|Original|•)(.{0,70})/) || [])[1] || 'NO CAPTION']; };
  // Opens the dialog and waits for the old caption: pressing "Done" before it is there saves an empty one.
  window.igOpen = async () => {
    const m = await until(() => document.querySelector('svg[aria-label="More Options"],svg[aria-label="More options"]'), 12);
    m.closest('[role=button],button').click();
    const e = await until(() => { const b = btn(dlg(), 'Edit'); return b.length === 1 && b[0]; }, 6);
    if (!e) throw new Error('no Edit');
    e.click();
    if (!await until(() => /Edit info/.test(dlg().innerText) && box() && sw(), 10)) throw new Error('no Edit info');
    await until(() => text().trim().length > 5, 4);
    return [count(), squash(text()).slice(0, 60), on()];
  };
  // Puts the caption in (null keeps the old one), switches the label on, and says what is there now. Saves nothing.
  window.igFill = async (caption) => {
    if (caption !== null && (squash(text()) !== squash(caption) || count() < 20)) {
      const b = box();
      b.focus(); await w(200);
      if (b.value !== undefined) { b.select(); document.execCommand('insertText', false, caption); }
      else {
        document.execCommand('selectAll'); await w(200);
        const d = new DataTransfer(); d.setData('text/plain', caption);
        b.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true }));
      }
      await w(900);
    }
    if (!on()) { sw().click(); await w(900); }
    const same = caption === null ? null : squash(text()) === squash(caption);
    return { same, count: count(), want: caption === null ? null : caption.length, label: on(), start: squash(text()).slice(0, 40), end: squash(text()).slice(-40) };
  };
  window.igDone = async () => {
    btn(dlg(), 'Done')[0].click();
    const ok = await until(() => !dlg() || !/Edit info|Saving/.test(dlg().innerText), 15);
    await w(800);
    return ok ? (dlg() ? squash(dlg().innerText).slice(0, 80) : 'saved') : 'still open';
  };
  // Instagram's page sends the caption only after a real click has taken the focus out of the box. So the script opens
  // and fills, the browser tool clicks into the box and on "Done", and this log says what was really sent.
  window.igHook = () => {
    window.igSent = [];
    const send = XMLHttpRequest.prototype.send, open = XMLHttpRequest.prototype.open;
    XMLHttpRequest.prototype.open = function (m, u) { this.igUrl = String(u); return open.apply(this, arguments); };
    XMLHttpRequest.prototype.send = function (b) {
      if (/edit_media/.test(this.igUrl || '')) {
        let o = {}; try { o = JSON.parse(b); } catch (e) { o = Object.fromEntries(new URLSearchParams(b)); }
        const row = { caption: (o.caption_text || '').length }; window.igSent.push(row);
        this.addEventListener('load', () => { row.status = this.status; row.kept = /"caption":\{/.test(String(this.responseText || '')); });
      }
      return send.apply(this, arguments);
    };
  };
  const centre = e => { const b = e.getBoundingClientRect(); return [Math.round(b.x + b.width / 2), Math.round(b.y + b.height / 2)]; };
  const near = (a, b) => Math.abs(a[0] - b[0]) < 14 && Math.abs(a[1] - b[1]) < 9;
  const shut = why => { const r = document.createElement('div'); r.style.cssText = 'position:fixed;inset:0;z-index:2147483647;background:#a00;color:#fff;font:24px sans-serif;padding:40px'; r.textContent = 'STOP: ' + why; document.body.appendChild(r); return { stop: why }; };
  window.igStart = async (key) => {
    const p = JSON.parse(localStorage.getItem('soT:cap.json'))[key];
    if (!p || location.pathname !== '/p/' + p.code + '/') return shut('wrong page for ' + key);
    igHook();
    const before = await igOpen();
    const b = box().getBoundingClientRect();
    if (!(b.left < 780 && b.right > 780 && b.top < 260 && b.bottom > 215)) return shut('box is elsewhere ' + [b.left, b.top, b.right, b.bottom].map(Math.round));
    return before;
  };
  window.igReady = async (key, kind) => {
    const p = JSON.parse(localStorage.getItem('soT:cap.json'))[key];
    const f = await igFill(p[kind]);
    const at = centre(btn(dlg(), 'Done')[0]);
    if (!f.same || f.count !== f.want || !f.label || !near(at, [964, 110])) return shut(JSON.stringify([f, at]));
    return [key, f.count, 'ready'];
  };
  window.igSaved = async () => { const ok = await until(() => igSent.length && igSent[0].status, 12); await w(500); return [ok ? 'sent' : 'NOT SENT', JSON.stringify(igSent), !!dlg()]; };
  // All of it for one post; refuses to save when the caption or the label isn't as wanted.
  window.igFix = async (key, kind) => {
    const all = JSON.parse(localStorage.getItem('soT:cap.json'));
    const p = all[key]; if (!p) throw new Error('unknown ' + key);
    if (location.pathname !== '/p/' + p.code + '/') throw new Error('wrong page');
    const before = await igOpen();
    const f = await igFill(kind ? p[kind] : null);
    if (f.same === false || !f.label || f.count < 20) return { stop: true, before, f };
    return { before, f, done: await igDone() };
  };
})();
