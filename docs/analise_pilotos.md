# Análise dos pilotos P001–P003

21/12/2026. Revisei os 3 episódios em inglês quadro a quadro: 4 quadros por fala, em todas as 73 falas. Também conferi o roteiro (`episodes/pilots/*.json`) e o código que transforma cada fala em cena. Nada foi renderizado para esta análise.

---

## 0. O que deu errado, em uma frase

**Montei os episódios fala por fala, não cena por cena.**

O motor recebe uma fala e devolve três coisas:
- um gesto tirado de um cardápio pequeno;
- um plano de câmera;
- às vezes um objeto.

Ninguém, nem o roteiro nem o QA, conferia se a história *aparecia* na tela. Daí vêm quase todos os problemas que você apontou.

| Sintoma que você viu | Causa real (verificada) |
|---|---|
| "Dois bonecos parados conversando" | Em 73 falas, os personagens só saem do lugar em **2**: a corrida final da P002. A P001 e a P003 têm **zero** deslocamentos. |
| Brutus levantando o braço o tempo todo | O cardápio de gestos dele é curto, e quase todos levantam os braços: comemorar, flexionar, apontar, susto, double take, polichinelo. Ele abre os braços em cerca de 1 de cada 3 falas. Nada impede repetir o mesmo gesto. |
| Câmera repetitiva | O padrão é sempre o mesmo: Brutus em plano aberto e frontal no mesmo lugar, Bix em close. É um pingue-pongue que se repete fala após fala. |
| Celular demais na P001 | **9 das 24 falas** da P001 têm uma tela (8 de celular e 1 placa). Usei o celular como atalho para mostrar tudo que não estava em cena: o Tony, os pedidos, os clientes, a fila. |
| Objetos "só por usar" | O roteiro escolhia um objeto do catálogo para cada fala que pedia algo visual. Não havia a pergunta "esse objeto existe nessa história?". |
| Falas soltas | A lógica da história existia só no texto do celular e na minha cabeça. Nada do que liga uma fala à outra (clientes, fila, Tony, vó, segunda caixa) aparece na tela. |
| Reações artificiais | Os clipes do Mixamo foram aplicados quase crus nos bonecos de bloco. Faltava antecipação, peso e ajuste à proporção deles. Além disso, eles começam no início da fala, não na palavra que provoca a reação. |
| Meu QA não pegou nada disso | O QA só confere **geometria**: colisão, rosto visível, pé no chão. Não confere **sentido**, ou seja, se a ação e o objeto batem com a fala. |

---

## 1. Minha linha de raciocínio em cada episódio (e onde quebrou)

### P001 — "Nunca deixe esses dois cuidando da pizzaria" (formato: caos no trabalho)

**A cadeia que eu queria:**
1. *(Gancho, flash-forward)* "900 pedidos?! A gente tem UM forno!"
2. O Tony sai por 10 minutos e manda regras: "não mexe no app" e "Brutus LONGE da massa".
3. Chega um pedido absurdo: pizza sem massa, sem molho e sem queijo. Brutus: "então… um prato".
4. Brutus quebra a regra 2: vai fazer a massa como treino, contando "3, 2, 1… AMASSA!". O saco de farinha explode e era o último.
5. Sem farinha, não tem pizza. Bix, preguiçoso, tem uma ideia: vender a única coisa que eles têm de sobra, o Brutus. O post diz "Todo pedido vem com o BRUTUS, ele te leva pra casa no colo".
6. O post viraliza: 40 pedidos, depois 900. Para o Brutus, carregar 900 pessoas é "treino de perna pro mês".
7. O Tony volta, vê a fila dando a volta no quarteirão: 900 vendidas, zero feitas.
8. *(Virada)* O Tony demite o Bix, e o Bix comemora: "finalmente, um dia de folga".

