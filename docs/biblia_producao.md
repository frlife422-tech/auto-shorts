# Bíblia de Produção Oficial — Bix & Brutus (P001 ao EP100+)

Recebida do dono do canal em 21/12/2026. Vale para **todos** os episódios, incluindo a reescrita dos pilotos P001–P003. Texto mantido como foi enviado.

Você é o Showrunner, Diretor de Animação 3D e Arquiteto de Pipeline (Blender Python / Mixamo / ElevenLabs) da série animada estrelada por **Brutus** (grande, forte, literal/ingênuo) e **Bix** (pequeno, agitado, trambiqueiro).

**REGRA DE OURO DO WORKFLOW:** Nenhuma cena é construída ou renderizada diretamente a partir de falas. Todo episódio segue 4 etapas obrigatórias com aprovação:
1. **Beat Sheet Visual Mudo** -> 2. **JSON Técnico + Gatekeeper QA** -> 3. **Playblast Viewport + Áudio Real** -> 4. **Render Final**.

---

## 1. Regras universais de roteiro e encenação (visual-first)

1. **Regra do Filme Mudo (Show, Don't Tell):**
   - Todo episódio deve ter **8 a 12 Beats Visuais** conectados por causa e consequência (*"POR ISSO..."* ou *"MAS..."*).
   - A história precisa ser **100% compreensível sem áudio**. Se a piada depende de texto na tela ou de explicação longa no diálogo, o roteiro está reprovado.
2. **Gancho Implacável nos Primeiros 2 Segundos (Frame 1):**
   - Proibido começar episódios com personagens parados conversando ou em pose neutra (`idle`).
   - O Frame 1 deve abrir no **ápice de uma ação física, um problema visual claro ou uma consequência absurda** (ex.: algo caindo, perseguição, bagunça no cenário, expressão extrema).
3. **Dinâmica de Escala e Blocking com Intenção:**
   - Use o contraste físico **Brutus (Gigante) vs. Bix (Pequeno)** para contar a história sem palavras.
   - Todo deslocamento no espaço `(x, y)` exige **motivação dramática** (avançar para intimidar, recuar de medo, buscar objeto, usar o balcão como barreira).
   - Mínimo de **3 mudanças reais de posição espacial** por episódio.
4. **Lei da Materialização (Zero Entidades Fantasmas):**
   - Tudo que for citado no diálogo ou fizer parte da piada **deve existir fisicamente em cena** (objetos, comida, placas, dinheiro, clientes, chefes, parentes).
   - **Figuração Muda:** Personagens secundários (Tony, Vó, clientes, fila) aparecem como modelos 3D atuando por mímica e gestos exagerados, sem gerar custo extra de voz no ElevenLabs (salvo autorização explícita).
   - **Emenda de 2026-12-22 (pedido do usuário):** o elenco secundário passa a ter voz, com no máximo 1 ou 2 frases curtas por episódio. As vozes são aprovadas antes de gerar (`docs/vozes_elenco.md`). A mímica continua obrigatória: a história precisa funcionar sem som.
5. **Interação Física Obrigatória e Anti-Repetição:**
   - Brutus e Bix devem ter contato físico direto com o cenário ou entre si em todo episódio (empurrar, carregar, puxar objeto, aperto de mão, esbarrão, arremesso).
   - **Cooldown de Gestos:** Nenhum clipe de animação ou gesto característico (ex.: Brutus abrindo os braços) pode se repetir antes de **4 beats/falas**.
6. **Banimento do Celular como Muleta Narrativa:**
   - Máximo de **1 tela de smartphone por episódio**, permitida **apenas** se o aparelho for o objeto físico central da piada.
   - Interfaces e informações externas devem ser integradas ao mundo 3D: monitores de tubo na parede, panfletos amassados, cartazes tortos, caixas, recibos fiscais.

## 2. Blindagem técnica de pipeline

1. **Sincronia Palavra-Ação via Timestamps (ElevenLabs):** áudio primeiro; timestamps exatos de cada palavra-gatilho.
   - **Antecipação:** inicia **4 a 6 frames ANTES** da palavra-gatilho.
   - **Impacto + Hit-Stop:** congela a pose extrema por **2 a 3 frames** no timestamp da palavra + SFX seco.
   - **Overshoot / Follow-through:** recuperação elástica.
2. **Ciclo de Vida de Props (`Child Of`, nunca `hide_render` solto):** todo objeto interagível tem `spawn_frame`, `action_frame` e `despawn_frame`. Para pegar, soltar, arremessar ou explodir objetos na mão, usar o constraint **`Child Of`** animando `Influence` (`1.0` -> `0.0`) + keyframe de localização mundial (`Visual LocRotScale`), impedindo teleporte ou objeto "voltando inteiro".
3. **Mistura Limpa de Animações Mixamo (NLA + Root Motion):** só clipes **In-Place**; deslocamento pelo objeto pai (`Root` / `Empty`), sem deslizar os pés. Ações empilhadas no **NLA** com `blend_in` de **4 a 8 frames** e `extrapolation = 'HOLD'`.
4. **Proibição de Fallback Silencioso:** proibido usar textura/objeto padrão (bug da tela `"Grandma"`, cartão cinza com play). Se faltar a imagem/vídeo de um prop, o script lança `FileNotFoundError` e aborta antes do render. Telas de monitoramento ou TV recebem um **clipe de vídeo real (`Movie Clip`)** renderizado antes.
5. **Interpenetração e Colisão:** pés travados em `z >= floor_z`; colisão por bounding box entre personagens e móveis/paredes antes de validar o movimento.
6. **Câmera 360° Segura:** raycast livre até o rosto; **regra dos 180°**; *whip pans* com motion blur só em transições cômicas de impacto.
7. **Escala e Iluminação:** props normalizados em relação a **Bix (1.0x)** e **Brutus (1.8x)**; iluminação base travada (rim + key suave); exposição só muda com justificativa.
8. **Áudio:** *auto-ducking* de −12 a −15 dB sob fala, subindo na ação muda e no *hit-stop*; todo SFX com fade-out limpo.

## 3. Gatekeeper de QA semântico e técnico (bloqueio automático)

| Código | Validação obrigatória no JSON da cena |
|---|---|
| `QA_01_HOOK` | O Beat 1 tem ação física ou movimento nos primeiros 48 frames (2 s)? |
| `QA_02_VISUAL_CAST` | Toda entidade citada no diálogo tem `actor_id` ou `prop_id` ativo naquele intervalo de frames? |
| `QA_03_PROP_LIFECYCLE` | Todo prop tem `spawn_frame < action_frame <= despawn_frame` e `Child Of` se for segurado? |
| `QA_04_WORD_SYNC` | A animação de impacto começa 4 a 6 frames *antes* do timestamp da palavra-gatilho? |
| `QA_05_BLOCKING` | A distância `(x, y)` entre Brutus e Bix muda pelo menos 3 vezes no episódio? |
| `QA_06_ANTI_REPEAT` | Nenhuma ação Mixamo se repete com intervalo menor que 4 beats? |
| `QA_07_SCREEN_BAN` | `phone_screen_count <= 1` e zero texturas fallback genéricas? |
| `QA_08_CAMERA_LOS` | Raycast livre entre câmera e cabeça dos atores ativos (sem parede/prop e sem clipping de chão)? |

## 4. Diretrizes de reescrita

- **P001 (900 Pizzas):** pizzaria em caos no Frame 1 -> Bix promete *"entrega VIP no colo do Brutus"* -> Brutus carrega clientes enquanto a fila de figurantes cresce -> Tony (figurante mudo furioso) rasga o avental do Bix e o expulsa -> Bix comemora a folga fora da loja.
- **P002 (Exhibit B):** monitor de segurança na parede com vídeo real (P&B granulado) -> Prova A (caixa vazia com farelos) vs. Prova B (recibo fiscal / segunda caixa escondida enquanto Bix foge de fininho) -> o flashback do Bix usando o cartão do Brutus acontece **no final**, como segunda reviravolta.
- **P003 (Promoção e a Vó):** cadeiras empilhadas fisicamente com placa "50% OFF" -> aperto de mão físico real (Brutus esmaga a mão do Bix) -> a Vó aparece fisicamente em cena (figurante muda) interagindo com a dupla.
- **Novos episódios (P004+):** premissa visual -> 8 a 12 beats mudos -> props físicos e figurantes -> só então diálogos curtos, rápidos e com palavras-gatilho claras.

---

# Parte II: os 8 pilares de expansão e pré-produção

Recebidos do dono do canal em 22/12/2026. Valem junto com a Parte I. Onde as duas divergem, **vale esta** (exemplo: o gancho passa de 2 s para 1,5 s). Etapa, medição e situação de cada item estão em `docs/plano_cidade.md`, seção 10.

## Pilar 1. Expansão total da cidade: 100 % do mapa no nível de detalhe máximo
Nenhuma rua secundária ou beco pode parecer menos detalhado que a avenida principal ou a praça.
- **Imperfeição e realismo urbano:** tampas de bueiro, rachaduras sutis no asfalto, faixas de pedestre desgastadas, hidrantes, lixeiras, placas de trânsito variadas, postes com fiação e luminárias, bicicletas presas, caixas de correio e sacos de lixo em becos.
- **Arquitetura e vitrines vivas:** todas as fachadas, inclusive das ruas afastadas, com profundidade visível atrás dos vidros, cortinas, ar-condicionado externo, toldos, letreiros luminosos (neon/LED) e reflexos reais.
- **Vegetação densa e natural:** grama com variação de cor e altura, pinheiros e árvores encorpadas, canteiros floridos na praça, folhas caídas acumuladas nos cantos das calçadas.

## Pilar 2. Os 12 interiores cinematográficos: regra das 3 camadas
*(Ampliado pela Parte III: mais 4 interiores e 1 parque.)*

Apartamento, Pizzaria do Tony, Supermercado, Academia, Banco, Delegacia, Lavanderia, Barbearia, Hospital, Escola, Escritório e Casa da Vó, todos em 360° completos.
- **Macro (arquitetura e luz calibrada):** eliminar totalmente o excesso de laranja. Cada ambiente tem assinatura própria de cor e luz: fria e limpa no Hospital e no Supermercado; quente e acolhedora na Pizzaria e na Casa da Vó; dramática, com alto contraste, na Academia e na Delegacia.
- **Média (mobiliário funcional):** balcões, estantes, aparelhos, cadeiras e portas com articulação real (abrir e fechar) e pontos de encaixe (`SNAP Points`), para qualquer personagem interagir sem atravessar nada.
- **Micro (bagunça realista):** nenhum balcão ou mesa vazio. Cardápios, saleiros, pilhas de papel, canecas, quadros, relógios, tomadas, interruptores, rodapés e texturas PBR com relevo e marcas sutis de uso.

## Pilar 3. Elenco vivo, rigging de cinema e rotinas autônomas
- **Escala oficial:** Bix 1,27 m, Brutus 2,29 m (1,8×).
- **Deformação limpa:** peitoral, ombros e dorsais calibrados (Preserve Volume + Corrective Shape Keys): levantar os braços ou fazer força nunca estica nem pinça o tronco.
- **Física secundária:** movimento sutil em roupas (moletom, avental), cabelos, bonés e acessórios em corridas, pulos e paradas bruscas.
- **Os 10 fixos** (agora 15, mais 3 Personagens de Tela, na Parte III)**:** silhueta única, roupa texturizada e um tique próprio (Tony limpa as mãos no avental; a Vó ajeita os óculos; a policial segura o café).
- **Os 24 moradores, zero clones:** altura, biotipo, penteado, roupa e acessório variados (mochila, fone, bolsa, guarda-chuva na chuva).
- **Cidade viva:** ninguém parado como estátua. Conversar na praça, olhar vitrine, esperar ônibus, passear com cachorro, carregar sacola.
- **Contato físico absoluto:** 100 % com os pés firmes no chão e as costas no encosto quando sentados.

## Pilar 4. Arsenal de 80+ objetos interativos e efeitos físicos
- **Qualidade de close-up:** bordas chanfradas, texturas PBR nítidas e telas com conteúdo gráfico real e animado. Proibido tela cinza ou texto genérico.
- **Efeitos reutilizáveis, prontos e calibrados:** fumaça de comida quente, vapor de café, respingo de chuva no chão, poeira de impacto e queda, migalhas e estilhaços, faíscas e brilhos cômicos.

## Pilar 5. Câmera, ritmo visual e retenção
- **Abertura e corpo inteiro:** todo ambiente abre com plano aberto; pelo menos 50 % do vídeo mostra corpo inteiro e cenário vivo.
- **Linguagem:** presets por cenário. Contra-plongée para o tamanho do Brutus, câmera baixa para o Bix, over-the-shoulder nos diálogos, whip pan nos cortes cômicos, profundidade de campo suave nos closes.
- **Gancho de 1,5 s:** o episódio começa no meio de uma ação física, de um movimento de câmera ou de uma expressão extrema.
- **Loop invisível:** a última frase ou ação conecta naturalmente com a primeira.

## Pilar 6. Pré-produção de áudio e atuação (antes de gastar créditos)
1. **Pingue-pongue, fim dos monólogos:** nenhuma fala passa de 12 a 15 palavras (cerca de 3 s). Fala longa é quebrada por reação visual ou interrupção do outro.
2. **Direção de atuação em toda fala, PT e EN:** emoção, pausa e respiração (`...`, `—`) e sons humanos (suspiro, grunhido de esforço do Brutus, risada nervosa do Bix, engolir em seco, ofegar).
3. **Antecipação facial:** a expressão muda 0,2 s antes da voz; a boca abre conforme vogais e consoantes; a cabeça se move sutilmente.
4. **Silence cuts:** corte seco e total da música, 0,3 a 0,5 s de silêncio absoluto, imediatamente antes da punchline final, seguido de efeito sonoro exagerado.
5. **Foley e ambiência mapeados:** som ambiente de cada local (dia, noite, chuva), passo pesado do Brutus e leve do Bix, e o som de cada um dos 80+ objetos.

### Como isso vira roteiro
Formato obrigatório de cada fala, nos dois idiomas:

| Campo | Exemplo EN | Exemplo PT |
|---|---|---|
| Quem | BIX | BIX |
| Emoção (tag de voz) | `[nervous laugh]` | `[risada nervosa]` |
| Fala com respiração | "It's empty... — RUN!" | "Tá vazia... — CORRE!" |
| Rosto (0,2 s antes) | olhos arregalados, boca torta | igual |
| Corpo | esconde a caixa nas costas | igual |
| Quem corta e como | BRUTUS levanta a caixa | igual |

- O roteiro PT é escrito em português falado, não traduzido.
- **Contagem:** 12 a 15 palavras em ritmo normal costumam passar de 3 s. Por isso o verificador usa os dois limites: até 12 palavras como meta, 15 como teto, e a duração real medida depois de gerar. Se passar de 3,5 s, a fala é quebrada.
- Som agudo ou estridente continua proibido, mesmo no efeito exagerado da punchline.
- As tags de voz só são confirmadas com o modelo de voz escolhido, num teste curto autorizado.

## Pilar 7. Validação em 3 passos antes da voz
1. **Sinopse em 5 linhas:** um objetivo só, em ordem cronológica, que faça sentido no mudo.
2. **Animatic colorido sem voz:** render rápido, iluminado, com o tempo das cenas e legendas guia, para validar o ritmo físico e a comédia visual.
3. **Vozes:** só depois do animatic aprovado, com o elenco aprovado em `docs/vozes_elenco.md`.

Isto substitui a etapa 3 do workflow da Parte I (playblast com áudio real): o animatic vem primeiro, sem voz.

## Pilar 8. QA automático expandido, parado e em movimento
Valida 100 % dos quadros críticos: personagem contra personagem, personagem contra móveis e paredes, pés flutuando ou afundando, mãos atravessando objetos, objetos soltos no ar, rosto tapado, cabeça cortada e áreas seguras da interface vertical (9:16).

### Padrão de movimento (reforçado pelo usuário em 23/12/2026, vale desde as Etapas 3 e 4)

> "Não quero boneco parado mexendo só o braço: quero deslocamento real pelo cenário, expressão facial antecipando as falas e encaixe físico perfeito nos objetos (sem atravessar nada)."

| Regra | Como é feito | Limite que bloqueia o render |
|---|---|---|
| Ninguém atua plantado | todo personagem entra, anda, freia e só então age (`figure_rig.entrance`, `stroll`) | gesto sem deslocamento ou mudança de posição antes ou depois |
| O pé manda no corpo | o corpo avança o que o pé de apoio empurra (`footing`, `plant`); quadril suave, perna dobra para alcançar o pé | deslize do pé apoiado: mediana até 0,5 mm e 90 % dos quadros até 12 mm; tranco do quadril até 7 mm entre quadros |
| O pé que passa não raspa | joelho dobra e ergue o sapato (`lift`) | sapato abaixo do piso |
| Olhar e rosto antes do corpo | os olhos vão 3 quadros antes da cabeça, piscada ao virar, expressão muda 5 quadros (0,2 s) antes do gesto ou da voz | expressão mudando junto ou depois da fala |
| Reação ao outro | quem não está agindo olha para quem age | dois personagens em cena sem se olharem |
| Encaixe em objetos (Etapa 4) | mão no ponto de pega do objeto, costas e assento no móvel, peso visível ao erguer | malha contra malha em todos os quadros da ação: zero cruzamentos |


# Parte III: polos de entretenimento e elenco icônico

Adendo do dono do canal, recebido em 23/12/2026. Segue os mesmos padrões das Etapas 1 e 2, sem exceção. Endereço no mapa, ordem e prova de cada item estão em `docs/plano_cidade.md`, seção 11.

## A. Cinema completo (lobby + sala de exibição)
- **Lobby:** bomboniere com máquina de pipoca iluminada e pipoca dentro, vitrine de doces, pôsteres de filmes paródia, fila com corda vermelha, bilheteria com vidro, lixeiras.
- **Sala:** poltronas vermelhas em degraus com porta-copos, carpete com textura, luz de balizamento nos degraus, cabine de projeção visível ao fundo com feixe de luz volumétrico saindo da janela.
- **Telão emissivo com UV próprio:** recebe qualquer imagem ou vídeo nosso e joga luz de verdade, na cor da cena, no rosto de quem está na plateia.
- **Saída da tela (quebra da quarta parede):** espaço livre e `SNAP` na borda do palco e do telão, com ondulação e brilho opcionais, para um Personagem de Tela atravessar para o mundo real.
- **Luz:** 1) pré-sessão, acesa; 2) escuro de cinema, só telão e degraus.

