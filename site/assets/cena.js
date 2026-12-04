// Viewport 3D do topo da página. Eixo Z para cima, como no Blender.
import * as T from './three.module.min.js';

const FUNDO = '#131510';
const V = (x, y, z) => new T.Vector3(x, y, z);
const EY = V(0, 1, 0);

export function criarCena(canvas) {
  const r = new T.WebGLRenderer({ canvas, antialias: true });
  r.setPixelRatio(Math.min(devicePixelRatio, 2));

  const cena = new T.Scene();
  cena.background = new T.Color(FUNDO);
  cena.fog = new T.Fog(FUNDO, 10, 100);
  const cam = new T.PerspectiveCamera(32, 1, 0.5, 900);
  cam.up.set(0, 0, 1);

  const ceu = new T.HemisphereLight('#ffffff', '#59634a', 2);
  ceu.position.set(0, 0, 1);
  const sol = new T.DirectionalLight('#ffffff', 2);
  sol.position.set(-3, -6, 5);
  cena.add(ceu, sol);

  // chão quadriculado: um quadro a cada 2,5 m
  const c2 = document.createElement('canvas');
  c2.width = c2.height = 256;
  const g = c2.getContext('2d');
  g.fillStyle = FUNDO;
  g.fillRect(0, 0, 256, 256);
  g.fillStyle = '#3b4233';
  g.fillRect(0, 0, 256, 5);
  g.fillRect(0, 0, 5, 256);
  const quadros = new T.CanvasTexture(c2);
  quadros.colorSpace = T.SRGBColorSpace;
  quadros.wrapS = quadros.wrapT = T.RepeatWrapping;
  quadros.repeat.set(240, 240);
  quadros.anisotropy = r.capabilities.getMaxAnisotropy();
  const chao = new T.Mesh(new T.PlaneGeometry(600, 600), new T.MeshBasicMaterial({ map: quadros }));
  chao.position.z = -0.06;
  const eixo = (x, y, cor) => new T.Mesh(new T.BoxGeometry(x, y, 0.02), new T.MeshBasicMaterial({ color: cor }));
  cena.add(chao, eixo(600, 0.07, '#b8404f'), eixo(0.07, 600, '#6f9d30'));

  const caixa = new T.BoxGeometry(1, 1, 1);
  const lote = (n, opcoes) => {
    const o = new T.InstancedMesh(caixa, new T.MeshLambertMaterial(opcoes), n);
    o.frustumCulled = false;
    cena.add(o);
    return o;
  };
  const pilares = lote(500, { color: '#d5dbc8' });
  const tesouras = lote(1300, { color: '#b8f900' });
  const tercas = lote(30, { color: '#8b937d' });
  const telhado = lote(2, { color: '#e4ebd6', transparent: true, opacity: 0.2, depthWrite: false });

  // ordem de montagem: [lote, início, fim] dentro da animação
  const etapas = [[pilares, 0, 0.35], [tesouras, 0.28, 0.75], [tercas, 0.7, 0.88], [telhado, 0.85, 1]];

  const mat = new T.Matrix4();
  // caixa centrada em c, com o comprimento na direção d (plano XZ) e a largura em Y
  function por(o, c, d, comp, larg, alt) {
    mat.makeBasis(d.clone().multiplyScalar(comp), EY.clone().multiplyScalar(larg), V(-d.z, 0, d.x).multiplyScalar(alt)).setPosition(c);
    o.setMatrixAt(o.userData.total++, mat);
  }
  function barra(o, [a, b], dx, y, dz, e) {
    const A = V(a[0] + dx, y, a[1] + dz), B = V(b[0] + dx, y, b[1] + dz), d = B.clone().sub(A), n = d.length();
    por(o, A.add(B).multiplyScalar(0.5), d.divideScalar(n), n, e, e);
  }

  let cantos = [];
  let giro = 0.62, altura = 0.17, progresso = 1, inicio = 0, pedido = 0;

  function montar(M, barrasTesoura, barrasPilar) {
    for (const [o] of etapas) o.userData.total = 0;
    const fundo = (M.quantidade - 1) * M.distancia, l = M.largura / 2;
    const z0 = M.espessura / 2 + (M.pilares ? M.altura : 0);
    const px = l - M.pilar_largura / 2;
    for (let i = 0; i < M.quantidade; i++) {
      const y = i * M.distancia - fundo / 2;
      for (const b of barrasTesoura) barra(tesouras, b, 0, y, z0, M.espessura);
      if (M.pilares) for (const b of barrasPilar) {
        barra(pilares, b, -px, y, 0, M.pilar_espessura);
        barra(pilares, b, px, y, 0, M.pilar_espessura);
      }
    }
    const ponta = z0 + M.altura_ponta + M.espessura / 2, meio = z0 + M.subida + M.altura_meio + M.espessura / 2;
    for (const s of [-1, 1]) {
      const ini = V(s * l, 0, ponta), d = V(0, 0, meio).sub(ini), comp = d.length();
      d.divideScalar(comp);
      const n = V(-d.z, 0, d.x);
      if (n.z < 0) n.negate();
      const em = (dist, alt) => ini.clone().addScaledVector(d, dist).addScaledVector(n, alt);
      if (M.tercas) for (let i = 0; i < M.por_lado; i++) {
        por(tercas, em(0.1 + i / (M.por_lado - 1) * (comp - 0.3), 0.06), d, 0.06, fundo + 0.2, 0.12);
      }
      if (M.telhado) por(telhado, em(comp / 2 - 0.05, 0.15), d, comp + 0.3, fundo + 0.6, 0.04);
    }
    for (const [o] of etapas) o.instanceMatrix.needsUpdate = true;

    cantos = [];
    for (const y of [-fundo / 2 - 0.3, fundo / 2 + 0.3]) {
      cantos.push(V(-l, y, 0), V(l, y, 0), V(-l, y, ponta), V(l, y, ponta), V(0, y, meio + 0.2));
    }
    progresso = 1;
    pedir();
  }

  // enquadra o galpão inteiro em qualquer ângulo e tamanho de tela
  function enquadrar() {
    const f = V(-Math.sin(giro) * Math.cos(altura), Math.cos(giro) * Math.cos(altura), -Math.sin(altura));
    const lado = V(Math.cos(giro), Math.sin(giro), 0), cima = lado.clone().cross(f);
    const tv = Math.tan(cam.fov * Math.PI / 360) * 0.8, th = Math.tan(cam.fov * Math.PI / 360) * cam.aspect * 0.9;
    const alvo = V(0, 0, 0);
    let d = 0;
    for (let k = 0; k < 8; k++) {
      d = 0;
      for (const c of cantos) {
        const v = c.clone().sub(alvo), z = v.dot(f);
        d = Math.max(d, Math.abs(v.dot(lado)) / th - z, Math.abs(v.dot(cima)) / tv - z);
      }
      if (k === 7) break;
      const xs = [], ys = [];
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
    cena.fog.far = longe + (longe - perto) * 1.3 + 10;
  }

  function quadro(agora) {
    pedido = 0;
    if (progresso < 1) {
      inicio ||= agora;
      progresso = Math.min(1, (agora - inicio) / 2400);
      pedir();
    }
    for (const [o, a, b] of etapas) {
      o.count = Math.round(o.userData.total * Math.min(1, Math.max(0, (progresso - a) / (b - a))));
    }
    enquadrar();
    r.render(cena, cam);
  }
  function pedir() { pedido ||= requestAnimationFrame(quadro); }

  function animar() {
    if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
    progresso = inicio = 0;
    pedir();
  }

  function girar(dx, dy) {
    giro -= dx;
    altura = Math.min(1.35, Math.max(0.03, altura + dy));
    pedir();
  }
  canvas.addEventListener('pointerdown', (e) => canvas.setPointerCapture(e.pointerId));
  canvas.addEventListener('pointermove', (e) => {
    if (canvas.hasPointerCapture(e.pointerId)) girar(e.movementX * 0.007, e.pointerType === 'touch' ? 0 : e.movementY * 0.005);
  });
  canvas.addEventListener('keydown', (e) => {
    const t = { ArrowLeft: [-0.1, 0], ArrowRight: [0.1, 0], ArrowUp: [0, -0.06], ArrowDown: [0, 0.06] }[e.key];
    if (t) { e.preventDefault(); girar(...t); }
  });

  new ResizeObserver(() => {
    const W = canvas.parentElement.clientWidth, H = canvas.parentElement.clientHeight;
    if (!W || !H) return;
    r.setSize(W, H, false);
    cam.aspect = W / H;
    cam.updateProjectionMatrix();
    if (cantos.length) { enquadrar(); r.render(cena, cam); }
  }).observe(canvas.parentElement);

  return { montar, animar };
}