**Onde quebrou:**
- **Nada da cadeia aparece. Tudo é texto de celular.** Não tem cliente, nem fila, nem ninguém sendo carregado, e o Tony não aparece. Você viu o Bix mostrando o celular 8 vezes e teve que adivinhar o resto.
- **O pedido "sem massa" (falas 4–6) é uma piada solta.** Não leva a nada, e a história esquece dele.
- **"Napkins?" (fala 12) era uma pista falsa.** O Bix diz "vou vender algo que a gente tem muito", o Brutus chuta "guardanapos?" e o Bix revela "você". Mas o celular da fala 11 já tinha mostrado "todo pedido vem com o BRUTUS". A revelação foi entregue antes da pergunta, e a fala ficou sem sentido.
- **"I'm a topping?!" contradiz "ele te leva pra casa".** Brutus seria cobertura ou entregador? Misturei duas ideias.
- **Os números não têm base visual nem de tempo.** 900 pedidos em 10 minutos, "dois por braço" e "treino de perna" se atropelam. É uma escalada só falada.
- **A farinha:** explicado na seção 3.

### P002 — "Quem comeu a última fatia?" (formato: mistério absurdo)

**A cadeia que eu queria:**
1. Brutus, de detetive: "8 fatias entraram, 7 saíram".
2. Bix nega.
3. *(Flashback, 3h da manhã)* O Bix pede uma pizza com o cartão do Brutus. É uma pista para o espectador de que o Bix esconde algo.
4. Brutus apresenta as provas:
   - *Prova A:* um farelo com "marca de dente preguiçoso".
   - O vídeo da câmera da cozinha às 3h07.
5. *(Virada)* No vídeo aparece um cara de ombros enormes e faixinha na testa, comendo dormindo: o próprio Brutus.
6. Brutus se pune com flexões. Bix, aliviado: "agora ninguém pergunta da segunda caixa".
7. *(Segunda virada)* A segunda pizza, a do cartão do Brutus, foi o Bix que comeu. O Bix foge.
8. "Exhibit B is RUNNING!": a Prova A era um farelo, e a "Prova B" é o próprio Bix fugindo. Era para ser uma piada literal.

**Onde quebrou:**
- **Furo de lógica (eu não tinha visto).** O flashback é só para o espectador, mas na fala 5 o Brutus reage: "você pediu pizza com o MEU cartão?!". Ele não tinha como saber.
- **A placa "EXHIBIT A".** Um farelo é pequeno demais para aparecer na câmera, então usei a placa como "legenda" da prova. Foi exatamente o erro que você descreveu: usei o objeto porque ele existia na biblioteca. O farelo em si nunca aparece, nem a marca de dente.
- **O vídeo da câmera é um cartão cinza com um "play".** A piada inteira das falas 13–17 depende de *ver* o vídeo. Sem a imagem, o Bix descreve algo que ninguém vê.
- **Erro que encontrei agora (fala 20).** Quando o roteiro pede "celular" sem definir a tela, o código usa uma tela padrão com o título "Grandma" e a fala como mensagem. Então o Bix aparece "mandando mensagem pra Vó" sobre a segunda caixa. Não faz sentido nenhum.
- **A segunda caixa nunca aparece.** Por isso "que segunda caixa?!" e "Exhibit B" ficam vazios.
- **"Exhibit B is running" não funciona.** Pessoa não é "prova", é "suspeito". O trocadilho só funcionaria se a Prova A tivesse sido marcante, e não foi.
- **"100 flexões por fatia" (fala 19).** O Brutus só se inclina e não vai ao chão. A ação falada não acontece.

### P003 — "Quem sentar primeiro perde" (formato: aposta/desafio)

**A cadeia que eu queria:**
1. *(Gancho)* "Não senta! A aposta começou!": o Bix já está meio agachado.
2. O prêmio é o sofá, que se chama "Sofia". O Bix e a Sofia "estão juntos há 6 anos".
3. Passam as horas em lugares diferentes, sem sentar:
   - **Hora 3, mercado:** o Bix tenta o Brutus com cadeiras em promoção.
   - **Hora 9, rua:** o Brutus faz agachamento, e o Bix diz que agachar é sentar. Uma enquete na internet dá razão ao Bix. O Bix se deita: "não é sentar".
4. **Hora 10, em casa:** empate e aperto de mão.
5. *(Virada)* A vó passou lá, sentou na Sofia e levou o sofá embora. Ela "ganhou".
6. Bix: "o chão tá livre, agora moro aqui".

