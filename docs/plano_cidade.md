# Plano: a cidade primeiro, os vídeos depois

**Situação (2026-12-28):** Etapa 6B aprovada. Etapa 6C (cinema, parque, shopping, padaria e teatro) aprovada em 2026-12-28. Etapa 6D (estádio, fliperama e as 10 estrelas aprovadas) aprovada em 2026-12-28. Etapa 7: dez histórias em `docs/historias_etapa7.md`, escolhidas em 2026-12-28 a 1 (cinema), a 2 (estádio) e a 5 (hospital). Etapa 8 em andamento: animatic colorido sem voz das três. Vozes das três estrelas escolhidas; sete vozes em português em troca por brasileiros nativos (`docs/vozes_elenco.md`). Nenhum crédito de voz gasto.

## 1. O que estava errado (medido no P001, P002 e P003)

| Sua crítica | O que eu medi | Causa |
|---|---|---|
| Atravessam objetos | No P001, em cerca de metade dos quadros há uma parte visível do corpo dentro de um objeto (balcão, cadeira, parede do prédio, porta). A conta inclui alguns contatos normais, como a mão que segura um papel. | O QA só comparava personagem com personagem e pé com chão. Nunca comparou com móveis, paredes e objetos. |
| Sem cor | 39 de 39 materiais com textura da pizzaria e 98 de 98 da rua apareciam brancos ou cinza. | A prévia usava um modo rápido que não mostra texturas nem luz. O cenário tem cor, mas o render real também precisa melhorar: interior laranja demais, rua escura demais e os dois heróis brancos de farinha em boa parte do episódio. |
| Câmera perto demais | Dentro da pizzaria, a pessoa ocupa em geral 76–82 % da altura da tela. Conforme a cena, só 24–42 % dos quadros são abertos o bastante para ver o lugar. | Salas pequenas, sem parede removível, e regras que premiavam rosto grande. |
| História sem nexo | O P001 começa pelo meio, volta "10 minutos", não explica de onde vêm 900 pedidos nem por que alguém paga para ser carregado. | Muitas ideias em 68 s, cada uma dependendo de uma explicação que o vídeo não dá. |

O QA dizia "aprovado" porque não media nada disso. O erro foi meu.

## 2. A cidade (nome provisório: Brickville)

Uma cidade só, com mapa fixo. Cada lugar fica sempre no mesmo ponto, e dá para ir de um a outro sem corte.

**Ruas e áreas abertas**
- Avenida principal com lojas, faixa, semáforo, ponto de ônibus e estacionamento
- Praça com fonte, bancos, árvores e coreto
- Rua residencial com casas, jardins e o prédio do Bix e do Brutus
- Beco dos fundos, com lixeiras e escada de incêndio
- Parque com lago, quadra e trilha de corrida
- Dia, fim de tarde, noite e chuva em todas elas

**Interiores**

| Leva | Lugar | Situação |
|---|---|---|
| 1 | Apartamento + corredor, escada e portaria do prédio | apartamento existe: ampliar e refazer; o resto é novo |
| 1 | Pizzaria do Tony: salão e cozinha separados | existe: ampliar e refazer |
| 1 | Supermercado: corredores, caixa e estoque | existe: ampliar |
| 1 | Academia | existe: ampliar |
| 2 | Banco, delegacia, lavanderia, barbearia | novos |
| 3 | Hospital, escola, escritório, casa da Vó | novos |
| 4 | Cinema, shopping, padaria, teatro e parque de diversões (seção 11) | novos, pedidos em 2026-12-23 |

Todo interior terá 1,5 a 2 vezes o espaço atual, paredes que somem para a câmera recuar, passagem livre entre os móveis e uma cor dominante própria. Janela e porta dão para a rua verdadeira da cidade.

## 3. As pessoas

- **Bix e Brutus:** roupa e cor sempre reconhecíveis. O Brutus passa a ter 1,8× a altura do Bix, como manda a Bíblia (hoje tem cerca de 1,23×). Portas e móveis acompanham.
- **Elenco fixo, cada um com lugar, rotina e uma vontade clara:** Tony (pizzaria), a Vó, o síndico que cobra o aluguel, a policial, o entregador, a gerente do supermercado, o rival da academia, a vizinha do andar de baixo, o barbeiro e um cachorro de rua.
- **Moradores:** cerca de 24 figurantes com corpo, cabelo, roupa e idade diferentes. Eles têm o que fazer: passear com o cachorro, esperar o ônibus, varrer a calçada, comprar, conversar.
- **Têm voz, com poucas falas** (pedido de 2026-12-22): no máximo 1 ou 2 frases curtas por episódio. Opções em `docs/vozes_elenco.md`; nada é gerado antes da sua escolha.

