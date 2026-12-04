const $ = (id) => document.getElementById(id);
const painel = $('painel');
const num = (v) => v.toLocaleString('pt-BR');

// Medidas que não têm campo na página: valores padrão do add-on.
const FIXO = { altura_ponta: 0.9, altura_meio: 1.6, espessura: 0.15, pilar_largura: 0.6, quadros: 6, pilar_espessura: 0.08 };
let M = {};

function ler() {
  M = { ...FIXO };
  for (const c of painel.elements) {
    if (c.type === 'checkbox') M[c.name] = c.checked;
    if (c.type !== 'range') continue;
    M[c.name] = +c.value;
    c.parentElement.style.setProperty('--p', `${(c.value - c.min) / (c.max - c.min) * 100}%`);
    c.previousElementSibling.value = num(+c.value) + c.dataset.u;
  }
}

// ---------- Geometria: as mesmas fórmulas de ian_modding/__init__.py ----------

function tesoura(m) {
  const D = m.divisoes, baixo = [], topo = [], barras = [];
  for (let i = 0; i <= D * 2; i++) {
    const x = -m.largura / 2 + i * m.largura / (D * 2);
    const t = 1 - Math.abs(x) / (m.largura / 2);
    const z = m.subida * t;
    baixo.push([x, z]);
    topo.push([x, z + m.altura_ponta + (m.altura_meio - m.altura_ponta) * t]);
  }
  for (let i = 0; i < D * 2; i++) {
    barras.push([baixo[i], baixo[i + 1]], [topo[i], topo[i + 1]]);
    const [perto, longe] = i < D ? [i + 1, i] : [i, i + 1];
    barras.push(Math.abs(perto - D) % 2 === 0 ? [baixo[perto], topo[longe]] : [topo[perto], baixo[longe]]);
  }
  baixo.forEach((b, i) => barras.push([b, topo[i]]));
  return barras;
}

function pilar(m) {
  const e = -m.pilar_largura / 2, d = -e, passo = m.altura / m.quadros;
  const barras = [[[e, 0], [e, m.altura]], [[d, 0], [d, m.altura]]];
  for (let i = 0; i <= m.quadros; i++) barras.push([[e, i * passo], [d, i * passo]]);
  for (let i = 0; i < m.quadros; i++) {
    const [a, b] = i % 2 ? [d, e] : [e, d];
    barras.push([[a, i * passo], [b, (i + 1) * passo]]);
  }
  return barras;
}

// ---------- Desenhos técnicos ----------

const VERDE = 'var(--acento)';
const reta = (x1, y1, x2, y2, cor = VERDE, w = 3) =>
  `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${cor}" stroke-width="${w}" stroke-linecap="round"/>`;
const texto = (x, y, s, a = 'middle') => `<text x="${x}" y="${y}" text-anchor="${a}">${s}</text>`;
function cota(x1, y1, x2, y2) {
  const n = Math.hypot(x2 - x1, y2 - y1) || 1, u = (y2 - y1) / n * 5, v = (x2 - x1) / n * 5;
  const l = (...p) => reta(...p, 'var(--fg)', 1.5);
  return l(x1, y1, x2, y2) + l(x1 - u, y1 + v, x1 + u, y1 - v) + l(x2 - u, y2 + v, x2 + u, y2 - v);
}

