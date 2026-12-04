// Viewport 3D usada nas páginas: chão, luz, câmera e giro. Eixo Z para cima, como no Blender.
import * as T from './three.module.min.js';

const FUNDO = '#131510';
export const V = (x, y, z) => new T.Vector3(x, y, z);

// desenhar(progresso) roda antes de cada quadro, com a montagem de 0 a 1
export function criarPalco(canvas, desenhar) {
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

  let cantos = [];
  let giro = 0.62, altura = 0.17, progresso = 1, inicio = 0, pedido = 0;

  // enquadra o modelo inteiro em qualquer ângulo e tamanho de tela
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
    desenhar(progresso);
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

  // cantos: os pontos que precisam caber na tela
  function mostrar(pontos) {
    cantos = pontos;
    progresso = 1;
    pedir();
  }

  return { cena, r, mostrar, animar };
}