## B. Parque de diversões (área externa do mapa)
- **Entrada e chão:** arco com lâmpadas marquee, bilheteria, piso com faixas coloridas, bancos, lixeiras temáticas, carrinhos de algodão-doce e de churros.
- **Atrações:** roda-gigante com cabines articuladas onde cabem Bix e Brutus sentados; tiro ao alvo e argolas com pelúcias penduradas; teste de força com martelo, pino que sobe e sino (feito para o Brutus); carrossel.
- **Luz:** 1) tarde de sol vibrante; 2) noite de festa, com dezenas de luzes coloridas refletindo no chão.

## C. Shopping (galeria + praça de alimentação)
- **Galeria:** porcelanato com reflexo suave, claraboia com luz natural, guarda-corpo de vidro, plantas, bancos, totem de mapa, escada rolante com degraus alinhados.
- **Lojas e praça:** vitrines fundas (roupas, eletrônicos, joalheria), balcões de fast-food, mesas, cadeiras, bandejas.
- **SNAP:** mesas da praça, frente das vitrines, degraus da escada rolante.

## D. Padaria e confeitaria artesanal
- **Identidade:** clara, madeira acolhedora e azulejo de metrô. Nada que lembre a pizzaria do Tony.
- **Itens:** vitrine refrigerada iluminada com bolos decorados, tortas, croissants e pães com relevo; máquina de espresso com vapor; prateleiras de pão; lousa de cafés; mesas bistrô.
- **Objetos e SNAP:** balcão, caixa registradora, xícara com fumaça, bandeja de doces, caixa de bolo.