**Onde quebrou:**
- **"Cadeiras com 50% de desconto" (fala 7).** Não tem cadeira na cena.
- **"A gente aperta as mãos" (fala 19).** Não há aperto de mão; o Brutus fica parado.
- **A vó e o sofá sendo levado.** Só aparecem no texto do celular. O sofá some da sala sem ninguém mostrar.
- **Por que estão no mercado e na rua?** A ideia era "10 horas sem sentar, levando a vida normal", mas eles estão parados nos dois lugares. Ninguém anda, faz compra ou passeia.
- **"Hora 9, consigo ver sons" (fala 9).** O roteiro pedia o Bix cambaleando, mas ele só balança no lugar.
- **Falas 12 a 16.** O Brutus fica 3 falas no mesmo plano, com a mesma pose de mãos na cintura.

---

## 2. Revisão cena a cena (fala × reação × câmera × objeto)

Legenda: ✅ bate · ⚠️ fraco · ❌ não bate.

### P001

| # | Fala | O que aparece | Avaliação |
|---|---|---|---|
| 0 | Bix: "900 pedidos?! A gente tem UM forno!" | Bix com os braços pra cima numa pizzaria vazia | ⚠️ Não tem pedido, forno nem caos. O gancho é só um grito. |
| 1 | Brutus: "900 repetições!" | Braços pra cima, comemorando | ⚠️ Mesmo gesto do Bix e piada sem base (repetições de quê?). |
| 2 | Bix: "O Tony deixou regras" | Celular com as regras | ⚠️ Exposição em texto. O Tony deveria aparecer saindo. |
| 3 | Brutus: "Regra é aquecimento com papelada" | Plano aberto, quase parado | ❌ "Flexionar" quase não aparece. |
| 4 | Bix: "Primeiro pedido: sem massa…" | Celular | ⚠️ Segundo celular em 4 falas, e a piada não volta. |
| 5 | Brutus: "Então… um prato" | Mãos na cintura, mesmo plano | ✅ Pose correta, plano repetido. |
| 6 | Bix: "Um prato com taxa de entrega" | Close do Bix | ✅ |
| 7 | Brutus: "Eu faço a massa" | O saco fica no chão no início, ele se inclina | ⚠️ Pegar o saco é rápido e pouco legível. |
| 8 | Brutus: "3, 2, 1… AMASSA!" | **A explosão acontece no "3, 2"; no "AMASSA" o saco está inteiro de novo** | ❌ Erro de sincronia e de continuidade. A nuvem é de cubos brancos, sem definição. |
| 9 | Bix: "Era o último saco" | Bix faz facepalm, o Brutus nem aparece sujo | ⚠️ Falta o resultado: Brutus e cozinha brancos de farinha. |
| 10 | Brutus: "A farinha foi pra um lugar melhor: o teto" | Brutus triste, com um bloco bege na cabeça, depois um insert do teto | ⚠️ O insert do teto funciona. O "monte de farinha" na cabeça parece um tijolo. |
| 11 | Bix: "Vou vender algo que temos muito" | Celular **já mostrando "todo pedido vem com o BRUTUS"** | ❌ Entrega a revelação da fala 13. |
| 12 | Brutus: "Guardanapos?" | Braços pra cima (double take) | ❌ A pergunta perde o sentido e o gesto não combina com a dúvida. |
| 13 | Bix: "Você. Você leva o cliente pra casa" | O mesmo celular de novo | ❌ Repetição. Era aqui que o Brutus deveria pegar um cliente no colo. |
| 14 | Brutus: "Eu sou cobertura?!" | Braços pra cima | ⚠️ Gesto repetido e ideia em conflito com "carregar". |
| 15 | Bix: "Quarenta." | Close do Bix, sem número na tela | ⚠️ |
| 16 | Brutus: "Quarenta?!" | Braços pra cima (susto) | ⚠️ Terceiro "braços pra cima" seguido. |
| 17 | Bix: "Novecentos." | Celular "900 pedidos" | ⚠️ Sem fila, multidão ou movimento. |
| 18 | Brutus: "900 pessoas, dois por braço, treino de perna!" | Pulinho no fundo da pizzaria vazia | ❌ Ninguém está sendo carregado. |
| 19 | Bix: "O Tony voltou, perguntou da fila" | Celular | ❌ A fila nunca aparece e o Tony não entra. |
| 20 | Brutus: "Fala a verdade: 900 clientes felizes" | Aponta | ⚠️ |
| 21 | Bix: "Vendemos 900, fizemos zero" | Placa "SOLD 900 / MADE 0" | ⚠️ Placa usada como legenda. No início, a legenda cobre o "MADE 0". |
| 22 | Brutus: "900 caronas nas costas, huss!" | Polichinelo | ⚠️ Mais um gesto de braços abertos. |
| 23 | Bix: "O Tony me demitiu. Folga!" | Celular | ⚠️ Oitavo celular, e o final só existe no texto. |

