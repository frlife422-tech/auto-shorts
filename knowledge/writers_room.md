# Sala de roteiristas — Bix & Brutus

Documento vivo. Todo episódio novo é escrito contra ele e passa no `tools/script_lint.py` antes de gravar voz.
Complementa o `playbook.md` (regras de ritmo e motor) e o relatório `reports/Roteiro diálogo e plano sem erros.md`
(método do "jogo da cena" e nota de 16 itens).

## 1. Por que os 15 primeiros episódios cansam (medido nos JSON)

| Sintoma | Nos episódios 0001–0015 |
|---|---|
| Mesma estrutura | 15/15: os dois parados num cenário, o Bix traz uma notícia ou desculpa, o Brutus reage com academia, piada final |
| Mesmo ritmo | falas alternadas A-B-A-B do início ao fim; nunca uma sequência rápida de 1 palavra nem um monólogo |
| Mesma abertura | nome gritado ("Brutus!"/"Bix!") em 12/15 |
| Brutus escada | ~19% das falas dele só repetem o absurdo do Bix com "?!" |
| Ninguém muda | o Bix sempre perde no fim, o Brutus nunca é vulnerável, ninguém tem segredo |
| Mundo vazio | só existem os dois; a vó e o Tony são citados, nunca aparecem |
| Um lugar só | 1 cenário por episódio, nenhum corte de tempo/lugar, nenhum flashback |

A causa não é a piada isolada (a densidade é boa: ~7–8 risadas/min). É a **forma**: o espectador entende o
"molde" no 3º episódio e passa a prever o resto. A cura é variar a forma a cada episódio, e dar aos personagens
camadas que surpreendem.

## 2. Bíblia dos personagens

### Bix (pequeno, moletom amarelo, olhos caídos)
- **Quer:** conforto máximo com esforço zero. Pizza. Ser deixado em paz *e* não ficar sozinho.
- **Medo:** ficar sozinho (o Brutus é o único amigo dele). Esforço que não dá para negociar.
- **Segredo/talento escondido:** é um gênio — mas só para fugir de trabalho. Faz planilhas, maquetes e planos
  dignos de assalto a banco para evitar 10 flexões. Quando quer de verdade (pizza grátis, salvar a vó, impressionar
  alguém), é rápido, forte e brilhante — e isso assusta todo mundo, inclusive ele.
- **Contradição útil:** preguiçoso, mas trabalha MUITO para ser preguiçoso.
- **Voz:** calmo, curto, seco. Números exatos minúsculos. Redefine palavras a seu favor como advogado.
  Grita só por comida ou dinheiro.
- **Leis do Bix (fixas, viram piada recorrente):** o saldo é sempre US$ 4,12 / R$ 4,12; o sofá tem nome (Sofia);
  a carteira tem uma mariposa morando nela; ele mede distâncias em "pizzas" (1 pizza = 35 cm).
- **Ganha ~1 episódio a cada 3.** Humilhação de mão única cansa.

### Brutus (enorme, camiseta vermelha, faixa na testa)
- **Quer:** que o Bix fique bem — sinceramente. Ser o melhor treinador do mundo (o único aluno dele é o Bix).
- **Medo:** perder o aluno. Coisas pequenas e frágeis (filhote, pombo, cupcake): não sabe segurar sem esmagar.
  Dentista.
- **Segredo:** chora em filme de animação; escreve poemas sobre proteína; tem um diário de treino com adesivos.
  Morre de medo da vó do Bix (ela é mais forte que ele).
- **Defeito engraçado:** otimismo ingênuo — cai em qualquer argumento que soe como "ciência de academia".
  Leva tudo ao pé da letra. Se distrai flexionando no reflexo.
- **Voz:** alto, frases-fragmento, clichês de treinador entortados. Nunca sarcástico.
  **Regra:** reação curta (≤ 5 palavras) só como preparação; se ele fecha uma troca, traz informação nova pela lente
  dele ("Quatro metros?! Meu aquecimento tem aquecimento!"). Meta: ≥ 35% das risadas são dele.