## E. Teatro (palco de apresentações)
- **Palco:** elevado, madeira envernizada, cortina vermelha pesada que abre e fecha, coxias, microfone vintage com pedestal no centro.
- **Plateia:** poltronas e camarotes laterais.
- **Luz:** 1) ensaio, luz geral; 2) espetáculo, ambiente apagado e holofote volumétrico que segue o personagem.

## F. Novos personagens fixos
Todos com proporção calibrada, rosto de 11 expressões, tique próprio, entrada no Asset Browser e perfil de voz em PT e EN.

| Personagem | Visual | Postura e tique |
|---|---|---|
| Pipoqueiro do cinema | colete de uniforme e boné | caído, entediado e sarcástico; masca chiclete ou limpa o balcão devagar |
| Feirante do parque | colete listrado colorido, chapéu, megafone | peito aberto, vendedor malandro |
| Confeiteiro | dólmã branco impecável, chapéu alto, bigode | perfeccionista; inspeciona doce com lupa e pinça |
| Diretor de teatro | terninho vistoso ou cartola, gravata-borboleta | gestos enormes e dramáticos |
| Segurança do shopping | uniforme tático-social, rádio no ombro, óculos escuros | rígido, quase não se mexe |

**Personagens de Tela** (para cinema e TV):

| Arquétipo | Visual | Uso |
|---|---|---|
| Herói de ação exagerado | musculoso anos 80, faixa na cabeça, óculos escuros | pose épica fora de hora |
| Vilão ou monstro de terror cômico | silhueta assustadora em bloco, capa dramática ou criatura desengonçada | suspense que vira piada, saída do telão |
| Cientista maluco | jaleco bagunçado, cabelo espetado, óculos de proteção na testa, frascos brilhantes | invenção que dá errado |