## 4. As coisas

- Carros, ônibus, moto de entrega, bicicleta e carrinho de compras, com roda girando e trajeto na rua.
- Cerca de 80 objetos de uso: comida, caixas, dinheiro, chaves, ferramentas, malas, guarda-chuva.
- Cada objeto terá ponto certo de pegada, tamanho testado na mão dos dois e uma forma de entrar e sair de cena.
- Efeitos refeitos: poeira, farinha, água, fumaça e chuva, em vez das bolas brancas atuais.

## 5. As regras que mudam

**Nada atravessa nada.** O QA passa a comparar cada personagem com todos os objetos, em **todos** os quadros. Só passa contato declarado (sentar, segurar, encostar). Os personagens andam por caminhos livres calculados no mapa.

**Cor de verdade desde a prévia.** A prévia passa a usar textura e luz reais. Testei: cerca de 9 s por quadro aqui, viável se dividido entre as máquinas do GitHub. O QA reprova imagem escura demais, sem cor ou tomada por um tom só.

**Câmera que mostra o lugar**
- Todo lugar novo abre com plano aberto de 2 a 3 s.
- Pelo menos metade do episódio com corpo inteiro e cenário visível.
- Close só para reação ou objeto importante, no máximo 2 s seguidos e 25 % do episódio.
- Movimentos de câmera pela cidade: grua, travelling e sobrevoo.

**História que se entende**
- Cabe em uma frase: *alguém quer X, mas Y atrapalha, e por isso Z*.
- Um objetivo só, do começo ao fim, em ordem. Sem voltar no tempo.
- No máximo 3 lugares por episódio, e o final usa algo que já estava à vista no início.
- Você recebe primeiro a história em 5 linhas. Só depois do seu "ok" ela vira cena.
- Prova final: a história tem que ser entendida só pelas imagens, sem som.

**Exemplo do novo padrão: "A Entrega"**
1. O Tony entrega uma caixa ao Bix e ao Brutus: 30 minutos para chegar na Vó, ou eles pagam. O Bix pega a caixa e sai correndo. **A pizza fica em cima do balcão, à vista de quem assiste.**
2. O cachorro corre atrás da caixa pela praça. O Brutus a protege com o corpo.
3. Vem a chuva, e um carro passa na poça. O Brutus vira guarda-chuva, e a caixa continua seca.
4. O elevador quebrou. O Brutus sobe a escada com o Bix nas costas e a caixa na mão.
5. Chegam faltando 1 segundo e comemoram como heróis. A Vó abre: vazia. Corte para o Tony, sozinho, olhando a pizza no balcão.

## 6. Ordem do trabalho e o que você aprova

| Etapa | O que eu entrego | Você aprova |
|---|---|---|
| 1 | Mapa da cidade, avenida e praça montadas, de dia e de noite, e Bix e Brutus na nova escala | imagens abertas |
| 2 | Interiores da leva 1 | imagens de 4 ângulos de cada um |
| 2B | Ruas secundárias e becos no detalhe da avenida; terreno e volume externo dos 5 polos novos | mesma câmera em 6 ruas, lado a lado com a avenida |
| 3 | Elenco fixo (15), 3 Personagens de Tela, moradores e veículos | imagem do elenco + clipe curto deles se movendo |
| 4 | Objetos, efeitos e QA novo contra atravessar | clipe de teste com os dois usando objetos |
| 5 | **Passeio pela cidade**, 30 a 40 s, colorido e sem voz | o vídeo |
| 6 | Interiores: 6A leva 2, 6B leva 3, 6C polos de entretenimento, 6D estádio, fliperama e elenco de estrelas (seção 13) | imagens e clipe |
| 7 | 10 histórias de 5 linhas; você escolhe 3 | as histórias |
| 8 | Prévia colorida do primeiro episódio, depois o render final | cada uma |

