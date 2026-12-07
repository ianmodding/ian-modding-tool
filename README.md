<div align="center">

<img src="assets/logo.png" width="130" alt="Logo Ian Modding">

# Ian Modding Tool

**Galpões metálicos no Blender, nas suas medidas.**

Add-on gratuito que cria tesouras, terças, telhado e pilares por um painel na barra lateral.

![Blender 3.0 ou mais novo](https://img.shields.io/badge/Blender-3.0%2B-B8F900?style=flat-square&logo=blender&logoColor=white&labelColor=171A14)
![Gratuito](https://img.shields.io/badge/pre%C3%A7o-gr%C3%A1tis-B8F900?style=flat-square&labelColor=171A14)
[![Licença: GPL 3.0 ou posterior](https://img.shields.io/badge/licen%C3%A7a-GPL%203.0%2B-B8F900?style=flat-square&labelColor=171A14)](LICENSE)

### [Baixar o add-on](https://github.com/ianmodding/ian-modding-tool/releases) · [Testar no site](https://scriptingblender.vercel.app/) · [Documentação](https://scriptingblender.vercel.app/docs/) · [Apoiar](https://scriptingblender.vercel.app/#apoiar)

<img src="assets/demo.gif" width="100%" alt="Galpão sendo montado: pilares, tesouras, terças e telhado">

</div>

## O que ele cria

| Bloco | O que faz | O que você ajusta |
| --- | --- | --- |
| **Tesouras** | Treliças do telhado, em fileira | Largura, subida, alturas, divisões, espessura, quantidade e distância |
| **Terças** | Barras em perfil U sobre as tesouras | Quantidade por lado, perfil, chapa, beiral e recuos |
| **Telhado** | Telha lisa e cumeeira em duas águas, com UV | Beirais, espessura, cumeeira e tamanho da textura |
| **Pilares** | Treliças retas, em fileira | Altura, largura, quadros, espessura, quantidade e distância |
| **Galpão em arco** | Tesouras curvas, terças e telhado de uma vez | Largura, subida do arco, treliça, quantidade, terças e beirais |
| **Corrigir faces** | Une as barras em uma malha só e remove as faces atravessadas | Nada, é só clicar |

## Instalação

1. Na página de [Releases](https://github.com/ianmodding/ian-modding-tool/releases), baixe o `Addon.Ian.Modding.Tool.zip`, não o *Source code*. Não descompacte.
2. No Blender, abra **Edit › Preferences › Add-ons**.
3. Instale o arquivo:
   - **Blender 4.2 ou mais novo:** abra a seta no canto superior direito e clique em **Install from Disk…**
   - **Blender 3.0 a 4.1:** clique em **Install…**
4. Ative o **Ian Modding Tool** na lista.
5. Na viewport 3D, aperte <kbd>N</kbd> e abra a aba **Ian Modding Tool**.

## Seu primeiro galpão

Este passo a passo monta o galpão da animação: 23 m de largura, 20 m de comprimento e pilares de 6 m. Deixe as outras medidas como vêm no painel.

As peças nascem no cursor 3D. Para mudar a posição dele, use os campos **3D Cursor** na aba **View** da barra lateral.

1. **Tesouras:** coloque o cursor em `X 0, Y 0, Z 6.08`. Em **Quantidade**, use `5` e clique em **Criar tesouras**.
2. **Terças e telhado:** com as tesouras ainda selecionadas, clique em **Criar terças** e depois em **Criar telhado**.
3. **Primeira fileira de pilares:** coloque o cursor em `X -11.2, Y 0, Z 0`. Em **Quantidade**, use `5` e clique em **Criar pilares**.
4. **Segunda fileira:** mude o cursor para `X 11.2` e clique em **Criar pilares** de novo.

### Antes de exportar

- Salve o arquivo, selecione as tesouras e os pilares e clique em **Corrigir faces**. Deixe para o fim, depois das terças e do telhado.
- O telhado ganha espessura pelo modificador Solidify. Aplique o modificador para levar a espessura na exportação.
- Para o telhado cobrir as terças por igual, use o mesmo valor de beiral nos dois blocos.

## Exemplos

Estruturas criadas com o add-on e renderizadas no Blender. As cores foram aplicadas depois.

| | |
| --- | --- |
| <img src="assets/exemplo-01.jpg" alt="Galpão completo com telhado"> | <img src="assets/exemplo-02.jpg" alt="Estrutura do galpão sem o telhado"> |
| <img src="assets/exemplo-03.jpg" alt="Tesouras vistas de dentro do galpão"> | <img src="assets/exemplo-04.jpg" alt="Encontro das tesouras com os pilares"> |

## Ian Modding – Structure Builder

Outro add-on gratuito deste repositório. Ele cria silos, armazém em arco, elevador, secador, peneiras e canos, com UV e sem materiais.

[![Silo de ração criado com o Ian Modding – Structure Builder](site/structure-builder/silo_racao.jpg)](https://scriptingblender.vercel.app/structure-builder/)

Baixe o `Addon.Ian.Structure.Builder.zip` na página de [Releases](https://github.com/ianmodding/ian-modding-tool/releases) e instale do mesmo jeito. O painel fica na aba **Ian Modding – Structure Builder**.

## Ajuda e apoio

Encontrou um problema? [Abra um aviso](https://github.com/ianmodding/ian-modding-tool/issues) com a mensagem de erro e a sua versão do Blender.

O add-on é gratuito. Se ele te poupou tempo, você pode apoiar por [Pix](https://scriptingblender.vercel.app/#apoiar) ou [Buy Me a Coffee](https://buymeacoffee.com/ianmodding).

## Licença

O add-on usa a [GNU GPL 3.0 ou posterior](LICENSE). Você pode usar, inclusive em trabalho pago, modificar e compartilhar. Quem distribuir o add-on, modificado ou não, precisa manter a mesma licença, o código aberto e os créditos.

Os modelos que você cria com ele são seus. O Three.js, usado no site, segue a licença MIT dele.

---

<div align="center">

Feito por **Ian Modding**

[Portfólio](https://ianmodding.vercel.app/) · [YouTube](https://www.youtube.com/@ianmodding) · [Discord](https://discord.com/invite/6YZZzh5cJq) · [Licença](LICENSE)

</div>
