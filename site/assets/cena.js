// Galpão em 3D do topo da página inicial.
import * as T from './three.module.min.js';
import { criarPalco, V } from './palco.js';

const EY = V(0, 1, 0);

export function criarCena(canvas) {
  const { cena, mostrar, animar } = criarPalco(canvas, (progresso) => {
    for (const [o, a, b] of etapas) {
      o.count = Math.round(o.userData.total * Math.min(1, Math.max(0, (progresso - a) / (b - a))));
    }
  });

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

    const cantos = [];
    for (const y of [-fundo / 2 - 0.3, fundo / 2 + 0.3]) {
      cantos.push(V(-l, y, 0), V(l, y, 0), V(-l, y, ponta), V(l, y, ponta), V(0, y, meio + 0.2));
    }
    mostrar(cantos);
  }

  return { montar, animar };
}