Nenhum episódio começa antes da etapa 7.

## 7. O que fica e o que sai

- **Fica:** personagens de bloco, bocas e expressões, movimentos do Mixamo, câmera, legendas, som, render no GitHub e as checagens que já existem.
- **Sai:** P001, P002 e P003 como estão, a prévia cinza e as salas pequenas.
- **Custo:** nenhum gasto com ElevenLabs ou Higgsfield nas etapas 1 a 7. As histórias novas vão precisar de vozes novas, e eu peço autorização antes.

## 8. Exigências de qualidade (suas, de 2026-12-22)

Uma etapa só é entregue quando passa nesta lista. O que não passar volta, ou é dito claramente na entrega.

**8.1 Detalhe em 3 camadas.** Nenhum lugar pode parecer vazio ou um caixote.

| Camada | Na rua | No interior |
|---|---|---|
| Grande | prédios com recuo, cornija e telhado; ruas com calçada e meio-fio | parede, piso, teto, colunas, portas e janelas |
| Média | postes, hidrantes, lixeiras, árvores variadas, bancos, toldos, vitrines com profundidade | móveis, rodapé, moldura, luminárias, equipamentos |
| Pequena | bueiro, folhas, papel, cartaz, rachadura, vaso, saco de lixo, fiação | tomada, interruptor, cabo, copo, papel, bagunça do dia a dia |

Texturas PBR com relevo em chão, parede, madeira e metal. Vitrine tem espaço real atrás do vidro, com objetos dentro.

**8.2 Personagens únicos, zero clones.** Os 10 fixos têm silhueta, roupa e rosto próprios, reconhecíveis até em sombra. Os 24 moradores variam altura, corpo, cabelo, roupa e acessório, e cada um tem uma rotina: andar, mexer no celular, carregar sacola, sentar na praça.

**8.3 Veículos.** Modelos variados. A roda gira conforme a distância andada (volta = distância ÷ perímetro). Farol e lanterna acendem à noite e na chuva. Limpador funciona na chuva.

**8.4 Luz calibrada, já nas etapas 1 e 2.** Cores vibrantes de animação de cinema. Noite azulada, iluminada pelos postes, sem breu. Asfalto que reflete na chuva. Interior sem o laranja atual. O QA mede brilho, saturação e domínio de um tom.

**8.5 Vozes.** Tabela com o perfil de cada um, em PT e EN, aprovada por você antes de qualquer crédito.

## 9. Andamento