### P002

| # | Fala | O que aparece | Avaliação |
|---|---|---|---|
| 0 | Brutus: "8 fatias entraram, 7 saíram" | Bate a mão na caixa **fechada** | ⚠️ Tinha que abrir a caixa e mostrar o buraco da fatia. |
| 1 | Bix: "Não faço matemática" | Bix de braços cruzados, longe e escuro | ✅ |
| 2 | Brutus: "Onde você estava às 3h?" | Aponta | ✅ |
| 3 | Bix: "Dormindo, como um homem honesto" | Close | ✅ |
| 4 | *Flashback:* Bix pede pizza com o cartão do Brutus | Bix no celular, tela "pago com CARTÃO DO BRUTUS" | ✅ A cena funciona, mas está no lugar errado da história. |
| 5 | Brutus: "Com o MEU cartão?!" | Double take | ❌ Ele não viu o flashback. É um furo de lógica. |
| 6 | Bix: "Outro crime. Foco no caso" | Braços cruzados | ✅ |
| 7 | Brutus: "Prova A: um farelo no seu travesseiro" | **Placa gigante "EXHIBIT A"** e nenhum farelo | ❌ Objeto sem sentido. Deveria ser o farelo numa pinça, em close. |
| 8 | Bix: "Farelos viajam" | Pensando | ✅ |
| 9 | Brutus: "Tem marca de dente preguiçoso" | Mãos na cintura | ❌ A marca de dente não aparece. |
| 10 | Bix: "Todo mundo tem dente" | Close | ✅ |
| 11 | Brutus: "Não iguais a esses" | Close | ✅ |
| 12 | Bix: "Grosso." | Facepalm, de longe | ⚠️ |
| 13 | Brutus: "Explica ISSO: a câmera da cozinha" | **Tela cinza com "play"** | ❌ É o momento-chave e o vídeo não existe. |
| 14 | Bix: "Ombros enormes, faixinha, comendo dormindo" | Bix de longe, sem o vídeo | ❌ Ele descreve algo que ninguém vê. |
| 15 | Brutus: "Que criminoso bonito" | Braços abertos | ⚠️ |
| 16 | Bix: "É você." | Aponta | ✅ |
| 17 | Brutus: "Eu comi DORMINDO?!" | Braços pra cima (susto) | ✅ É o pico, a reação cabe. |
| 18 | Bix: "Caso encerrado" | Braços cruzados, de longe | ⚠️ Plano muito distante para uma frase de virada. |
| 19 | Brutus: "100 flexões por fatia!" | Só se inclina, sem chão | ❌ Não faz flexão. |
| 20 | Bix: "Agora ninguém pergunta da segunda caixa" | **Celular "Grandma"** com a fala escrita | ❌ Erro do código: tela padrão "Vó". A segunda caixa não aparece. |
| 21 | Brutus: "QUE segunda caixa?!" | Braços abertos | ⚠️ |
| 22 | Bix: "Caso encerrado! Sem perguntas!" | Bix corre | ✅ É o único deslocamento do episódio além da fala 23. |
| 23 | Brutus: "A Prova B tá FUGINDO!" | Brutus corre atrás | ⚠️ A ação funciona, a frase não. |

### P003

