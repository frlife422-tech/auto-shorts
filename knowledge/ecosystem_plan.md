# Ecossistema Bix & Brutus — mapa de status

Especificação do usuário (dez/2026): ecossistema modular em Blender para animações 9:16 virais.
Legenda: ✅ feito e testado · 🟡 parcial · ⏭️ próximo · 💤 depois.
Código: `tools/blender/pro/` (tudo gerado por código, roda no farm do GitHub Actions).

## 1. Personagens

| Item | Status | Como está |
|---|---|---|
| Contraste de silhueta (Brutus massivo, Bix pequeno) | ✅ | `blocky.py` SPEC (proporções por personagem) |
| Escala aplicada, pivô na sola (Z=0) | ✅ | armature com origem nos pés; `chars.ground()` confere |
| Biblioteca de expressões | ✅ | `faces.py`: neutral, happy, angry, sad, shocked, smug, tired, **suspicious** (uma sobrancelha arqueada), **panic** (pupila mínima, grito, suor), **scheming** (sorriso de lado, olhar de canto), **rage** (V, dentes cerrados, rubor, marca de raiva, tremor), **shock_x** (choque extremo) |
| Pupila dilata/contrai independente | ✅ | `faces.draw(..., pupil=0.3..1.5)` |
| Tremor na raiva/pânico | ✅ | `faces.TREMBLE` + jitter por frame em `scene.py` |
| Squash & stretch | ✅ | `acting.squash()` no corpo inteiro (volume preservado), em pulo, susto, impacto, soco na mesa, double take, queda |

Nota honesta: os rostos são **decalques 2D desenhados por código** (não shape keys). Na prática, isso dá o mesmo resultado (boca por fonema, olhos, sobrancelhas, pupila), com traço limpo de cartoon. Shape keys só fariam sentido com cabeças esculpidas.

## 2. Biblioteca de animação

| Item | Status | Como está |
|---|---|---|
| NLA limpo, nomes padronizados | ✅ | trilhas `base`, `talk`, `act<frame>` (uma por ação, nunca colidem) |
| Idle com personalidade | 🟡 | idle de mocap + fala; ⏭️ variação Brutus imponente / Bix inquieto olhando em volta |
| Andar com foot locking / sorrateiro / corrida desesperada | ✅ | `locomotion.py`: walk, sneak (olhando para os lados), run (inclinado; Brutus pesado com impacto nos passos); velocidade medida da passada de cada personagem (pé plantado não desliza); no roteiro: `"move": {"to": ponto|"other"|"away"|[dx,dy], "style": ...}`, desvia de móveis, para antes da parede, câmera acompanha de lado |
| Celular (luz da tela no rosto) | ✅ | `phone` / `phone_show`, tela emissiva gerada (chat ou vídeo) |
| Flexionar, dar de ombros, facepalm, apontar, rosca, braços cruzados, mão no queixo | ✅ | `flex, shrug, facepalm, point, curl, cross, think` |
| Double take | ✅ | `double`: olha, volta, vira de novo arregalado (ciclo de 36 frames) |
| Pegar da mesa / entregar / jogar / tropeçar e cair / bater na mesa / pular de susto | 🟡 | ✅ `slam`, `fright` (pula pra trás), `flop` (cai), `give` (entrega); ⏭️ `throw` (objeto em arco), `pickup` com objeto da mesa, tropeço |
| Pulo, agachamento, golpe, soco, dança | ✅ | mocap (Quaternius UAL, CC0) + arco de altura no objeto |

## 3. Props

| Item | Status | Como está |
|---|---|---|
| Celular com tela trocável emissiva | ✅ | `props.phone` + `phone_screen()` |
| Presente com tampa articulada + conteúdo | ✅ | `gift` / `open_lid`; o plano de treino sobe da caixa |
| Halter | ✅ | `dumbbell` (metal rugoso) |
| Pizza (fatia) / caixa de pizza | 🟡 | fatia ✅ com **fio de queijo pendurado balançando** (`cheese_string`); caixa no cenário assenta na mesa; ⏭️ caixa que abre na mão |
| Meias | ✅ | `socks` |
| Planta com SSS | ✅ | `plant`: vaso de cerâmica esmaltada, terra, folhas com subsurface (luz atravessa) |
| Maço de dinheiro / chuva de notas | ✅ | `cash`, act `rain` (notas voam e ficam no chão) |
| Carteira vazia com mariposa | ✅ | act `wallet` |
| Cartão APROVADO/RECUSADO | ✅ | act `card`, troca EN/PT sozinho |
| Placa/plaquinha de meme/preço | ✅ | act `sign`, texto vindo do roteiro |
| Megafone / microfone de lapela | 🟡 | `megaphone` (cone, borda de borracha, gatilho) e `lapel_mic` (preso no peito, com clipe) prontos; ⏭️ ligar a uma ação do roteiro |
| Refri com canudo / salgadinho (com derramar) | ✅ | `sip`, `chips`, `spill` |
| Child Of nas duas mãos | 🟡 | presos à mão direita (ou entre as mãos); ⏭️ troca de mão |

Todas as marcas são inventadas (BLOCK BANK, CRUNCHO), sem logotipos reais.

## 4. Cenários 360°