### Elenco de apoio (aparece sem voz nova até liberarmos gasto de voz)
- **Vó Dita (81)** — avó do Bix. Fez o treino de perna do Brutus duas vezes "de aquecimento". Fala por mensagem no
  celular, figurinha e vídeo na tela. Nunca aparece inteira (só a mão, a sombra, a voz em áudio "chiado").
  É o oposto do neto e o terror do Brutus. Recorrente: no máximo 1 a cada 3 episódios.
- **Tony** — dono da pizzaria. Fornecedor do Bix ("meu contato"). Fala por placas e gestos atrás do balcão.
  Sabe tudo da vida do Bix pelo histórico de pedidos.
- **Sofia** — o sofá. Objeto com "personalidade" (o Bix fala com ela; a câmera faz plano de reação do sofá).
- **Narrador** — quando o formato pede (documentário), quem narra é o Brutus sussurrando.

### A relação (o coração)
Os dois precisam um do outro e nenhum admite. O Brutus é o único que acredita no Bix; o Bix é o único que
aguenta o Brutus. Todo episódio pode ter **um** segundo de carinho verdadeiro — e o próximo segundo estraga ele.

## 3a. Os 5 formatos obrigatórios (brief do dono, 14/12/2026) — alternar entre episódios

A academia vira só **um** universo entre vários. O `script_lint.py` reprova formato fora desta lista e formato
repetido dos 2 últimos episódios.

| id | Formato | Motor | Piloto |
|---|---|---|---|
| `work-chaos` | Caos no atendimento/trabalho: pizzaria do Tony ou supermercado, clientes impossíveis, esconder um erro grave | pizzaria, supermercado, telas de pedido | `episodes/pilots/P001.json` |
| `bet` | Desafio/aposta com regra rígida ("quem sentar/piscar/soltar primeiro perde") que escala para caos físico | multi-cena com passagem de tempo e luz | `P003.json` |
| `role-flip` | Brutus gigante em tarefa delicada/intelectual (cozinhar, objeto minúsculo); Bix chefe exigente | props pequenos, close de mão | próximo lote |
| `mystery` | Mistério absurdo com luz de suspense investigando algo banal | preset `suspense`, flashback solo | `P002.json` |
| `transit` | Diálogo rápido no carro ou na rua, cortes ágeis, reações exageradas | cena `"set": "car"` (pronta; `"driver"`: brutus ou bix) ou `street` | próximo lote |

### Regras de retenção (também no linter)
- **Frame 1 em movimento:** a 1ª fala tem ação física (susto, pulo, tapa na mesa, objeto voando...) ou rosto
  extremo (`shock_x`, `rage`, `panic`). Nunca personagens parados nem plano aberto estático.
- **Micro-cenas:** ≥ 2 cenas (cold open, flashback, passagem de tempo/lugar) e troca de ângulo/insert a cada 2–3 s.
- **Corte seco de música:** `"drop": true` na fala do punchline — a trilha some por 0,3–0,5 s antes dela e volta
  com um SFX exagerado.
- **Capa:** `"thumb": true` em exatamente 1 fala (pico de emoção); o motor faz uma câmera dedicada de close extremo
  nesse momento, com o rosto e o objeto principal.
- **Referência do dono (vídeo de bonequinho de 60 s):** começa num rosto extremo dentro do carro, ~10 lugares em
  60 s, cada consequência maior que a anterior (estrada → batida → casa → dinheiro voando → polícia à noite → chuva),
  a luz muda com a história (dia → pôr do sol → noite → chuva). Só 7 cortes secos em 60 s: o resto é câmera em
  movimento. Nossos roteiros seguem a mesma escada: situação banal → cada tentativa de resolver piora → caos.

## 3. Catálogo de formatos (nunca repetir o mesmo formato em 3 episódios seguidos)

