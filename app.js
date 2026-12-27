{
  const $ = id => document.getElementById(id);
  const artes = JSON.parse($('dados').textContent), corpo = document.body;
  const aceso = $('aceso'), plana = $('plana'), camada = $('camada'), led = $('led'), palco = $('palco');
  const tiles = [...document.querySelectorAll('.todas a')];
  const calmo = matchMedia('(prefers-reduced-motion: reduce)');
  const espera = ms => new Promise(r => setTimeout(r, ms));
  let atual = 0, pedido = 0, ligado = true;

  const carrega = src => { const im = new Image(); im.src = src; return im.decode().catch(() => {}); };
  const arquivo = (a, tipo) => `img/${a.id}-${tipo}.webp`;
  const tipoAtual = () => corpo.dataset.vista === 'pc' ? 'pc' : 'arte';

  function pisca() {
    for (const im of [aceso, plana]) {
      im.classList.remove('liga');
      void im.offsetWidth;
      im.classList.add('liga');
    }
  }

  function escreve(a) {
    document.title = `${a.nome} | Artes do gabinete`;
    $('nome').textContent = a.nome;
    $('desc').textContent = a.desc;
    $('origem').innerHTML = a.origem;              // texto do proprio site, com o link da licenca
    $('conta').textContent = `${artes.indexOf(a) + 1} de ${artes.length}`;
    $('baixa').hidden = !a.mb;
    $('baixa').href = `arte/${a.id}.jpg`;
    $('baixa').textContent = `Baixar em 300 dpi (${a.mb} MB)`;
    tiles.forEach((t, k) => artes[k] === a ? t.setAttribute('aria-current', 'true') : t.removeAttribute('aria-current'));
  }

  // apaga os LEDs, troca a folha no escuro e acende de novo
  async function mostra(i) {
    const vez = ++pedido, a = artes[i];
    atual = i;
    escreve(a);
    corpo.dataset.led = 'trocando';
    await Promise.all([carrega(arquivo(a, tipoAtual())), espera(calmo.matches ? 0 : 220)]);
    if (vez !== pedido) return;
    aceso.src = arquivo(a, 'pc');
    aceso.alt = `${a.nome} na lateral do gabinete, com os LEDs acesos`;
    plana.src = arquivo(a, 'arte');
    plana.alt = `${a.nome}, arte plana`;
    camada.src = arquivo(a, 'mini');
    corpo.style.setProperty('--luz', a.luz);
    corpo.dataset.led = ligado ? 'aceso' : 'apagado';
    if (ligado) pisca();
    for (const p of [1, -1]) carrega(arquivo(artes[(i + p + artes.length) % artes.length], tipoAtual()));
  }

  const anda = p => {
    const i = (atual + p + artes.length) % artes.length;
    history.replaceState(null, '', '#' + artes[i].id);
    mostra(i);
  };
  const daUrl = () => artes.findIndex(a => a.id === location.hash.slice(1));

  function liga(v) {
    ligado = v;
    led.setAttribute('aria-checked', String(v));
    corpo.dataset.led = v ? 'aceso' : 'apagado';
    if (v) pisca();
  }
  async function vista(v) {
    if (v === 'plana') await carrega(plana.src);   // so mostra depois de carregar
    corpo.dataset.vista = v;
    document.querySelectorAll('.vista button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.vista === v)));
  }

  $('ant').addEventListener('click', () => anda(-1));
  $('prox').addEventListener('click', () => anda(1));
  led.addEventListener('click', () => { if (!ligado) vista('pc'); else if (corpo.dataset.vista === 'plana') vista('pc'); liga(!ligado); });
  document.querySelectorAll('.vista button').forEach(b => b.addEventListener('click', () => vista(b.dataset.vista)));

  document.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    if (e.key === 'ArrowLeft') anda(-1);
    else if (e.key === 'ArrowRight') anda(1);
  });

  let x0 = null, y0 = 0;
  const cena = document.querySelector('.cena');
  cena.addEventListener('touchstart', e => { x0 = e.touches.length === 1 ? e.touches[0].clientX : null; y0 = e.touches[0].clientY; }, { passive: true });
  cena.addEventListener('touchend', e => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
    x0 = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) anda(dx < 0 ? 1 : -1);
  }, { passive: true });

  tiles.forEach((t, i) => t.addEventListener('click', e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
    e.preventDefault();
    history.pushState(null, '', '#' + artes[i].id);
    if (!ligado) liga(true);
    mostra(i);
    scrollTo({ top: 0, behavior: calmo.matches ? 'instant' : 'smooth' });
  }));
  addEventListener('popstate', () => { const i = daUrl(); if (i >= 0 && i !== atual) mostra(i); });

  const manda = $('manda');
  manda.addEventListener('click', async () => {
    const a = artes[atual], url = location.origin + location.pathname + '#' + a.id;
    if (navigator.share && matchMedia('(pointer: coarse)').matches) {
      navigator.share({ title: a.nome, url }).catch(() => {});
      return;
    }
    try { await navigator.clipboard.writeText(url); manda.textContent = 'Link copiado'; }
    catch { manda.textContent = 'Não deu para copiar'; }
    setTimeout(() => { manda.textContent = 'Compartilhar'; }, 2000);
  });

  const copia = $('copia');
  copia.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText($('comandos').textContent); copia.textContent = 'Copiado'; }
    catch { getSelection().selectAllChildren($('comandos')); copia.textContent = 'Selecionado'; }
    setTimeout(() => { copia.textContent = 'Copiar'; }, 2000);
  });

  const ini = daUrl();
  if (ini > 0) mostra(ini); else { escreve(artes[0]); document.title = 'Artes do gabinete'; }
}
