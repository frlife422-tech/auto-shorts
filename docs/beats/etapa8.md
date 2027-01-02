# Beats dos três episódios da Etapa 8

> **Versão 3** no #1 e no #2, com as regras da Parte IV da bíblia; **versão 4** no #5, com as da Parte V. As versões anteriores ficam no histórico do Git.

Animatics coloridos, sem voz. Cada batida é uma cena de `tools/blender/pro/<ep>.py`; falas e sons ficam em `episodes/v2/<ep>.guide.json`. Os sons são notas para a edição: nunca aparecem escritos na tela.

## Silêncio no Cinema (`ep01`, 45.6 s)

| # | Cena | Segundos | O que acontece | Falas guia | Sons |
|---|---|---|---|---|---|
| 1 | `mastiga` | 4.7 | Brutus mastiga, a sala treme e o Lorde para a luta dentro do filme | **sombrio:** Quem está mastigando no meu final?! | mordida |
| 2 | `sai` | 6.6 | Por isso o Lorde atravessa o telão: a superfície ondula, a mão, o peito, o corpo | **sombrio:** Eu ensaiei essa cena por três anos!<br>**sombrio:** Foi VOCÊ! | mordida |
| 3 | `sabre` | 5.7 | Por isso saca o sabre contra o Brutus. Mas ele carrega devagar e trava em 99 % | **sombrio:** Sinta o poder do meu sabre!<br>**sombrio:** Um minutinho. Está carregando. | sabre carregando |
| 4 | `senta` | 5.9 | Por isso senta para esperar, e o Brutus põe o balde no colo dele | **sombrio:** Posso esperar aqui?<br>**brutus:** Senta, tio! Tem lugar!<br>**brutus:** Segura o meu milho? |  |
| 5 | `sozinho` | 7.0 | Mas o herói soca o vazio na tela; o Bix leva o Lorde ao palco e cai longe dele | **plateia:** Cadê o vilão?!<br>**bix:** Volta pro filme! Eu paguei meia! | queda |
| 6 | `cem` | 5.5 | Por isso chega a 100 %, o sabre esquenta, o balde estoura e o Bix some na pipoca | **sombrio:** CEM POR CENTO! | pipoca estourando |
| 7 | `prova` | 5.0 | Mas o Lorde prova uma, gosta, e mastiga cada vez mais alto | **sombrio:** Só uma. Para conferir. | mordida |
| 8 | `shhh` | 5.2 | Por isso o cinema inteiro pede silêncio, até o Bix, de dentro da pipoca | **plateia:** (a plateia pede silêncio)<br>**sombrio:** Desculpa.<br>**bix:** (Bix pede silêncio) | mordida |

## Comemorou Antes (`ep02`, 49.2 s)

| # | Cena | Segundos | O que acontece | Falas guia | Sons |
|---|---|---|---|---|---|
| 1 | `vibra` | 3.2 | Cris comemora no ar com a bola ainda na marca; o estádio treme e o 0 x 0 racha | **cris:** SIIIIIU! | placar rachando |
| 2 | `aponta` | 5.2 | Mas o Bix aponta para a bola. Cris leva as mãos à cabeça | **bix:** Ô, craque! A bola ficou aqui!<br>**cris:** Eu sabia. Era teste. |  |
| 3 | `bandeira` | 5.5 | Por isso Cris corre, passa pela bola e comemora derrubando a bandeirinha | **cris:** Agora vai!<br>**cris:** SIIIIIU! | bandeirinha |
| 4 | `carrega` | 4.3 | Por isso o Brutus traz o Cris de volta debaixo do braço | **brutus:** Regra nova: chuta primeiro, comemora depois. |  |
| 5 | `abraco` | 5.5 | E segura o Cris na marca. Mas o corpo dele treme de vontade de comemorar | **cris:** Eu não consigo segurar!<br>**cris:** Siiii... |  |
| 6 | `explode` | 4.7 | Mas ele escapa, pula no Brutus, e o tranco solta a bola | **cris:** SIIIIIIIU! | tombo |
| 7 | `rola` | 5.2 | Por isso a bola rola devagar. O Bix só precisa abaixar, mas as mãos dele tremem | **bix:** Essa eu pego até dormindo.<br>**bix:** Minhas mãos... |  |
| 8 | `mania` | 3.5 | Por isso o Bix pula "Siiiiu!", a bola passa embaixo dele, cruza a linha e estufa a rede | **bix:** SIIIIIU! | pouso, rede |
| 9 | `levanta` | 2.3 | Por isso o Brutus levanta da grama e vê a bola lá dentro | **brutus:** Entrou? |  |
| 10 | `apita` | 4.7 | Por isso apita, aponta o centro, e o placar vira 1 x 0 | **brutus:** Gol! | apito baixo, torcida |
| 11 | `confuso` | 5.1 | Por isso Cris comemora de novo, e o Bix não entende nada | **bix:** Quem chutou?<br>**cris:** SIIII... |  |

## Quem Dói Mais? (`ep05`, 63 s, versão 4)

O episódio agora é **uma atuação só, do quadro 0 ao 1512**: os atores nunca são reposicionados num corte, e trinta câmeras filmam essa atuação. A tabela batida a batida, com câmera, fala e continuidade, está em [`docs/bases_de_roteiro.md`](../bases_de_roteiro.md).

- **Código:** `tools/blender/pro/ep05.py` (rotas, gestos e câmeras no tempo do filme), `fluid.py` (molas, antecipação, respiração, peso) e `play.py` (caminhos em que o passo segue a distância andada).
- **Render em partes:** `python3 ep05.py parts` divide o filme nos cortes e grava `jobs/ep05.txt`. Cada parte simula dois segundos antes de começar, para o movimento chegar já solto no primeiro quadro.
- **Conferência:** `WIN=a:z python3 ep05.py gate filme <sala.blend>` mede travessias, pés escorregando e gente parada.