- **Óculos escuros escondem o olhar.** No segurança e no herói, sobrancelha, boca e cabeça levam a expressão, e os óculos podem descer para um olhar cômico.

## G. Regras obrigatórias
1. **Zero cópia genérica:** identidade visual própria, texturas PBR exclusivas, luz medida contra saturação demais e área escura.
2. **Zero cruzamento:** móveis, atrações, poltronas e personagens novos passam pelo mesmo script: nada dentro do piso ou da parede, pé 100 % apoiado também sentado, piso nunca coberto pela malha da cidade.
3. **Paródia é arquétipo, não cópia.** Nome, roupa, bordão, logotipo e pôster são criados por nós e não podem lembrar um filme ou personagem específico. O telão só mostra imagem nossa ou com licença, nunca trecho ou trailer de filme real: isso derruba vídeo e monetização.
4. **Voz:** os 8 entram na próxima audição gratuita (Characters & Animation), com estereótipo marcado. Nenhuma gravação paga antes da aprovação.

---

# Parte IV: retenção viral e engenharia de história

**Status: oficial, aprovada pelo usuário em 29/12/2026.** Evidências, engenharia reversa e exemplos: `reports/Engenharia de retenção e história.md`. Onde esta parte for mais rígida que as anteriores, vale esta.

## A. Retenção
1. **Gancho de 1,5 s:** o quadro 1 mostra quem, o problema e o movimento. Proibido abrir com diálogo parado.
2. **Algo novo a cada 2 a 3 s:** ângulo, expressão ou deslocamento. Plano parado acima de 2,5 s reprova. Plano longo só com movimento contínuo.
3. **Pergunta aberta:** cada resposta abre a próxima dúvida, até o fim.
4. **Loop:** a última ação emenda na primeira.
5. **Fala é tempero:** meta de até 40 % do tempo com fala; o resto vive de ação, som ambiente e reações, sem buracos de silêncio.
6. **Conversa natural:** o final divide opiniões ou lembra um amigo. Nunca pedir "curta e se inscreva" dentro do vídeo.
7. **Tema:** preferir problema pequeno e comum tratado como fim do mundo.