| # | Fala | O que aparece | Avaliação |
|---|---|---|---|
| 0 | Brutus: "Não senta! A aposta começou!" | Brutus pulando, braços abertos | ⚠️ Sem o sofá nem o Bix na mesma imagem, não dá para entender a situação. |
| 1 | Bix: "Eu tava na metade" | Bix meio agachado | ✅ |
| 2 | Brutus: "O vencedor fica com a Sofia" | Insert do sofá no "Sofia" | ✅ É o seu ajuste, funciona. |
| 3 | Bix: "Eu e a Sofia, 6 anos juntos" | Braços cruzados | ✅ |
| 4 | Brutus: "Então luta por ela. Em pé." | Plano aberto, braços abertos | ⚠️ |
| 5 | *Hora 3, mercado.* Bix: "Minhas pernas reclamaram" | Bix derrotado | ✅ Pose boa, mas por que estão no mercado? |
| 6 | Brutus: "As minhas pediram MAIS!" | Polichinelo | ✅ Combina, mas é repetitivo no geral. |
| 7 | Bix: "Olha, cadeiras com 50%" | Aponta para **nada** | ❌ Não tem cadeira. |
| 8 | Brutus: "Meia cadeira ainda é cadeira" | Close | ✅ |
| 9 | *Hora 9, rua.* Bix: "Consigo ver sons" | Bix só balança | ⚠️ Faltam o cambaleio e o delírio. |
| 10 | Brutus: "Agachamento me mantém novo!" | Agachamento em 3/4, rosto visível | ✅ |
| 11 | Bix: "Agachar é sentar com ambição!" | Aponta, surpreso | ✅ |
| 12 | Brutus: "É agachamento!" | Mãos na cintura | ⚠️ |
| 13 | Bix: "Sua bunda desceu" | Aponta | ⚠️ |
| 14 | Brutus: "Com honra!" | Braços abertos (flexionar) | ⚠️ |
| 15 | Bix: "94% dizem que você sentou" | Celular com a enquete | ✅ É o único celular que é a própria piada. |
| 16 | Brutus: "A internet nunca agachou!" | Mãos na cintura, de novo | ⚠️ Mesmo plano e pose das falas 12 e 14. |
| 17 | Bix: "Não tô sentando, tô deitando" | Bix se deita na calçada | ✅ |
| 18 | Bix: "Deitar é esporte, pergunta pro gato" | Bix deitado | ✅ |
| 19 | Brutus: "Empate. A gente aperta as mãos." | **Brutus parado, sem aperto de mão** | ❌ |
| 20 | Bix: "A vó passou aqui" | Celular | ⚠️ A vó nunca aparece. |
| 21 | Brutus: "E?" | Plano aberto | ✅ |
| 22 | Bix: "Ela sentou na Sofia. Ela ganhou." | Close do Bix | ⚠️ Era para mostrar o sofá saindo pela porta, ou a vó nele. |
| 23 | Brutus: "Aquela mulher… tô com medo" | Braços pra cima | ⚠️ |
| 24 | Bix: "O chão tá livre, moro aqui" | Bix cai no chão | ✅ A queda é rápida e dura. |

**Placar:** só 26 das 73 falas (36%): 2 na P001, 11 na P002 e 13 na P003, têm ação, câmera e objeto que realmente batem com o que é dito.

---

## 3. Erros técnicos confirmados no código

1. **A farinha explode antes da hora.**
   - **O que acontece:** a explosão é programada para **8 quadros depois do início da fala** (`acting.py`), não para a palavra "AMASSA". O saco também continua visível até o fim da fala (`props.show(bag, [(a+2, b-2)])`), por isso ele "volta inteiro" depois de explodir.
   - **Correção:** usar o horário de cada palavra, que já temos das vozes para as legendas, e prender a explosão à palavra-gatilho. O saco some no mesmo quadro e a nuvem é trocada por partículas de pó que assentam e sujam o Brutus e o balcão.
2. **Tela "Grandma" padrão.**
   - **O que acontece:** quando o roteiro pede celular sem definir a tela, o código usa a tela padrão com o título "Grandma" (`scene.py`, linha 253).
   - **Correção:** isso passa a ser **erro que bloqueia o render**. Celular sem tela escrita não entra.
3. **"Vídeo" no celular.** A tela de vídeo é só um cartão com um ícone de "play". Nunca construí a imagem do vídeo.
   - **Correção:** renderizar a cena da câmera de segurança de verdade (uma câmera no canto da cozinha, imagem preto e branco com data e hora) e colar esses quadros na tela do celular.
