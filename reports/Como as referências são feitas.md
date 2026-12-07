# Como as referências são feitas (e o que copiar da base delas)

*Pesquisa de 07/12/2026. Fontes no fim.*

## Resposta curta

Os vídeos que você mandou **não são feitos no Blender e não precisam de nada pago**.

- **Estilo Ricks Clips** (bonecos 2D num mundo 3D, luz de fim de tarde): é **código**. Usa three.js, o mesmo motor 3D que a gente usa, mais o **Remotion** (um editor de vídeo feito em código).
- **Estilo da furadeira** (engineeredwithin, com painel de velocidade e "8x SLOWER"): também é three.js + Remotion, com um pacote de "explicador de máquinas".
- A propaganda "Coded Shorts Studio" no meio de um dos reels vende uma ferramenta. **O ganho de $8.976 que ela mostra é marketing e não dá para conferir.**

Existem vários projetos abertos (de graça, no GitHub) que copiam o estilo Ricks Clips com o Claude Code. O mais famoso ganhou cerca de **2.200 estrelas numa semana** em novembro de 2026. Li três deles inteiros.

## Qual é a "base" que deixa os vídeos tão bons

Não é o programa: os três projetos usam o mesmo motor que o nosso. A diferença está em quatro coisas.

### 1. Uma "bíblia de estilo" medida com números, não com adjetivos

Eles analisaram 20 a 24 vídeos de referência **quadro a quadro**, com scripts, e anotaram números para tudo. Alguns exemplos:

- **Cor:** brilho médio 0.43–0.54; saturação 0.38–0.65 (bem saturado); pretos "quentes", nunca azul-escuro; vinheta escurecendo os cantos.
- **Luz:** luz principal quente com sombra **azul/violeta** (nunca marrom); a luz muda com a história (meio-dia → pôr do sol → noite).
- **Linhas pretas:** cerca de 3 px a 1080 de largura, desenhadas na geometria 3D inteira (quinas e dobras) por um passo de pós-processamento, não por cascas.
- **Profundidade:** fundo desfocado em cerca de 1/3 do tempo (closes e planos médios); os planos abertos ficam nítidos; foco nos olhos.
- **Câmera:**
  - quase nunca corta seco;
  - fica parada em cerca de 80% do tempo, mas **sempre aproximando devagar** (nunca 100% parada por mais de 4 quadros);
  - os movimentos começam rápidos e freiam em 8–10 quadros;
  - dá um "tranco" nos impactos que alterna de lado a cada quadro e some em 7 quadros;
  - inclina 4–5° em momentos de drama.
- **Cenário:**
  - texturas "pintadas" com detalhe (tábua por tábua, tijolo por tijolo); nenhuma superfície de uma cor só;
  - 5 a 8 lugares e 2 a 3 tipos de luz num vídeo de 1 minuto;
  - em 1/4 a 1/3 do tempo o cenário é o protagonista e o personagem fica pequeno.
- **Efeitos:** poeira, linhas de velocidade, brilhos e estrelas em 2D colados no mundo 3D.

### 2. Uma cadeia de pós-processamento pronta

Na ordem: linhas pretas → desfoque de lente → brilho só nas luzes fortes → tom neutro → correção de cor. Tudo escalado pela resolução.

### 3. Portões de qualidade automáticos

Um projeto tem **42 checagens** que rodam antes de renderizar. Entre elas:

- primeiro rosto aparece cedo;
- tamanho da cabeça na tela;
- nada embaixo da legenda;
- câmera não fica parada demais;
- nenhum objeto flutuando ou um dentro do outro;
- **nenhuma superfície no mesmo plano de outra**: o mesmo defeito que achei hoje na parede da pizzaria.

Depois de renderizar, outro script confere o vídeo final quadro a quadro: quadros pretos, brancos, congelados, "pulos" e volume do som.

### 4. O ciclo de "igualar à referência"

Para cada área (câmera, luz, materiais, personagens, pós), eles seguem o mesmo ciclo:

1. Medem a referência.
2. Mudam uma coisa.
3. Renderizam quadros parados.
4. Montam **lado a lado com a referência**.
5. Um revisor dá nota de 0 a 10 por área e lista o que corrigir, com o número do quadro.
6. Repetem.

