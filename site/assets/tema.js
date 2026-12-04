// Botão de tema claro e escuro.
const botao = document.getElementById('tema');
const raiz = document.documentElement;
function rotularTema() {
  const claro = raiz.dataset.theme === 'light';
  botao.setAttribute('aria-label', `Mudar para o tema ${claro ? 'escuro' : 'claro'}`);
  document.querySelector('meta[name=theme-color]').content = claro ? '#f6f7f1' : '#0b0c0a';
}
botao.addEventListener('click', () => {
  raiz.dataset.theme = raiz.dataset.theme === 'light' ? 'dark' : 'light';
  try { localStorage.setItem('tema', raiz.dataset.theme); } catch {}
  rotularTema();
});
rotularTema();