const desenhos = {
  'd-tesoura'(W, H) {
    const alto = M.subida + M.altura_meio;
    const k = Math.min((W - 24) / M.largura, (H - 78) / alto);
    const X = (x) => W / 2 + x * k, base = (H + alto * k) / 2 - 8, Y = (z) => base - z * k;
    const l = M.largura / 2;
    let s = tesoura(M).map(([a, b]) => reta(X(a[0]), Y(a[1]), X(b[0]), Y(b[1]), VERDE, Math.max(1.5, M.espessura * k * 0.7))).join('');
    s += cota(X(-l), base + 18, X(l), base + 18) + texto(W / 2, base + 40, `Largura ${num(M.largura)} m`);
    const curto = W < 420, t = Math.min(1, (curto ? 50 : 115) / (l * k));
    s += texto(X(-l), Y(M.altura_ponta + (alto - M.altura_ponta) * t) - 12, `${num(M.altura_ponta)} m${curto ? '' : ' na ponta'}`, 'start');
    s += texto(W / 2, Y(alto) - 14, `${num(M.altura_meio)} m no meio`);
    return s;
  },
  'd-pilar'(W, H) {
    const emPe = H > W, comp = emPe ? H : W;
    const k = Math.min((comp - 34) / M.altura, 74 / M.pilar_largura);
    const ini = (comp - M.altura * k) / 2, c = emPe ? 60 : 44;
    const P = ([x, z]) => emPe ? [c + x * k, H - ini - z * k] : [ini + z * k, c + x * k];
    let s = pilar(M).map(([a, b]) => reta(...P(a), ...P(b), VERDE, Math.max(2, M.pilar_espessura * k * 0.7))).join('');
    const f = M.pilar_largura / 2 + 16 / k;
    s += cota(...P([f, 0]), ...P([f, M.altura]));
    const [x, y] = P([f, M.altura / 2]);
    return s + (emPe ? texto(x + 14, y, `Altura ${num(M.altura)} m`, 'start') : texto(x, y + 24, `Altura ${num(M.altura)} m`));
  },
  'd-terca'(W, H) {
    const k = (H - 70) / 0.12, l = 0.03, h = 0.12, c = 0.012, cx = Math.min(W * 0.42, W - 170), base = H - 42;
    const p = [[-l, 0], [l, 0], [l, h], [-l, h], [-l, h - c], [l - c, h - c], [l - c, c], [-l, c]];
    const X = (x) => cx + x * k, Y = (y) => base - y * k;
    return `<polygon fill="${VERDE}" points="${p.map(([x, y]) => `${X(x)},${Y(y)}`).join(' ')}"/>`
      + cota(X(-l), base + 14, X(l), base + 14) + texto(cx, base + 36, 'Largura 6 cm')
      + cota(X(l) + 16, Y(0), X(l) + 16, Y(h)) + texto(X(l) + 28, Y(h / 2) + 5, 'Altura 12 cm', 'start')
      + texto(X(l) + 28, Y(h) + 12, 'Chapa 1,2 cm', 'start');
  },
  'd-telhado'(W) {
    const cx = W / 2, y0 = 62, inc = 0.36, L = W / 2 - 4, q = Math.min(L * 0.42, 100);
    const agua = (s) => `<g transform="translate(${cx} ${y0 + 16}) scale(${s} 1) rotate(${Math.atan(inc) * 180 / Math.PI})">`
      + `<rect x="3" y="0" width="${L - 2}" height="7" fill="var(--fg)"/>`
      + [0.22, 0.72].map((t) => `<path d="M${L * t + 26} 9h-26v46h26v-6h-20v-34h20z" fill="#7f8870"/>`).join('') + '</g>';
    return agua(1) + agua(-1)
      + `<path d="M${cx - q} ${y0 + 4 + q * inc}L${cx} ${y0 + 4}L${cx + q} ${y0 + 4 + q * inc}" fill="none" stroke="${VERDE}" stroke-width="9"/>`
      + texto(cx, y0 - 20, 'Cumeeira, 25 cm de cada lado');
  },
};

function desenhar() {
  for (const id in desenhos) {
    const s = $(id), W = s.clientWidth, H = s.clientHeight;
    if (W) s.innerHTML = desenhos[id](W, H);
  }
}

// ---------- Ligação com o painel ----------

let cena;
const montar = () => cena?.montar(M, tesoura(M), pilar(M));

// os mesmos números que o Blender mostra em Statistics
function dados() {
  const bt = tesoura(M).length * M.quantidade;
  const np = M.pilares ? M.quantidade * 2 : 0;
  const nt = M.tercas ? M.por_lado * 2 : 0;
  const tri = (bt + np * pilar(M).length) * 12 + nt * 28 + (M.telhado ? 44 : 0);
  const linhas = [['Tesouras', M.quantidade], ['Pilares', np], ['Terças', nt], ['Triângulos', tri]];
  const area = M.largura * (M.quantidade - 1) * M.distancia;
  linhas.push(['Área', area, ' m²']);
  $('dados').innerHTML = linhas.map(([n, v, u = '']) => `<div><dt>${n}</dt><dd>${num(v)}${u}</dd></div>`).join('');
}

function atualizar() {
  ler();
  dados();
  desenhar();
  montar();
}
painel.addEventListener('input', atualizar);
painel.addEventListener('reset', () => setTimeout(atualizar));
painel.addEventListener('submit', (e) => {
  e.preventDefault();
  cena?.animar();
});
atualizar();

const ro = new ResizeObserver(desenhar);
for (const id in desenhos) ro.observe($(id));

import('./cena.js').then(({ criarCena }) => {
  cena = criarCena($('galpao'));
  montar();
  cena.animar();
}).catch((erro) => {
  // sem WebGL: mostra uma imagem parada do galpão
  console.error(erro);
  cena = null;
  const img = new Image();
  img.src = '/assets/galpao.png';
  img.alt = 'Galpão metálico com tesouras, terças, telhado e pilares';
  $('galpao').replaceWith(img);
  document.querySelector('.dica').remove();
});

let tempo;
function aviso(texto) {
  const t = $('toast');
  t.textContent = texto;
  t.classList.add('on');
  clearTimeout(tempo);
  tempo = setTimeout(() => t.classList.remove('on'), 2200);
}
$('copiar').addEventListener('click', async () => {
  const pix = $('pix');
  try {
    await navigator.clipboard.writeText(pix.value);
    aviso('Chave Pix copiada');
  } catch {
    pix.select();
    aviso('Chave selecionada. Copie com Ctrl+C.');
  }
});

const raiz = document.documentElement;
function rotularTema() {
  const claro = raiz.dataset.theme === 'light';
  $('tema').setAttribute('aria-label', `Mudar para o tema ${claro ? 'escuro' : 'claro'}`);
  document.querySelector('meta[name=theme-color]').content = claro ? '#f6f7f1' : '#0b0c0a';
}
$('tema').addEventListener('click', () => {
  raiz.dataset.theme = raiz.dataset.theme === 'light' ? 'dark' : 'light';
  try { localStorage.setItem('tema', raiz.dataset.theme); } catch {}
  rotularTema();
});
rotularTema();