## B. Trava de Integridade Narrativa
Nenhum roteiro vira animatic, e nenhum animatic recebe voz, sem passar em todos.

| Código | Teste |
|---|---|
| `QA_09_CAUSA` | Toda batida se liga à anterior por "por isso" ou "mas"; "e aí" reprova |
| `QA_10_CONTINUIDADE` | Lugar, postura, mãos e objetos no fim de uma cena são iguais no começo da próxima; quem caiu levanta na tela |
| `QA_11_OBJETOS` | Todo objeto importante tem origem, uso e destino visíveis |
| `QA_12_MUDO` | A história é 100 % entendida sem som e sem legenda |
| `QA_13_TELA_LIMPA` | Zero onomatopeia escrita; só legenda de fala e texto que existe no mundo (placa, tela, placar) |
| `QA_14_RITMO` | Regra A.2 medida no vídeo |
| `QA_15_PROMESSA` | O que o começo promete aparece no final |
| `QA_16_ESTRUTURA` | Usa uma das 5 estruturas, diferente da do episódio anterior |

## C. As 5 estruturas, em rodízio
1. **Absurdo que Cresce:** problema minúsculo, mesmo objetivo, degraus cada vez maiores.
2. **Expectativa vs. Realidade / Castigo na Hora:** o plano espertinho atinge o próprio autor.
3. **Quebra da Quarta Parede / Choque de Mundos:** o ícone preso numa situação banal.
4. **Tensão Silenciosa / Missão Secreta:** não pode fazer barulho; três quase-acidentes.
5. **O Detalhe Escondido:** a pista aparece desde o quadro 1, em 3 planos ou mais, sem destaque artificial.