Cada formato muda a **forma** do vídeo, não só o assunto. Marque no JSON com `"tags": ["format:<id>"]`.

| id | Formato | Estrutura | Por que prende | Motor |
|---|---|---|---|---|
| `cold-open` | Começa no caos + "20 minutos antes" | cena final (3–5 s) → cartela → como chegou ali → volta ao caos com o detalhe que faltava | pergunta aberta desde o frame 0 ("como isso aconteceu?") | multi-cena + cartela |
| `nature-doc` | Documentário da natureza | Brutus sussurra como narrador; o Bix é "espécime raro" no habitat (sofá); câmera tele, andar sorrateiro | formato reconhecível + inversão (o Brutus é que fica fascinado) | `sneak`, plano longo |
| `confessional` | Mockumentário (estilo The Office) | cena → corte para entrevista no estúdio neutro, que desmente a cena → volta | contradição entre o que diz e o que fez = piada sem setup | multi-cena (studio) |
| `interrogation` | Interrogatório | luz de suspense, a última fatia sumiu, Brutus detetive; flashbacks desmentem cada álibi do Bix | mistério curto: quem/como? | multi-cena + luz suspense |
| `heist` | O plano | Bix apresenta o plano (placa/maquete) → execução real dá errado ponto por ponto (expectativa × realidade) | estrutura de lista: o público conta os passos | multi-cena, `sneak`, `run` |
| `game-show` | Programa de auditório | Brutus apresentador ("Quem Quer Ser Fitness"), Bix competidor, placas com opções A/B/C/D, placar | o público joga junto e comenta a resposta | `sign`, `card` |
| `time-loop` | Dia repetido | a mesma manhã 3–4 vezes; cada volta muda um detalhe; a última fala é a primeira (loop perfeito) | rewatch: o vídeo termina onde começa | multi-cena curta |
| `pov` | POV: você é o novo aluno | os dois falam com a câmera (o espectador); a câmera "reage" | espectador vira personagem | câmera frontal |
| `fake-tutorial` | Tutorial falso | Bix ensina "como parecer que treinou" passo a passo; Brutus testa cada passo | formato tutorial + passos numerados | `sign` numerado |
| `tier-list` | Ranking | Brutus classifica as desculpas do Bix em S/A/B/C/F numa placa; a última quebra a escala | ranking dá vontade de discordar nos comentários | `sign` |
| `status-flip` | Bix vence | o Bix, sem esforço, destrói o Brutus em algo físico (por um motivo idiota: pizza grátis) | quebra a expectativa da série inteira | ações Mixamo |
| `group-chat` | Grupo da família | a história é contada pelas mensagens da Vó na tela do celular, os dois reagem | leitura ativa + reviravolta por mensagem | `phone`/`phone_show` |
| `vulnerable` | O lado secreto | o Bix descobre o segredo do Brutus (poema, choro no filme) e usa a favor — e depois protege ele | emoção + piada; cria apego aos personagens | — |
| `challenge` | Desafio/trend | paródia de um desafio que está em alta, com a regra torta do Bix | challenges têm a maior mediana de views entre as categorias de TikTok medidas | conforme o desafio |

## 4. Ferramentas de cena (o que quebra a monotonia dentro do episódio)
- **Ritmo variado:** pelo menos uma rajada rápida (3–6 falas de 1–3 palavras) e uma fala longa (um "discurso"
  de 3–4 s que é interrompido). Nada de A-B-A-B constante.
- **Interrupção:** fala cortada no meio com travessão ("Minha bateria tá em doze por—" / "FLEXÃO!").
- **A piada é a imagem:** ≥ 2 batidas por episódio em que a graça é o que a câmera mostra (um insert, uma
  revelação, um corte), não o que alguém diz.