4. **Ações faladas que não acontecem:** flexões (P002), aperto de mão (P003), cadeiras (P003), clientes carregados (P001) e a segunda caixa (P002). O motor aceitava a fala sem a ação correspondente.

---

## 4. Plano para acabar com os "dois bonecos parados conversando"

### 4.1 Roteiro: primeiro a imagem, depois a fala
1. **Escrever cada episódio como roteiro visual:** 8 a 12 "batidas" que dão para entender **sem som** (teste do filme mudo). Cada batida diz onde cada um está, o que faz, o que muda e qual objeto entra ou sai.
2. **Regra de causa e efeito.** Uma batida tem que se ligar à anterior por "**por isso**" ou "**mas**", nunca por "e então". Se a ligação não é "por isso" nem "mas", a batida sai.
3. **Só depois escrevo as falas, por cima das ações.** Toda fala precisa responder: *por que ele diz isso agora? o que mudou na tela?*
4. **Tudo que é mencionado aparece:** Tony, clientes, fila, vó, cadeiras, segunda caixa, farelo.
5. **Personagens extras.** O Tony, a vó e os clientes viram personagens de bloco de verdade. Podem ser mudos, sem custo de voz, ou ter uma ou duas falas; nesse caso eu peço sua autorização para o gasto no ElevenLabs.
6. **Objeto com função.** Todo objeto precisa ser apresentado e depois ter consequência. Se ele não muda a história, ele não entra.
7. **No máximo 1 tela de celular por episódio,** e só quando a tela *é* a piada, como a enquete da P003. Placa como legenda fica proibida.

### 4.2 Encenação: movimento de verdade
1. **Marcação de cena** em toda batida: posição de partida, caminho e posição final de cada personagem.
   - **Meta:** alguém muda de lugar a cada 2–3 falas.
   - **Tipos:** andar falando, correr, esconder, carregar o outro, arrancar algo da mão, perseguição com obstáculo.
   - O motor já sabe andar e correr. Eu é que usei isso em 2 de 73 falas.
2. **Interação física entre os dois** em todo episódio: carregar, empurrar, apertar a mão, tomar o objeto, um esbarrar no outro.
3. **Orçamento de gestos.**
   - Nenhum gesto se repete em 4 falas seguidas.
   - "Braços pra cima" do Brutus no máximo 2 vezes por episódio.
   - Quem escuta reage com microgestos (olhar, suspirar, se afastar), não com outro gesto grande.
4. **Ação na palavra certa.** Cada reação tem uma palavra-gatilho no roteiro, por exemplo "AMASSA!" ou "É você". A animação segue antecipação → impacto → pausa, nessa palavra, e não no início da fala.

### 4.3 Animação: fim das reações artificiais
1. Cada clipe do Mixamo passa por curadoria antes de ser usado:
   - cortar o começo morto;
   - acrescentar antecipação e exagero;
   - ajustar à proporção dos bonecos de bloco (pernas curtas, braços grossos);
   - ter peso na queda, com o corpo amortecendo.
2. **Folha de aprovação por movimento:** cada ação (pulo, susto, queda, flexão, aperto de mão, carregar) vira um GIF curto que eu reviso, e que você aprova se quiser, antes de entrar em episódio.
3. Susto, pulo e deitar/cair, que hoje estão fracos, eu refaço primeiro.

### 4.4 Objetos e acabamento
- **Saco de farinha modelado:** papel com dobras, estampa e costura. Quando estoura, vira pó em partícula com nuvem, assentamento e personagem coberto de branco depois.
- **Vídeo real na tela do celular** (seção 3).
- **Farelo em close** com marca de dente, pinça e saquinho de evidência.
- **Segunda caixa de pizza** escondida no capuz ou debaixo do sofá do Bix.

### 4.5 Câmera: lista de planos por batida, não por fala
Cada batida tem planos pensados para ela:
- plano de situação;
- plano que acompanha o movimento (câmera andando junto);
- insert só para revelação;
- plano de reação.

Isso acaba com o pingue-pongue "Brutus aberto / Bix close".

