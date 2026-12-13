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
| Andar com foot locking / sorrateiro / corrida desesperada | 🟡 | entrada correndo (`enter`) com deslocamento real; ⏭️ sneaky walk e corrida de pânico com trajetória |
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
| Pizza (fatia) / caixa de pizza | 🟡 | fatia ✅; ⏭️ caixa articulada e queijo esticando |
| Meias | ✅ | `socks` |
| Planta com SSS | ⏭️ | |
| Maço de dinheiro / chuva de notas | ✅ | `cash`, act `rain` (notas voam e ficam no chão) |
| Carteira vazia com mariposa | ✅ | act `wallet` |
| Cartão APROVADO/RECUSADO | ✅ | act `card`, troca EN/PT sozinho |
| Placa/plaquinha de meme/preço | ✅ | act `sign`, texto vindo do roteiro |
| Megafone / microfone de lapela | ⏭️ | |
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
| Interior de carro | ⏭️ | prioridade: cenário "podcast no carro" |
| Estúdio infinito neutro | ⏭️ | |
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

## Próximos passos (por impacto)

1. Episódios com **vários cenários** e ~12 cenas (estrutura viral) + temas virais.
2. Interior de carro + estúdio neutro; geladeira que abre; TV com tela editável.
3. `throw` (objeto em arco), sneaky walk, corrida de pânico.
4. Climas de luz (suspense e épico) e whip pan.
5. Idles com personalidade.