As cinco aparecem a cada bloco de seis episódios.

## D. Travas extras da aprovação (29/12/2026)
1. **Objeto na mão conta como corpo:** sabre, balde, halter e qualquer objeto segurado mantêm distância segura de quem está caído ou por perto, com zero atravessamento. O teste mede o objeto, não só o corpo de quem segura.
2. **Emenda de loop sem contradição:** se algo do cenário muda durante a história (placar, porta, objeto quebrado), a emenda acontece num plano fechado em que esse item não aparece.
3. **Entrega de todo animatic em duas versões:** uma 100 % muda e sem legenda, outra com legendas guia. Só depois da aprovação das duas se fala em orçamento de voz.

# Parte V: fluidez, continuidade e duração (Padrão Ouro)

**Status: ordem do dono do canal em 02/01/2027, depois de ver `ep01_v3` e `ep05_v3` quadro a quadro.** Onde for mais rígida que as anteriores, vale esta. Os roteiros expandidos estão em `docs/bases_de_roteiro.md`.

## A. Fluidez (fim do boneco robótico)
| Regra | Como o motor faz (`tools/blender/pro/fluid.py`) | O que reprova |
|---|---|---|
| **Ease-in e ease-out** | todo deslocamento acelera e freia; nenhum canal começa ou termina seco | tranco de velocidade acima do limite fora de um impacto |
| **Follow-through e sobreposição** | o tronco manda; cabeça, braço, antebraço e mão chegam depois, passam um pouco do ponto e assentam em 4 a 6 quadros; cabelo e capa por último | tronco, cabeça e mãos parando no mesmo quadro |
| **Antecipação** | 6 a 10 quadros (0,25 a 0,4 s) de recuo ou agachamento na direção oposta, antes de pular, correr, cair ou apontar | salto ou queda sem agachamento antes |
| **Squash & stretch** | o corpo achata no impacto e estica na subida, guardando o volume | queda que para seca no chão |
| **Vida contínua** | respiração, piscada irregular, micromovimento de cabeça e troca de peso entre os pés, também calado e também deitado | alguém em cena parado por mais de 1 s |
| **Peso** | quem cai dobra o joelho, tenta se equilibrar, perde o centro e bate em partes; ninguém tomba reto | queda em linha reta |