### 4.6 QA de sentido, além do QA de geometria
1. **Verificador automático do roteiro**, que **bloqueia o render** se:
   - houver mais de 1 tela por episódio;
   - houver menos de 1 deslocamento a cada 3 falas;
   - um gesto se repetir antes do limite;
   - um objeto ou pessoa for citado na fala sem existir na cena;
   - houver celular sem tela definida;
   - uma ação tiver palavra-gatilho sem sincronia.
2. **Animatic antes do render final.** É o episódio inteiro em versão rápida (sem acabamento de luz, com as vozes reais), que eu assisto e te mando para aprovar a história e o movimento. Só depois vem o render pesado no GitHub. Assim erro de história aparece em minutos, não depois de horas de render.

---

## 5. Como os 3 pilotos ficariam com esse método (esboço, para discussão)

### P001 — Pizzaria
1. **Gancho:** o Brutus, branco de farinha da cabeça aos pés, carrega dois clientes de uma vez pela porta. Bix: "900 pedidos!"
2. **"10 minutos antes":** o Tony entra, aponta para o Brutus ("LONGE da massa") e sai de carro (visto pela vitrine).
3. Um cliente entra e pede pizza. **Por isso** o Brutus decide fazer a massa como treino: "3, 2, 1… AMASSA!". **No "AMASSA"** o saco explode; pó, silêncio e o Brutus branco como estátua.
4. **Mas** era o último saco: o Bix vira o saco vazio. O cliente espera, batendo o pé.
5. **Por isso** o Bix tem a ideia: o Brutus pega o cliente no colo e leva pra casa. O cliente sai feliz pela porta, e outros veem pela vitrine.
6. A fila cresce na janela: 3, 10, multidão. O Brutus entra e sai carregando gente, dois por braço.
7. **O Tony volta:** fila no quarteirão, cozinha branca, zero pizza. Ele demite o Bix.
8. **Virada final:** o Bix comemora a folga, e o Tony contrata o Brutus como "entregador humano".

### P002 — A última fatia
1. **Gancho, 3h07 da manhã:** cozinha escura, uma silhueta enorme abre a caixa de pizza no escuro.
2. **De manhã:** o Brutus abre a caixa e mostra o buraco da fatia. Interroga o Bix com uma luminária na cara.
3. **Prova:** o farelo na pinça, em close, com a marca de dente.
4. **O vídeo da câmera,** de verdade, na tela do celular. O Bix aponta: "é você".
5. O Brutus, arrasado, faz flexões **no chão**, contando.
6. **Mas** a câmera desce e revela a segunda caixa vazia debaixo do capuz do Bix. Só *agora* entra o flashback: o Bix pedindo com o cartão do Brutus. O furo de lógica some.
7. O Brutus vê o recibo. Perseguição pelo apartamento: "SUSPEITO NÚMERO 2!"

### P003 — Quem sentar perde
1. **Gancho:** os dois mergulhando no sofá ao mesmo tempo e travando no ar. "Não senta!"
2. **Hora 3, mercado:** os dois de carrinho, comprando. O Bix para diante de um mostruário de cadeiras com placa de 50%. O Brutus o empurra para longe.
3. **Hora 9, rua:** o Bix cambaleia de verdade e o Brutus agacha. Discussão. A enquete no celular é a única tela do episódio.
4. O Bix se deita na calçada: "não é sentar".
5. **Hora 10, em casa:** **aperto de mão de verdade**, empate.
6. **Mas** a porta abre: a vó está **sentada na Sofia, sendo levada** por dois entregadores. Ela acena.
7. O Bix se deita no chão onde o sofá estava.

---

## 6. Antes de voltar a renderizar
1. Reescrevo os 3 roteiros no formato de batidas visuais (seção 5, completa) para **você aprovar a história primeiro**.
2. Construo o que falta para a história aparecer:
   - personagens extras (Tony, vó, clientes);
   - pó de farinha;
   - vídeo na tela do celular;
   - aperto de mão, carregar e flexão;
   - verificador de roteiro e animatic.
3. Mando o animatic de um episódio para aprovar o ritmo e o movimento.
4. Só então vem o render final.
