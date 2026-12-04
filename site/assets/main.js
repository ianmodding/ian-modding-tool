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

const VERDE = '#b2ff00';
const reta = (x1, y1, x2, y2, cor = VERDE, w = 3) =>
  `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${cor}" stroke-width="${w}" stroke-linecap="round"/>`;
const texto = (x, y, s, a = 'middle') => `<text x="${x}" y="${y}" text-anchor="${a}">${s}</text>`;
function cota(x1, y1, x2, y2) {
  const n = Math.hypot(x2 - x1, y2 - y1) || 1, u = (y2 - y1) / n * 5, v = (x2 - x1) / n * 5;
  const l = (...p) => reta(...p, '#f3f6ea', 1.5);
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
      + `<rect x="3" y="0" width="${L - 2}" height="7" fill="#f3f6ea"/>`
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

// ---------- Galpão 3D ----------

async function cena3d() {
  const T = await import('./three.module.min.js');
  const canvas = $('galpao');
  const r = new T.WebGLRenderer({ canvas, antialias: true, alpha: true });
  r.setPixelRatio(Math.min(devicePixelRatio, 2));
  r.shadowMap.enabled = true;
  r.shadowMap.type = T.PCFSoftShadowMap;

  const cena = new T.Scene();
  cena.fog = new T.Fog(VERDE, 10, 100);
  const cam = new T.PerspectiveCamera(32, 1, 0.5, 600);
  cam.up.set(0, 0, 1);
  const ceu = new T.HemisphereLight('#ffffff', '#86b818', 2.2);
  ceu.position.set(0, 0, 1);
  const sol = new T.DirectionalLight('#ffffff', 2.2);
  sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048);
  sol.shadow.normalBias = 0.05;
  const chao = new T.Mesh(new T.PlaneGeometry(400, 400), new T.ShadowMaterial({ opacity: 0.22, fog: false }));
  chao.receiveShadow = true;
  cena.add(ceu, sol, sol.target, chao);

  const caixa = new T.BoxGeometry(1, 1, 1);
  const lote = (cor, n) => {
    const o = new T.InstancedMesh(caixa, new T.MeshLambertMaterial({ color: cor }), n);
    o.castShadow = true;
    o.frustumCulled = false;
    cena.add(o);
    return o;
  };
  const aco = lote('#1a1d14', 2000), telha = lote('#f3f6ea', 4);
  const mat = new T.Matrix4(), V = (x, y, z) => new T.Vector3(x, y, z), EY = V(0, 1, 0);

  // caixa centrada em c, com o comprimento na direção d (plano XZ) e a largura em Y
  function por(o, c, d, comp, larg, alt) {
    const n = V(-d.z, 0, d.x);
    mat.makeBasis(d.clone().multiplyScalar(comp), EY.clone().multiplyScalar(larg), n.multiplyScalar(alt)).setPosition(c);
    o.setMatrixAt(o.count++, mat);
  }
  function barra(a, b, dx, y, dz, e) {
    const A = V(a[0] + dx, y, a[1] + dz), B = V(b[0] + dx, y, b[1] + dz), d = B.clone().sub(A), n = d.length();
    por(aco, A.add(B).multiplyScalar(0.5), d.divideScalar(n), n, e, e);
  }

  let cantos = [];
  function montar() {
    aco.count = telha.count = 0;
    const fundo = (M.quantidade - 1) * M.distancia, l = M.largura / 2;
    const z0 = M.pilares ? M.altura + M.espessura / 2 : M.espessura / 2;
    const t = tesoura(M), p = pilar(M), px = l - M.pilar_largura / 2;
    for (let i = 0; i < M.quantidade; i++) {
      const y = i * M.distancia - fundo / 2;
      for (const [a, b] of t) barra(a, b, 0, y, z0, M.espessura);
      if (M.pilares) for (const [a, b] of p) { barra(a, b, -px, y, 0, M.pilar_espessura); barra(a, b, px, y, 0, M.pilar_espessura); }
    }
    const ponta = z0 + M.altura_ponta + M.espessura / 2, meio = z0 + M.subida + M.altura_meio + M.espessura / 2;
    for (const s of [-1, 1]) {
      const ini = V(s * l, 0, ponta), d = V(0, 0, meio).sub(ini), comp = d.length();
      d.divideScalar(comp);
      const n = V(-d.z, 0, d.x);
      if (n.z < 0) n.negate();
      const em = (dist, alt) => ini.clone().addScaledVector(d, dist).addScaledVector(n, alt);
      if (M.tercas) for (let i = 0; i < M.por_lado; i++) {
        por(aco, em(0.1 + i / (M.por_lado - 1) * (comp - 0.3), 0.06), d, 0.06, fundo + 0.2, 0.12);
      }
      if (M.telhado) por(telha, em(comp / 2 - 0.05, 0.15), d, comp + 0.3, fundo + 0.6, 0.04);
    }
    aco.instanceMatrix.needsUpdate = telha.instanceMatrix.needsUpdate = true;

    cantos = [];
    for (const y of [-fundo / 2 - 0.3, fundo / 2 + 0.3]) cantos.push(V(-l, y, 0), V(l, y, 0), V(-l, y, ponta), V(l, y, ponta), V(0, y, meio + 0.2));
    const R = Math.hypot(l, fundo / 2, meio) + 4;
    sol.position.set(-R * 0.15, -R * 0.3, R * 1.5);
    Object.assign(sol.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 0.1, far: R * 4 });
    sol.shadow.camera.updateProjectionMatrix();
    pedir();
  }

  // enquadra o galpão inteiro em qualquer ângulo e tamanho de tela
  let giro = 0.62, altura = 0.1;
  function enquadrar() {
    const f = V(-Math.sin(giro) * Math.cos(altura), Math.cos(giro) * Math.cos(altura), -Math.sin(altura));
    const lado = V(Math.cos(giro), Math.sin(giro), 0), cima = lado.clone().cross(f);
    const tv = Math.tan(cam.fov * Math.PI / 360) * 0.94, th = tv * cam.aspect;
    const alvo = V(0, 0, 0);
    let d = 0;
    for (let k = 0; k < 8; k++) {
      d = 0;
      const xs = [], ys = [];
      for (const c of cantos) {
        const v = c.clone().sub(alvo), z = v.dot(f);
        d = Math.max(d, Math.abs(v.dot(lado)) / th - z, Math.abs(v.dot(cima)) / tv - z);
      }
      if (k === 7) break;
      for (const c of cantos) {
        const v = c.clone().sub(alvo), z = v.dot(f) + d;
        xs.push(v.dot(lado) / z);
        ys.push(v.dot(cima) / z);
      }
      alvo.addScaledVector(lado, (Math.min(...xs) + Math.max(...xs)) / 2 * d);
      alvo.addScaledVector(cima, (Math.min(...ys) + Math.max(...ys)) / 2 * d);
    }
    cam.position.copy(alvo).addScaledVector(f, -d);
    cam.lookAt(alvo);
    const prof = cantos.map((c) => c.clone().sub(cam.position).dot(f));
    const perto = Math.min(...prof), longe = Math.max(...prof);
    cena.fog.near = perto;
    cena.fog.far = longe + (longe - perto) * 0.7 + 5;
  }

  let pedido = 0;
  function pedir() {
    pedido ||= requestAnimationFrame(() => { pedido = 0; enquadrar(); r.render(cena, cam); });
  }
  const girar = (dx, dy) => {
    giro -= dx;
    altura = Math.min(1.35, Math.max(0.03, altura + dy));
    pedir();
  };

  new ResizeObserver(() => {
    const W = canvas.parentElement.clientWidth, H = canvas.parentElement.clientHeight - 30;
    if (W < 1 || H < 1) return;
    r.setSize(W, H, false);
    canvas.style.height = H + 'px';
    cam.aspect = W / H;
    cam.updateProjectionMatrix();
    enquadrar();
    r.render(cena, cam);
  }).observe(canvas.parentElement);

  canvas.addEventListener('pointerdown', (e) => canvas.setPointerCapture(e.pointerId));
  canvas.addEventListener('pointermove', (e) => {
    if (canvas.hasPointerCapture(e.pointerId)) girar(e.movementX * 0.007, e.pointerType === 'touch' ? 0 : e.movementY * 0.005);
  });
  canvas.addEventListener('keydown', (e) => {
    const t = { ArrowLeft: [-0.1, 0], ArrowRight: [0.1, 0], ArrowUp: [0, -0.06], ArrowDown: [0, 0.06] }[e.key];
    if (t) { e.preventDefault(); girar(...t); }
  });
  montar();
  return montar;
}