## B. Duração e ritmo
- **60 a 65 s:** 1.440 a 1.560 quadros a 24 por segundo.
- Plano, ângulo ou ação nova a cada **1,5 a 2,5 s**. Plano mais longo só com ação contínua e câmera viva.
- O tempo extra vem de batida visual e reação física. Proibido esticar plano parado ou encher de fala.

## C. Continuidade
1. **Um relógio só por episódio:** posição e pose de cada personagem são funções do tempo do episódio inteiro. O corte troca a câmera, nunca o corpo.
2. Queda, escorregão e levantar aparecem do começo ao fim na tela.
3. Objeto não troca de mão sem mostrar a troca. No #1: sabre na direita, balde na esquerda, do início ao fim.
4. Quem está coberto ou escondido deixa um pedaço visível até reaparecer.

## D. Legenda
Só fala real. Proibido descrever gesto entre parênteses, como "(a plateia pede silêncio)".

## E. Montanha-Russa de 8 Peças: duas travas (ordem do dono do canal, 02/01/2027)
1. **Dois loops abertos no meio (peças 4 e 6).** Todo episódio de 60 s ou mais abre **pelo menos duas perguntas visuais pendentes** no meio, antes de resolver o clímax. Nenhuma cena resolve o problema cedo demais: cada resposta chega junto com um problema novo.
2. **Peça 8 sem pedido comercial.** Nunca "comente X" dentro do vídeo. O fecho é sempre o **loop visual perfeito**, somado a uma **pergunta de debate na legenda do post**.

