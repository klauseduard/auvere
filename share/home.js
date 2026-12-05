(async () => {
  const st = document.createElement('style');
  st.textContent = `.top,.panel,#lbls,.vctl,#crumb,#note,#card,#gl,#est{display:none!important}
    html,body{height:1400px;overflow:hidden}.main{display:block!important}
    .stage{position:fixed!important;inset:0;width:2240px!important;height:1400px!important}`;
  document.head.appendChild(st);
  window.dispatchEvent(new Event('resize'));
  await new Promise(r => setTimeout(r, 2500));
  const c = document.querySelector('#stage canvas'); return JSON.stringify([c.width, c.height]);
})()
