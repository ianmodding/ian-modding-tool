// Página do Ian Modding – Structure Builder: mostra em 3D os modelos feitos pelo add-on (/structure-builder/modelos).
import './tema.js';
import * as T from './three.module.min.js';
import { criarPalco, V } from './palco.js';

const $ = (id) => document.getElementById(id);
const num = (v) => v.toLocaleString('pt-BR', { maximumFractionDigits: 1 });

const CORES = {
  '#b8f900': ['Escada', 'Plataforma', 'Passarela', 'Armacoes', 'Amarelo', 'Corrimao', 'Portas', 'Molduras', 'Portoes', 'Protecao', 'Canos', 'Patamar'],
  '#828b74': ['Ferragem', 'Pes', 'Frisos', 'Flanges', 'Base', 'Motor', 'Motores', 'Ventilador', 'Ventiladores', 'Tijolo', 'Estrutura', 'Grade', 'Postes', 'Chapas', 'Faixas', 'Trelica', 'Torres', 'Vigas', 'Cumeeira', 'Bica', 'Aros', 'Pe', 'Emendas', 'Montantes', 'Nervuras', 'Beiral', 'Pilares'],
  '#aeb6a0': ['Telhado', 'Funil', 'Tampa', 'Saida', 'Transmissao', 'Chamine', 'Venezianas', 'Tubos', 'Ciclone', 'Oitoes', 'Cobertura', 'Piso', 'Chapeu', 'Tampas', 'Moegas', 'Cabecote', 'Respiros', 'Topo', 'Alpendre'],
  '#23271e': ['Escuro', 'Preto', 'Detalhes', 'Cabos', 'Correia', 'Bocas', 'Claraboias'],
};
const corDe = (peca) => Object.keys(CORES).find((c) => CORES[c].includes(peca)) || '#d5dbc8';

// o modelo sobe do chão cortado por este plano
const corte = new T.Plane(V(0, 0, -1), 0);
let grupo, alto = 0, palco;

async function mostrar(nome) {
  const resposta = await fetch(`/structure-builder/modelos/${nome}.json`);
  const pecas = await resposta.json();
  if ($('lista').elements.estrutura.value !== nome) return; // já escolheram outra

  if (grupo) {
    palco.cena.remove(grupo);
    grupo.children.forEach((o) => { o.geometry.dispose(); o.material.dispose(); });
  }
  grupo = new T.Group();
  let triangulos = 0;
  for (const [peca, [pontos, faces]] of Object.entries(pecas)) {
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(pontos.map((v) => v / 1000), 3));
    g.setIndex(faces);
    grupo.add(new T.Mesh(g, new T.MeshLambertMaterial({
      color: corDe(peca), flatShading: true, side: T.DoubleSide, clippingPlanes: [corte],
    })));
    triangulos += faces.length / 3;
  }
  palco.cena.add(grupo);

  const { min, max } = new T.Box3().setFromObject(grupo);
  alto = max.z;
  const medidas = [['Largura', max.x - min.x], ['Comprimento', max.y - min.y], ['Altura', max.z]];
  $('dados').innerHTML = medidas.map(([n, v]) => `<div><dt>${n}</dt><dd>${num(v)} m</dd></div>`).join('')
    + `<div><dt>Triângulos</dt><dd>${num(triangulos)}</dd></div>`;
  const cantos = [];
  for (const x of [min.x, max.x]) for (const y of [min.y, max.y]) for (const z of [0, max.z]) cantos.push(V(x, y, z));
  palco.mostrar(cantos);
  palco.animar();
}

try {
  palco = criarPalco($('modelo'), (progresso) => { corte.constant = alto * progresso + 0.01; });
  palco.r.localClippingEnabled = true;
  const escolher = () => mostrar($('lista').elements.estrutura.value).catch(console.error);
  $('lista').addEventListener('change', escolher);
  escolher();
} catch (erro) {
  // sem WebGL: troca as imagens paradas
  console.error(erro);
  const img = new Image();
  const escolher = () => {
    const opcao = $('lista').querySelector(':checked');
    img.src = `/structure-builder/${opcao.value}.jpg`;
    img.alt = opcao.parentElement.textContent.trim();
  };
  $('modelo').replaceWith(img);
  document.querySelector('.dica').remove();
  $('lista').addEventListener('change', escolher);
  escolher();
}