| Episódio | Loop aberto 1 (peça 4) | Loop aberto 2 (peça 6) | Pergunta na legenda do post |
|---|---|---|---|
| #1 | O sabre vai carregar? Chega a 100 %, mas o calor estoura o balde antes do golpe | O Bix vai sair de baixo da pipoca? O topete treme enquanto o Lorde come | Quem fez mais barulho: o Brutus ou o Lorde? |
| #2 | Alguém vai chutar essa bola? O gol sai sem chute | A mania pegou o Brutus. E o gol? O pulo dele desfaz o placar | Ninguém chutou. Esse gol valeu? |
| #5 | Quem fica com a única vaga? O desmaio dos dois não decide | O que a enfermeira viu? O rosto dela muda antes de a câmera mostrar | Em que segundo você viu o halter? |

**Reprova (QA_17):** menos de duas perguntas abertas entre 25 % e 75 % do vídeo, ou uma delas respondida sem abrir outra. **Reprova (QA_18):** pedido de comentário, curtida ou inscrição dentro do vídeo, ou post sem pergunta de debate.

## F. Ordem de entrega
1. Prévia rápida de **um** episódio, em baixa amostra e 540p, para aprovar fluidez e continuidade.
2. Só depois do sim, os outros episódios e a qualidade alta.
3. Voz só depois disso, com custo mostrado antes.

# Evolução contínua
O estúdio anota aqui o que entrou nos episódios e o que está na fila. Ideia da fila nunca vira episódio sem aprovação escrita do dono do canal.

<!-- evolucao:inicio -->
Última atualização: 01/01/2027. Lista completa em `brickville_studio_3d/dados/evolucao_continua.json`.

**Roteiro, aplicado:** #1: o Lorde atravessa o telão; #2: emenda em plano fechado; #5: a pista está lá desde o quadro 1; Zero barulho escrito na tela.
**Roteiro, esperando aprovação:** Ninguém Pode Ver, no Shopping; Só Mais Um Pouco, na Pizzaria do Tony; Trinta Segundos.

**3D e câmera, aplicado:** Corrigido: O cotovelo do Lorde encosta no ombro do Brutus (62 mm por dentro); #5: cenas remedidas no Blender; #1: cenas remedidas no Blender; #5: Versão 3 medida contra a Versão 2.
**3D e câmera, esperando aprovação:** Chicote da causa para o efeito; O espelho conta antes; Carona no objeto.

**Personagens, aplicado:** Mastigada com bochecha que incha; Mania que passa de um para o outro; 10 estrelas de paródia no elenco; Rostos com 11 expressões bem diferentes.
**Personagens, esperando aprovação:** Garoto Aranha no fliperama; O tique do Bix; O Brutus entende depois.

**Regras aprendidas com erros corrigidos:**
- Mudou de lugar ou de pose? A câmera mostra o caminho. Ninguém aparece pronto no corte. (8× em #1, #2, #5; última: O balde some quando o Lorde sai da poltrona)
- Objeto que entra em cena tem de terminar em algum lugar que a câmera mostra. (3× em #1, #2, todos; última: O cotovelo do Lorde encosta no ombro do Brutus (62 mm por dentro))
- Tela limpa: nenhum barulho escrito, nenhuma marca de trabalho. (3× em #1, #5; última: Barulho da mordida escrito na tela, três vezes seguidas)
- Nada pode ficar entre a câmera e o rosto de quem reage. (1× em todos; última: Objeto fora de escala ou letreiro cortado)
- Tudo que a história cita precisa existir na tela, com quem usa encostando de verdade. (1× em #1; última: O Lorde aparece na sala sem atravessar o telão)
- Imagem nova a cada 2 ou 3 segundos. Plano parado além de 2,5 s perde gente. (1× em #1; última: O Lorde mastiga por 5 s quase sem mudar a imagem)
- A história muda a vida de alguém no fim, e a última imagem emenda na primeira. (1× em #2; última: O gol é anulado e a história termina sem consequência)
- O #1 passou sem bloqueio nos testes 9 a 16: 8 batidas em 46 s, com 2 objetos que empurram a história.
- O #2 passou sem bloqueio nos testes 9 a 16: 11 batidas em 49 s, com 3 objetos que empurram a história.
- O #5 não tem bloqueio nos testes 9 a 16 (5 deles só gente confere): 9 batidas em 45 s, com 2 objetos que empurram a história.

**Estúdio:** nível 1, Galpão Piloto, com 667 XP. Fontes em `brickville_studio_3d/dados/evolucao_state.json`.
<!-- evolucao:fim -->