// ---------- Ligação com o painel ----------

let montar = () => {};
function atualizar() {
  ler();
  const area = M.largura * (M.quantidade - 1) * M.distancia;
  const barras = (8 * M.divisoes + 1) * M.quantidade;
  $('leitura').textContent = `${num(area)} m² de galpão, ${num(barras)} barras nas tesouras`;
  desenhar();
  montar();
}
painel.addEventListener('input', atualizar);
painel.addEventListener('reset', () => setTimeout(atualizar));
painel.addEventListener('submit', (e) => e.preventDefault());
atualizar();

const ro = new ResizeObserver(desenhar);
for (const id in desenhos) ro.observe($(id));

cena3d().then((f) => { montar = f; f(); }).catch((erro) => {
  // sem WebGL: mostra uma imagem parada do galpão
  console.error(erro);
  const img = new Image();
  img.src = '/assets/galpao.png';
  img.alt = 'Galpão metálico com tesouras, terças, telhado e pilares';
  $('galpao').replaceWith(img);
});

$('copiar').addEventListener('click', async () => {
  const pix = $('pix');
  try {
    await navigator.clipboard.writeText(pix.value);
    $('status').textContent = 'Chave Pix copiada';
  } catch {
    pix.select();
    $('status').textContent = 'Chave selecionada. Copie com Ctrl+C.';
  }
});
