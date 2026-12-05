(async () => {
  const css = `
    .top,.panel,#lbls,.vctl,#crumb,#note,#card,#gl,#est{display:none!important}
    html,body{height:1260px;overflow:hidden}
    body{background-color:var(--paper);background-image:linear-gradient(var(--grid-line) 1px,transparent 1px),linear-gradient(90deg,var(--grid-line) 1px,transparent 1px);background-size:48px 48px}
    .main{display:block!important}
    .stage{position:fixed!important;left:820px;top:0;width:1580px!important;height:1260px!important;background:none!important}
    #sharecard{position:fixed;z-index:5;left:0;top:0;width:900px;height:1260px;padding:150px 0 0 130px;color:var(--ink);font-family:var(--font-display)}
    #sharecard .e{font:600 34px var(--font-mono);letter-spacing:.14em;text-transform:uppercase;color:var(--violet);margin:0 0 34px}
    #sharecard h1{font:800 138px/.95 var(--font-display);letter-spacing:-.035em;margin:0 0 44px}
    #sharecard .s{font:600 58px/1.18 var(--font-display);margin:0}
    #sharefade{position:fixed;left:820px;top:0;width:260px;height:1260px;background:linear-gradient(90deg,var(--paper),color-mix(in srgb,var(--paper) 0%,transparent));pointer-events:none}
    #sharecard .k{position:absolute;left:130px;bottom:130px;display:grid;gap:18px;font:400 34px var(--font-display);list-style:none;margin:0;padding:0}
    #sharecard .k li{display:flex;gap:22px;align-items:center}
    #sharecard .k i{display:inline-block;width:64px;border-top:7px solid currentColor}
    #sharecard .k i.g{border-top-style:dashed}`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  const d = document.createElement('div'); d.id = 'sharecard';
  d.innerHTML = `<p class="e">õppemäng</p><h1>Auvere<br>läheb katki</h1><p class="s">katse mõista,<br>miks jaam seisab</p>
    <ul class="k"><li style="color:var(--violet)"><i></i><span style="color:var(--ink)">ringlev tuhk</span></li>
    <li style="color:var(--amber)"><i class="g"></i><span style="color:var(--ink)">suitsugaas</span></li>
    <li style="color:var(--teal)"><i></i><span style="color:var(--ink)">vesi ja aur</span></li></ul>`;
  document.body.appendChild(d);
  const f = document.createElement('div'); f.id = 'sharefade'; document.body.appendChild(f);
  window.dispatchEvent(new Event('resize'));
  await document.fonts.ready;
  await new Promise(r => setTimeout(r, 2500));
  const c = document.querySelector('#stage canvas');
  return JSON.stringify({canvas: c && [c.width, c.height, c.clientWidth, c.clientHeight]});
})()
