/* Regression playthrough of the game, run in a browser page with the game loaded.
   It plays all eight rounds to the end (with one deliberate wrong answer where wrong answers have their own
   code), opens the side views, cards, photos, glossary and statistics, and after each step records script
   errors, elements that stick out of their box, clipped buttons and sideways scrolling.
   Each stage stays under 20 seconds, so a driver can await them one at a time. With the driver of the
   nethack-illuminated project, for example:
     python3 ../nethack-illuminated/tools/drive.py --settle 4 --size 390x800 --mobile \
       --do "eval:$(cat tools/regress.js)" --do 'eval:T.run("intro")' ... --do 'eval:T.run("res")' \
       --do 'save:report.json:T.report()' shot.png http://127.0.0.1:8480/
   Stages, in order: intro r1 r2 r3 r4 r5 hx reg mine ee stats res. */
window.T = (() => {
  const $ = q => document.querySelector(q);
  const S = ms => new Promise(r => setTimeout(r, ms));
  const errs = [], rep = [];
  addEventListener('error', e => errs.push('error: ' + e.message));
  addEventListener('unhandledrejection', e => errs.push('rejection: ' + e.reason));
  const ce = console.error.bind(console);
  console.error = (...a) => { errs.push('console.error: ' + a.join(' ')); ce(...a); };
  const lbl = id => { const b = $('.lbl[data-id="' + id + '"]'); if (!b) throw new Error('no label ' + id); b.click(); };
  const tab = k => $('#tab-' + k).click();
  const shown = q => { const e = $(q); return e && !e.hidden; };
  const desc = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : '') + ' "' + (el.textContent || '').trim().slice(0, 28) + '"';
  function chk(tag) {
    const issues = [];
    if (document.documentElement.scrollWidth > innerWidth + 1) issues.push('page scrolls sideways: ' + document.documentElement.scrollWidth + ' > ' + innerWidth);
    const roots = [...document.querySelectorAll('#panel>section:not([hidden]), .modal:not([hidden]) .box, #card:not([hidden]), #gl:not([hidden])')];
    for (const r of roots) {
      const rr = r.getBoundingClientRect();
      for (const el of r.querySelectorAll('p,li,h2,h3,.btn,.ctl,.slot,.rows,.key,.gauge,.cap,.yr,.claim,.seg,.meter,figure,ul,.pv,.cal,.calm')) {
        if (el.closest('.tblw,#s2sync')) continue;
        const b = el.getBoundingClientRect();
        if (!b.width || !b.height) continue;
        if (b.right > rr.right + 1.5 || b.left < rr.left - 1.5) issues.push('sticks out: ' + desc(el) + ' ' + Math.round(b.left) + '–' + Math.round(b.right) + ' in ' + Math.round(rr.left) + '–' + Math.round(rr.right));
        if (el.matches('.btn') && el.scrollWidth > el.clientWidth + 1) issues.push('clipped button: ' + desc(el));
      }
    }
    rep.push({ tag, issues: [...new Set(issues)].slice(0, 6), errors: errs.length });
  }
  const stages = {
    async intro() {
      $('#noteok').click(); await S(400); chk('intro');
      const t = $('section[data-m="uuri"] .term'); t.click(); await S(250); chk('glossary pop-up'); document.body.click(); await S(150);
      lbl('nurgakivi'); await S(900); chk('cornerstone card');
      lbl('esp'); await S(900); chk('filter card with photo');
      $('#cardph .pv').click(); await S(400); if (!shown('#photo')) errs.push('photo viewer did not open'); chk('photo viewer'); $('#phx').click(); await S(200);
    },
    async r1() {
      tab('r1'); await S(900);
      lbl('stack'); await S(500);   // one wrong answer
      const P = [['tsyklon', 'tuhalukk', 'lining', 'kolle'], ['tsyklon', 'bpwall', 'aph', 'esp', 'bag', 'stack'], ['lining', 'turbine']];
      for (let s = 0; s < 3; s++) {
        for (const id of P[s]) { lbl(id); await S(150); }
        chk('round 1, stream ' + (s + 1));
        if (shown('#r1next')) { $('#r1next').click(); await S(600); }
      }
    },
    async r2() {
      tab('r2'); await S(900);
      lbl('turbine'); await S(500);   // one wrong answer
      const A = ['bundle', 'lining', 'bundle', 'pipe', 'gaskaik', 'sh'];
      for (let i = 0; i < 6; i++) { lbl(A[i]); await S(700); chk('round 2, fault ' + (i + 1)); if (i < 5) { $('#r2next').click(); await S(700); } }
    },
    async r3() {
      tab('r3'); await S(900);
      $('#stages button[data-i="3"]').click(); await S(200);   // one wrong answer
      for (let i = 0; i < 5; i++) { $('#stages button[data-i="' + i + '"]').click(); await S(700); }
      chk('round 3, stages');
      for (let g = 0; g < 3; g++) {
        for (let w = 0; w < 20 && !$('#gb' + g); w++) await S(100);
        const r = $('#gr' + g); r.value = String(10 + g * 9); r.dispatchEvent(new Event('input')); $('#gb' + g).click(); await S(600);
      }
      chk('round 3, guesses');
    },
    async r4() {
      tab('r4'); await S(1200);
      $('#q1 button[data-i="1"]').click(); $('#q2 button[data-i="2"]').click(); await S(100); $('#leak').click(); await S(1300); chk('round 4');
    },
    async r5() {
      tab('r5'); await S(800);
      document.querySelectorAll('#claims .claim').forEach((li, i) => li.querySelector('button[data-a="' + (i % 2) + '"]').click());
      await S(800); chk('round 5');
    },
    async hx() {
      tab('hx'); await S(1600);
      $('#hxgo').click(); await S(3500); $('#hxeye').click(); await S(800); chk('heat exchanger, shift running');
      $('#hxstop').click(); await S(1500); chk('heat exchanger, stopped');
      lbl('dtube'); await S(900); chk('heat exchanger card');
    },
    async reg() {
      tab('reg'); await S(1600);
      const Q = [['karjaar', 'kaev'], ['aheraine'], ['oli'], ['pumpla', 'tuhavali'], ['viru'], ['hej']];
      for (const ids of Q) { for (const id of ids) { lbl(id); await S(450); } chk('round 7, question'); if (shown('#r7next')) { $('#r7next').click(); await S(900); } }
      $('#r7opts button[data-i="1"]').click(); await S(500); chk('round 7, last question');
      lbl('eej'); await S(900); chk('round 7, photo card');
    },
    async mine() {
      $('#under').click(); await S(1600);
      for (const id of ['mkiht', 'mvaring', 'mvesi', 'mkaev', 'maher']) { lbl(id); await S(500); }
      chk('mine view');
    },
    async ee() {
      tab('ee'); await S(1600);
      for (let q = 0; q < 5; q++) { $('#r8opts button[data-i="0"]').click(); await S(600); chk('round 8, question ' + (q + 1)); if (shown('#r8next')) { $('#r8next').click(); await S(900); } }
      for (const b of document.querySelectorAll('#r8hrs button')) { b.click(); await S(400); }
      $('#swA').click(); await S(400); $('#swE').click(); await S(400); chk('round 8, switches');
      lbl('epussi'); await S(700); chk('Estlink card'); $('#cardph .pv').click(); await S(400); chk('Estlink photo'); $('#phx').click(); await S(200);
      lbl('ivmaa'); await S(1400); if ($('#panel>section:not([hidden])').dataset.m !== 'reg') errs.push('county link did not open Ida-Virumaa');
    },
    async stats() {
      $('[data-stat]').click(); await S(500); chk('availability statistics');
      $('#stats .box').scrollTop = 99999; await S(300); chk('availability statistics, bottom');
      $('#stats .term').click(); await S(300); chk('glossary in statistics');
      document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })); await S(200);
      $('[data-stat2]').click(); await S(700); chk('system statistics');
      $('#stats2 .box').scrollTop = 99999; await S(300); chk('system statistics, bottom');
      $('#st2x').click(); await S(200);
    },
    async res() {
      tab('res'); await S(600); chk('results');
    },
    report() {
      return JSON.stringify({ errs, scores: [...document.querySelectorAll('[id^="sc-"]')].map(e => e.id.slice(3) + ' ' + e.textContent).join(', '), total: $('#tot').textContent, live: ($('#live') || {}).textContent || '', rep });
    }
  };
  return { run: async k => { try { await stages[k](); return k + ' ok, errors so far ' + errs.length; } catch (e) { errs.push('stage ' + k + ': ' + e.message); return k + ' FAILED: ' + e.message; } }, report: stages.report };
})(); 'ready'