No vídeo exemplo deles, as notas subiram assim depois de 4 rodadas:

| Área | Antes | Depois |
|---|---|---|
| Cor | 5 | 7 |
| Luz | 4 | 5–6 |
| Linhas | 5 | 6 |
| Profundidade | 4 | 6–7 |

## Como isso se compara com o nosso

| Item | Referências | Nós hoje |
|---|---|---|
| Motor | three.js (+ Remotion) | three.js (+ Python/ffmpeg) ✔ |
| Linhas pretas | passo de pós (quinas e dobras) | cascas invertidas (só a silhueta) |
| Luz | presets dia/dourado/noite, sombra azul, muda com a história | uma luz fixa por cenário |
| Texturas | pintadas com detalhe | cores lisas, quase sem detalhe |
| Câmera | parada com aproximação lenta, poucos cortes | corta a cada fala, planos parados |
| Efeitos 2D | poeira, linhas de velocidade, brilhos | poucos |
| Checagem automática | 42 portões + checagem do vídeo final | checagem de rosto/enquadramento e sobreposição (começamos hoje) |
| Bíblia de estilo medida | sim, 20–24 vídeos | não para o nosso estilo de bloquinhos |

O formato deles é narração; o nosso é **diálogo entre dois personagens**. Por isso nem tudo se copia: cortar no personagem que fala é normal em comédia. A aparência (luz, cor, linhas, textura, profundidade, efeitos) e o método (medir, comparar, dar nota) servem igual.

## Blender

Nenhuma das referências precisa do Blender. Um dos projetos só o usa, como opcional, para um objeto "herói" de vidro ou molhado, renderizado em servidor com placa de vídeo.

O nosso teste mostra que o Blender funciona aqui, mas leva 12 s por quadro em meia resolução. As melhorias deles rodam no nosso motor atual, sem custo extra de render.

## O que recomendo, em ordem

1. **Bíblia de estilo dos bloquinhos.** Medir com números 15–20 vídeos de canais de comédia em blocos (cor, luz, câmera, cortes, legendas, efeitos), do mesmo jeito que eles mediram.
2. **Cadeia de pós.** Linhas pretas por pós-processamento, desfoque de lente correto, brilho nas luzes e correção de cor medida. O código deles é de licença livre (MIT) e pode ser adaptado, citando a fonte.
3. **Luz por momento da história** (dia, fim de tarde, noite) com sombra azulada.
4. **Texturas pintadas nos cenários** (tijolo, madeira, calçada com detalhe) e mais objetos de cena.
5. **Câmera:**
   - aproximação lenta em todo plano parado;
   - movimentos que começam rápidos e freiam;
   - tranco nos impactos;
   - às vezes seguir a ação em vez de cortar.
6. **Efeitos 2D** nos momentos de humor (poeira, estrelas, linhas de velocidade).
7. **Portões automáticos.** Juntar os que já temos (rosto, enquadramento, sobreposição) com os deles: quadros congelados/pretos, volume e superfícies no mesmo plano.

## Fontes

- [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts): projeto principal (MIT), com bíblia de estilo e 7 relatórios medidos.
- [NurMohammadDuari/ricksclips-animation-skill](https://github.com/NurMohammadDuari/ricksclips-animation-skill): 42 portões de qualidade (CC BY 4.0).
- [SanilSharpsheep/sheepsrobotics-video-skills](https://github.com/SanilSharpsheep/sheepsrobotics-video-skills): explicador de máquinas no estilo da furadeira (MIT).
- [thuann-vn/claude-3d-animated-shorts](https://github.com/thuann-vn/claude-3d-animated-shorts) e [explainx.ai](https://explainx.ai/blog/claude-animated-shorts-remotion-threejs-agent-skill-github-trending-guide-2026): outra versão do estilo e o número de estrelas.
- [YouTube: "184M Views in 26 Days… 3D Cartoon Shorts with 1 Command (Claude Plugin)"](https://www.youtube.com/watch?v=X5WZeO9gIkE): título do vídeo; **não conferi os números**.

**O que não conferi:** o método do próprio Ricks Clips não é público. Esses projetos imitam o estilo dele e dizem que não têm ligação com o canal. Os números de visualização e de ganhos citados nas propagandas também não foram conferidos.
