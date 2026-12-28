/* after a film went public: its address in the text of a Short, and the film as the Short's related video. Needs swap.js. */
(() => {
  const S = window.sw, W = ms => new Promise(r => setTimeout(r, ms));
  const until = async (t, s = 15) => { for (let k = 0; k < s * 5; k++) { let x; try { x = t(); } catch (e) { x = null; } if (x) return x; await W(200); } return null; };
  const FILM = JSON.parse(localStorage.getItem('swFilm') || '{}');
  S.lead = async f => {
    if (!await until(() => document.querySelector('#title-textarea #textbox').innerText.trim() && document.querySelector('ytcp-shorts-content-links-picker'), 20)) return 'page not ready';
    await W(700); const d = S.text('#description-textarea'), line = 'From our full video: ' + FILM[f] + '\nhttps://youtu.be/' + f; let n = d;
    if (!d.includes('youtu.be/' + f)) {
      if (/From our full video: [^\n]*/.test(d)) n = d.replace(/From our full video: [^\n]*(\nhttps:\/\/youtu\.be\/\S+)?/, () => line);
      else if (d.includes('\nSubscribe for the next case.')) n = d.replace('\nSubscribe for the next case.', () => '\n' + line + '\nSubscribe for the next case.');
      else if (d.includes('\n\nSources')) n = d.replace('\n\nSources', () => '\n\n' + line + '\n\nSources');
      else return 'NO PLACE for the line';
      S.put('#description-textarea', n); await W(400); if (S.text('#description-textarea') !== n) return 'TEXT NOT RIGHT';
    }
    const t = document.querySelector('#title-textarea #textbox').innerText.trim().slice(0, 40), r = await S.relate(f);
    return [t, n !== d ? 'line in' : 'text same', r.slice(0, 120), String(S.visible()).slice(0, 40), n.length + ' letters', await S.save()].join(' | ');
  };
})();
'lead ready';