| Item | Status | Como está |
|---|---|---|
| Pizzaria | ✅ | `sets.pizzeria` |
| Supermercado | 🟡 | corredores e gôndolas ✅; ⏭️ carrinho funcional e esteira do caixa |
| Academia (espelhos, rack, esteira, banco) | ✅ | `sets.gym`; ⏭️ bebedouro e rim light dedicado |
| Sala & cozinha (sofá, TV, mesa de centro) | ✅ | `sets.apartment`; ⏭️ geladeira que abre com luz, tela da TV editável |
| Rua | ✅ | `sets.street`; ⏭️ faixa de pedestre e banco de praça |
| Interior de carro | ⏭️ | em construção: sentados (mocap Sitting/Driving), Brutus dirigindo, paisagem passando |
| Estúdio infinito neutro | ✅ | `sets.studio` (cor do fundo por `STUDIO_COLOR`) |
| SNAP empties (`SNAP_Sentar_Cadeira_01`...) | ⏭️ | hoje o posicionamento é por SPOT + limpeza automática do corredor de câmera |

## 5. Luz e câmera

| Item | Status | Como está |
|---|---|---|
| 1080×1920, safe zones | ✅ | legendas em y=1170, gancho no topo; QA de cabeça cortada / rosto na borda |
| Câmera na mão (noise) | ✅ | ruído no ponto de mira de toda câmera |
| Troca de plano a cada 2–3 s (aberto, médio, close, insert) | ✅ | plano por fala + plano médio nas ações + inserts de objeto |
| Whip pan | ⏭️ | |
| 3 climas de luz por cenário (comédia / suspense / épico) | ⏭️ | hoje: um rig de comédia por cenário |

## 6. Organização e QA

| Item | Status | Como está |
|---|---|---|
| Pre-flight QA | ✅ | `qa_scene.py`: interpenetração, pés flutuando, câmera dentro de objeto, rosto fora do quadro/cortado; `qa_video`: frames pretos, loudness |
| OIDN, sem fireflies | ✅ | denoiser OIDN, clamp indireto (`render_cfg.py`) |
| 100% CC0 / original | ✅ | Quaternius CC0, Poly Haven CC0, resto gerado por código |
| Asset Browser com thumbnails | 💤 | o pipeline é por código; uma biblioteca .blend só ajuda edição manual |
| Intro "antes → depois" (5–8 s) | ✅ | `intro_edit.py` / jobs `intro` |

## 7. Regra de ouro: acabamento e física (dez/2026)

| Item | Status | Como está |
|---|---|---|
| Zero atravessamento mão × objeto | ✅ | `props.seat` / `seat2`: o objeto é encaixado por medição (raio + teste de dentro/fora) até a mão apertar ~4 mm, nas duas mãos; a largura entre as mãos se ajusta ao objeto (`P_hold(half=...)`), clavículas travadas para as mãos não abrirem |
| Zero atravessamento entre personagens | ✅ | `scene.py`: se os corpos se cruzam numa ação (pulo, golpe), quem age se afasta só o necessário (até 55 cm) e volta depois |
| Zero atravessamento objeto × corpo | ✅ | `seat2` penaliza contato com barriga/peito; tampa do presente salta para longe do corpo |
| Objeto aparece só com a mão já no lugar | ✅ | visível de `a+2` a `b-2` da ação (sem objeto flutuando na transição) |
| Acabamento (bevel + relevo + rugosidade) | ✅ | `props.pmat`: metal riscado (halter), metal escovado (celular), vidro com verniz reflexivo (tela), gordura (pizza), papelão, papel, embrulho, couro, alumínio (salgadinho), borracha, madeira, cerâmica, folha; tudo com bevel |
| Peças articuladas funcionais | 🟡 | tampa do presente, carteira, asas da mariposa, fio de queijo; ⏭️ caixa de pizza na mão |
| Peso e gravidade (Z exato) | ✅ | `sets.settle()`: cada objeto solto do cenário desce/sobe até encostar na superfície embaixo (raios do fundo do objeto) |
| QA da regra | ✅ | `qa_scene.py`: pegada por frame (erro se flutua > 6 mm), objeto do cenário flutuando > 4 mm ou afundando > 8 mm, corpo × objeto |

## Pedido consolidado (TASK #33, versão final) — o que falta

- Idle com personalidade.
- Transições pegar / arremessar / cair (tropeço).
- Caixa de pizza na mão, megafone/lapela ligados ao roteiro.
- SNAP points nos cenários, 3 climas de luz por cenário, whip pan.
- Interior de carro / calçada e estúdio neutro.
- Catálogo no Asset Browser (.blend com thumbnails).
- Checagem de direitos autorais no QA antes de postar.
- Rosto: o pedido fala em **shape keys exageradas**; hoje são decalques 2D desenhados por código (mesmo efeito visual). Pendente de decisão.

## Próximos passos (por impacto)

1. Episódios com **vários cenários** e ~12 cenas (estrutura viral) + temas virais.
2. Interior de carro + estúdio neutro; geladeira que abre; TV com tela editável.
3. `throw` (objeto em arco), sneaky walk, corrida de pânico.
4. Climas de luz (suspense e épico) e whip pan.
5. Idles com personalidade.