- **Terceira voz:** uma mensagem, uma placa, um vídeo no celular, um objeto que "responde".
- **Silêncio como batida:** no máximo 1 pausa de 0,35 s, só antes do punchline principal.
- **Plantar e colher:** a virada usa algo mostrado inocentemente 20–30 s antes.
- **Callback de série:** uma referência a um episódio anterior (a vó, a mariposa, o US$ 4,12) — no máximo 1.
- **Final:** entrega o resultado deste episódio, depois abre uma pergunta nova. O final volta ao começo quando dá
  (loop).

### No carro (`"set": "car"`)
- Os dois ficam sentados o tempo todo: nada de `move`/`enter`, e ações de corpo inteiro viram gestos sentados
  (pulo → susto, deitar → facepalm, tropeço → double take). Ações boas aqui: `slam` (no painel), `point`, `double`,
  `facepalm`, `phone`, `chips`, `sip`, `cross`, `think`, `shocked`.
- Câmeras: plano dos dois pelo para-brisa (abre e a cada 4 falas ou num gesto grande) e plano de cada um a partir
  do painel. A rua passa lá fora (noite por padrão; `CAR_TIME=day` para dia).
- Quem dirige muda a piada: Brutus dirigindo = treino no trânsito; Bix dirigindo = carro emprestado da vó.

### Ouvinte com personalidade (automático)
- Em falas longas, quem escuta faz algo do seu jeito: Brutus cruza os braços ou flexiona; Bix come salgadinho,
  toma um gole ou coça o queixo. Para uma reação específica, use `react_act` na fala.

## 5. Regras anti-repetição (checadas pelo `tools/script_lint.py`)
1. Formato diferente dos 2 episódios anteriores; tipo de abertura (`"open"`) diferente dos 3 anteriores; tipo de
   final (`"end"`) diferente dos 5 anteriores.
2. Nome gritado na 1ª fala: no máximo 1 em cada 4 episódios.
3. Frases proibidas: "That's not how X works", "Big news", "Every single time", "basically", "literally",
   "New deal", "Wait." abrindo fala, "Thanks, coach".
4. ≤ 40% das falas terminam em "!"; ≥ 3 falas calmas/secas.
5. Brutus: nenhuma fala dele marcada `punch` pode ser só repetição do Bix; ≥ 35% dos `punch` são dele.
6. ≥ 4 mecanismos de piada diferentes (`"mech"` nas falas `punch`), nunca o mesmo em dois punchlines seguidos.
   Mecanismos: `redefine`, `literal`, `tiny-number`, `status-flip`, `physical`, `rule-of-three`, `callback`,
   `understatement`, `brutus-lens`, `reveal`, `misdirect`, `visual`.
7. ≥ 2 batidas visuais (`"mech": "visual"` ou `"physical"`) e ≥ 6 ações (`act`) diferentes no episódio.
8. ≥ 1 rajada rápida (3 falas seguidas de ≤ 4 palavras) e nenhuma sequência de 8+ falas com o mesmo comprimento.
9. ≥ 880 caracteres de diálogo por idioma (o TikTok só paga > 1 min).
10. PT: um pronome por personagem (você, nunca "teu/tu"), sem decalques listados no `playbook.md`.

## 6. Fluxo de escrita de cada episódio
1. Escolher o formato (tabela 3) que não foi usado nos últimos 2 e uma premissa universal ("quando...").
2. Escrever o **jogo** numa frase: "o Bix trata ___ como ___"; contra-jogo do Brutus: "o Brutus transforma ___ em treino".
3. Escrever o final primeiro, depois a virada, depois as escaladas de trás para frente.
4. 8–10 versões de cada punchline; descartar as 2 primeiras; escolher pela nota de 16 itens.
5. Passe do Brutus, passe de corte (palavra da revelação no fim), teste dos nomes escondidos, passe de PT nativo.
6. `python3 tools/script_lint.py episodes/NNNN.json` — reprovou, reescreve.
7. Só então: voz (com autorização de gasto), stills, QA, render.