- **Etapa 1: aprovada em 2026-12-22.** Código em `tools/blender/pro/city/` (`python3 -m city.shots build cidade.blend`). Mapa, avenida, praça, frente das lojas; dia, noite e chuva; Bix 1,27 m e Brutus 2,29 m (1,8x). `python3 -m city.qa_static cidade.blend`: zero toques entre pessoas, veículos, móveis e plantas.
- Pessoas da etapa 1 são provisórias; o elenco único vem na etapa 3.
- **Etapa 2: aprovada em 2026-12-23.** Depois da aprovação: portão do estoque do mercado fechado de ponta a ponta e porta do elevador sem riscos claros. Quatro lugares em 360°, dentro dos prédios da cidade (a vitrine mostra o interior de verdade): Tony's (salão e cozinha), academia, mercado (loja, caixas, estoque) e o prédio do apartamento (portaria, corredor, sala, cozinha, quarto, banheiro).
  - Montar: `python3 -m city.rooms build <tony|gym|mart|home> arquivo.blend`. Quadro: `python3 -m city.rooms still arquivo.blend <lugar> <day|night> <câmeras> <pasta> [altura] [amostras]`.
  - Conferir: `python3 -m city.rooms check arquivo.blend <lugar>`. Abre cada porta, gaveta e tampa em 6 posições e acusa toque; objeto flutuando ou atravessado; espaço para o ator em cada SNAP; altura de cada assento; ator dentro de móvel ou de outro ator; câmera tapada. Resultado: 0 falhas nos quatro.
  - Conferir superfícies: `python3 -m city.rooms planes arquivo.blend <lugar>`. Acusa duas faces no mesmo plano que uma câmera consegue ver (apareciam como faixas pretas na imagem). As que sobram na lista são emendas da mesma cor.
  - Conferir dentro da cidade: `python3 -m city.rooms town cidade.blend`. Acusa calçada cobrindo piso interno e peça da rua ou do prédio vizinho entrando num cômodo. Rodar sempre depois de `city.shots build`. As imagens finais saem da cidade completa, para a rua aparecer nas janelas.
  - Noite calibrada: nas lojas, a noite fica cerca de 10 % mais escura que o dia, com a mesma cor e a rua noturna visível na vitrine (antes saía mais clara que o dia).
  - Peças que se movem: 59 (Tony's 9, academia 13, mercado 21, apartamento 16).
  - Pose sentada própria para o corpo de bloco (`sitting.py`): costas no encosto, joelho na borda, sola no chão.

## 10. Os 8 pilares: quando entram e como são medidos

Texto completo na `biblia_producao.md`, Parte II. Um pilar só conta como cumprido quando a coluna "prova" existe.

| Pilar | Etapa | O que será feito | Prova na entrega |
|---|---|---|---|
| 1. Cidade 100 % detalhada | 2B, logo após os interiores da leva 1 | placas de trânsito, fiação, lixo nos becos, faixa gasta, folha acumulada no canto, vitrine e neon nas ruas afastadas | mesma câmera em 6 ruas secundárias, lado a lado com a avenida |
| 2. Interiores em 3 camadas | 2 (leva 1) e 6 (levas 2 e 3) | 12 ambientes em 360°, portas que abrem, SNAP points | 4 ângulos de cada; medição de cor; checagem de toque |
| 3. Elenco e rotinas | 3 | 10 fixos, 24 moradores, tiques, física secundária, pés no chão | imagem do elenco, clipe, medição pé-chão |
| 4. Objetos e efeitos | 4 | 80+ objetos com close e tela animada; 6 efeitos | folha de closes, clipe |
| 5. Câmera e retenção | 4 (presets) e 7 (roteiro) | presets por cenário, gancho de 1,5 s, loop | cada preset renderizado; checagem no roteiro |
| 6. Áudio e atuação | até a 7 | roteiro com tags, silence cut, catálogo de foley | `docs/foley.md`; verificador de fala |
| 7. Validação em 3 passos | 7 e 8 | sinopse, animatic sem voz, voz | sua aprovação em cada passo |
| 8. QA expandido | 2 (parado) e 4 (movimento) | todos os quadros críticos | relatório com número de quadros e de toques |

**Assinatura de luz dos 12 interiores**

| Ambiente | Cor dominante | Luz |
|---|---|---|
| Apartamento | azul-petróleo e mostarda | sol pela janela de dia; abajur e TV azulada à noite |
| Pizzaria do Tony | creme, vermelho e verde | quente e acolhedora, branco neutro nas paredes |
| Supermercado | branco, verde e azul | fria, limpa e uniforme |
| Academia | grafite, amarelo e azul | alto contraste, feixes de cima |
| Banco | mármore, verde-escuro e dourado | alta, solene |
| Delegacia | azul-cinza | dura, com persiana riscando a parede |
| Lavanderia | turquesa e rosa | neon e tubo frio |
| Barbearia | verde-menta, preto e cromado | neutra, espelhos com lâmpadas |
| Hospital | branco e azul-claro | fria e limpa |
| Escola | amarelo-claro e azul | dia aberto pelas janelas |
| Escritório | cinza-claro e lima | tubo frio, tédio cômico |
| Casa da Vó | rosa-antigo, creme e verde | quente e acolhedora |

**Um ponto técnico do pilar 3:** nossos personagens são de blocos rígidos presos aos ossos, então o tronco não estica nem pinça como em malha macia. Preserve Volume e shape keys corretivas não têm onde agir. O equivalente aqui é calibrar o encaixe dos blocos de ombro, peito e dorsal nas poses extremas, e é isso que será feito e testado na Etapa 3.

## 11. Adendo de 2026-12-23: polos de entretenimento e elenco icônico

Especificação completa na `biblia_producao.md`, Parte III. Vale o mesmo padrão das Etapas 1 e 2.

**Endereço de cada lugar no mapa** (metros; lotes que já existem, medida final confirmada na montagem)

| Lugar | Onde fica | Lote | O que sai do lugar |
|---|---|---|---|
| Padaria | avenida, entre o Tony's e o mercado | 9 x 13 m, prédio que já existe | nada: a fachada ganha interior de verdade |
| Cinema | avenida, lado sul, quarteirão oeste (x -99 a -72) | 27 x 30 m | 2 prédios de fundo |
| Shopping | avenida, lado sul, quarteirão leste (x 73 a 114) | 41 x 38 m | 3 prédios de fundo e parte do bosque atrás |
| Teatro | rua da prefeitura, no canto da praça (x -44 a -17) | 27 x 30 m | 2 prédios |
| Parque de diversões | bosque leste, atrás das casas (x 88 a 137, y 26 a 102) | 49 x 76 m | árvores; ganha um caminho de entrada a partir da avenida |

A roda-gigante fica alta o bastante para aparecer por cima dos telhados e servir de marco da cidade.

**Quando entra cada parte**

| Etapa | Entrega |
|---|---|
| 2B | reserva dos 5 terrenos e volume externo de cada um, para as ruas não serem refeitas depois |
| 3 | 5 fixos novos e 3 Personagens de Tela, com 11 expressões, tique e pose sentada |
| 4 | objetos: balde de pipoca, algodão-doce, churro, martelo, argola, pelúcia, bandeja, xícara, caixa de bolo, lupa, megafone, rádio, frascos; efeitos: ondulação do telão, feixe de projetor e holofote |
| 5 | o passeio pela cidade já mostra os 5 por fora |
| 6C | os 5 completos em 360°, com seus presets de luz |

**Assinatura de cor e luz**

| Lugar | Cor dominante | Presets |
|---|---|---|
| Cinema | vinho, dourado e azul-noite | pré-sessão; sessão (telão + degraus) |
| Parque | ciano, magenta e amarelo | tarde de sol; noite de festa |
| Shopping | branco, cobre e verde-planta | dia com claraboia; noite com vitrines |
| Padaria | creme, madeira clara e azul-claro | manhã; noite |
| Teatro | vermelho-escuro, madeira e dourado | ensaio; espetáculo com holofote |

**Partes móveis para testar:** cabines e giro da roda-gigante, carrossel, martelo e pino, escada rolante, cortina, portas, vitrine refrigerada, caixa registradora.

**Prova na entrega:** 4 ângulos ou mais por lugar, em cada preset; `rooms check`, `rooms planes` e `rooms town` com zero falhas; os dois sentados na poltrona, na cabine da roda-gigante e na praça de alimentação; teste da saída da tela.

**Pontos técnicos**
- **Piso coberto:** cada interior novo entra na lista de recortes da calçada (`HOLES` em `city/town.py`) e na checagem `town` antes da primeira imagem.
- **Telão:** a cor média do quadro comanda uma luz de área na frente da tela; assim o rosto muda de cor junto com a cena.
- **Feixe de luz:** cone próprio, leve, em vez de fumaça em toda a sala, que deixaria cada quadro muito mais lento.
- **Noite no parque:** as lâmpadas brilham como material; só algumas luzes de verdade iluminam o chão e as pessoas.
- **Cabine para o Brutus:** ele tem 2,29 m de altura e 1,41 m de tronco, então cabine, poltrona e cadeira são dimensionadas por ele.

## 12. Etapa 4: escala, pegada, efeitos e câmeras (regras e testes)

Pedido do usuário (2026-12-23), cinco pontos: proporção pessoas × ambientes; ombro, cotovelo e joelho de Bix e Brutus; freada sem deslize e apoio de pé; personagens fixos nos interiores e acabamento dos veículos; pegada firme com dedos e telas com conteúdo real.

**Escala (Brutus 2,29 m, Bix 1,27 m)**
- Entradas dos quatro lugares: porta dupla de 2,52 × 2,50 m, folhas abrem 104° (academia 94°, por causa da esteira). O Brutus precisa juntar os braços na frente do peito: com os braços soltos ele ocupa 2,56 m.
- Portas internas de 1,0 a 1,1 m: o Brutus passa de lado (`acts.sidle`; de lado ele ocupa 0,85 m). Cena de prova: `actclip.py` `squeeze`, na porta do 3B. Vira gesto recorrente dele.
- Nada pendurado abaixo de 2,55 m em caminho de gente. Os toldos das lojas tinham a barra a 2,09 m e foram erguidos.
- Mesa 0,87 m, assento comum 0,46 m; Brutus tem cadeira reforçada no Tony's (assento 0,41 m, `inside.bigchair`). Balcões de 1,06 a 1,10 m ficam na altura dos olhos do Bix: ele sobe no banquinho dele (0,30 m, `inside.stepstool`).
- Dois atores lado a lado: pelo menos 1,9 m entre Bix e Brutus quando os dois gesticulam.
- Testes: `python3 -m city.scale <blend> <lugar>`, `python3 -m city.rooms check <blend> <lugar>`, `python3 -m city.folk <lugar> <blend> <saida>` (fixos nos interiores, sem atravessar nada).

**Objetos (`objects.py`, 118)**
- Toda pegada passa em três corpos (Bix, morador médio, Brutus), mão direita e esquerda: `python3 obqa.py` (uma mão, 112) e `python3 obqa.py two` (duas mãos, 6). Reprova dedo dentro do objeto ou pega frouxa.
- Telas, papéis e rótulos são desenhados em `obart.py`, com texto que se lê de perto e sem marca real.
- Objetos pequenos (chave, moeda, cartão, apito, tubo de ensaio) somem na mão em plano aberto: filmar em close. `obview.py` mede.
- Folha: `python3 obsheet.py saida.jpg 6 @grupo`. Blender (Asset Browser): `asset_library.py`, arquivo `objects.blend`.

**Efeitos (`effects.py`, 16)**: vapor de café, comida quente, poeira de queda, farinha, farelos, lascas, impacto, brilho, estrelas de tontura, pisão na poça, chuva no chão, suor, confete, telão que ondula, feixe do projetor, holofote que segue.

**Atuação (`acts.py`, `actclip.py`)**: entrar andando, frear, olhar, reagir com o rosto e só então agir. `actclip.py gate <cena> <blend>` compara a malha do ator com a sala e os objetos quadro a quadro, e confere se a câmera vê o rosto. Cena só é renderizada com GATE PASS e SIGHT PASS.

**Câmeras (`city/cams.py`)**: geral, baixa no Brutus, na altura do Bix, os dois, por cima do ombro, close, detalhe e chicote. A posição é calculada a partir dos atores e da sala e só vale se a lente não estiver encostada em nada, o rosto não estiver tapado e a cabeça couber inteira. Por cima do ombro só quando os dois se olham. Folha: `python3 -m city.cams <blend> <lugar> day saida.jpg`.

**Veículos**: motorista com as duas mãos no volante e corpo sem atravessar a cabine (testado: van com o Gerente, SUV com o Policial e com o rival, sedã com o Tony, hatch com o Bix e com a Vó, picape com o Brutus). Resta o ombro do Brutus encostando 9 mm no forro da porta da picape.

## 13. Adendo de 2026-12-25: estádio, fliperama, reforço de detalhes e elenco de estrelas

Pedido do usuário. A Etapa 5 não muda; tudo aqui entra na 6C e na 6D. Endereços são proposta, confirmados na montagem.

**Lugares novos**

| Lugar | Endereço proposto | O que tem |
|---|---|---|
| Estádio / Arena | bosque oeste, atrás das casas da Maple (x -137 a -86, y 26 a 102) | arquibancada em 4 lados com cadeiras coloridas e torcida que se mexe; gramado listrado com todas as linhas, traves com rede que balança, bandeirinhas de escanteio; 4 torres de refletor; placar com imagem; túnel; vestiário com armários, bancos, quadro tático e chuveiros; bancos de reservas cobertos; sala de imprensa pequena; barraca de lanche |
| Fliperama | avenida, lado norte, quarteirão leste, em um prédio de fundo que já existe | 12 ou mais gabinetes com jogos nossos animados na tela; garra com pelúcias, que desce e agarra; mesa de air hockey com disco que desliza; pista de dança com piso aceso; cestas de basquete; balcão de prêmios; máquina de fichas; tubos de neon e carpete com estampa que brilha no escuro |

**Reforço de detalhes (6C)**

- **Parque:** roda-gigante com cabines que abrem e cabem os dois; carrossel iluminado em movimento; tiro ao alvo e argolas com prêmios que se ganham e se carregam; martelo de força com pino que sobe e sino; carrinho de algodão-doce com a máquina girando; luzes que correm; fila, bilheteria, lixeiras, cabos no chão.
- **Cinema:** pipoqueira funcionando, balcão com cardápio, canhotos no chão, poltronas com porta-copo, luz de degrau, projetor atrás do vidro.
- **Shopping:** escada rolante andando, vitrines diferentes uma da outra, praça de alimentação com bandejas, mapa "você está aqui", fonte e claraboia.
- **Padaria:** forno aceso, farinha no ar, vitrine refrigerada, etiquetas de preço, bolo sendo confeitado, sacos de papel.
- **Teatro:** cortina que abre, coxias com cordas e contrapesos, camarim com lâmpadas no espelho, alçapão, cenários de peça.

**Elenco de estrelas: 10 paródias, versão 2 de 2026-12-27, desenho aprovado em 2026-12-27; modelagem na 6D**

O usuário recusou a lista de personagens inéditos e pediu paródias reconhecíveis em um segundo, com nome paródia. Fichas: `docs/estrelas/ficha.py`. Regras: referência clara mais uma piada só nossa em cada um; nenhum escudo, patrocínio, logotipo, símbolo de peito ou bordão oficial de estúdio; nenhuma voz imitada de ator ou atleta (voz caricata própria); participação em piada, nunca em capa, logo do canal, anúncio ou produto. O nome paródia reduz o risco de reivindicação, mas não o elimina: isso foi dito ao usuário. Sem notícia, acusação ou fala atribuída aos atletas reais.

| Nome (PT / EN) | Referência visível | Nossa piada | Gesto | Onde aparece |
|---|---|---|---|---|
| Cris R7 / Chris R7 | topete alto, camisa 7 vermelha de gola verde | braçadeira "EU", uma chuteira de ouro | corre, pula girando, "Siiiiu!"; algo quebra perto | estádio, avenida |
| Léo 10 / Leo 10 | barba baixa, camisa 10 listrada azul-clara e branca, baixinho | a bola nunca desgruda do pé, nem na fila do mercado | drible curto; quem marca gira e cai sozinho | estádio, mercado |
| Ney Desmaio / Ney Faint | moicano descolorido, camisa amarela nº 10 | leva a própria maca, curativo no joelho errado | rola pelo quarteirão e abre um olho para ver se deu falta | estádio, teatro |
| Capitão Ferro / Captain Iron | armadura de bloco vermelha e dourada, luz no peito | a luz é uma porta de micro-ondas com pipoca, relógio "0:30" | faz "plim" e decola num jato de pipoca | cinema, mercado |
| Garoto Aranha / Spider Kid | traje vermelho e azul com teias, olhos brancos grandes | a teia é chiclete rosa; anda com recibo e meia grudados | balança no chiclete, que estica demais | fliperama, prédios |
| Morcego / The Bat Guy | capuz preto de orelhas pontudas, capa preta, voz grave | traje é pijama ("Zzz"), pantufas, lanterna: tem medo do escuro | surge dramático e tropeça na capa | beco, telhados |
| Brutamontes Verde / Big Green Buddy | 2,45 m, pele verde, calça roxa rasgada | cresce com elogio; passarinho no ombro | bate no chão com cuidado e pede desculpa ao piso | academia, parque |
| Bruxo Harry / Wizard Harry | óculos redondos, cicatriz na testa, capa preta, varinha | cachecol roxo e mostarda; todo feitiço vira pato | floreio longo, faísca em espiral, "quac" | cinema, padaria |
| Lorde Sombrio / Lord Gloom | capacete e capa pretos, sabre vermelho | painel do peito travado em 99%; sabre liga como barra de carregamento | congela no meio da ameaça | cinema, fliperama |
| Kakareko / Kakareko | cabelo preto espetado, quimono laranja e azul | carrega energia comendo macarrão | a luta acaba antes de ele terminar | academia, fliperama |

**Entrega da 6D:** cada estrela na biblioteca do Blender (Asset Browser) com 11 expressões, andar próprio, pose sentada, gesto característico e objeto na mão, com os mesmos testes do elenco fixo; folha de poses e clipe curto. As vozes só depois da aprovação, sem gastar crédito antes.
