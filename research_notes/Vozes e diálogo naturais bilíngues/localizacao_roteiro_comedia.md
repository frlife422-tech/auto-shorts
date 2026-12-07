# Writing and adapting short comedy dialogue for PT-BR and American English (Bix & Brutus)

Research date: 2026-12-07. Method: web searches, plus page fetches where the session's network allowed them. Many primary pages could NOT be fetched because their hosts are blocked in this cloud session: backlothelp.netflix.com, legiaodosherois.com.br, repositorio.unip.br, sistemas.intercom.org.br and social.colostate.edu. For those, findings come from search-result summaries/snippets only, so treat them as lower confidence. "Inferences" are my own judgment (native-usage knowledge plus the cited findings). They are NOT sourced facts and should be checked by a native speaker before going into the style guide.

---

## 1. Writing natively vs translating vs adapting (transcreation) for comedy

### Takeaway
Localization and dubbing sources agree that jokes should be rebuilt for the target audience (adaptation/transcreation), not translated word for word. The most fragile jokes are puns, wordplay and culture-bound references. For a two-character skit channel, the practical answer is to write each language's script from a shared beat sheet (premise, beats, punchline intent) instead of translating EN lines into PT.

### Cited Findings
- Transcreation is the far end of a chain: translation → localization → transcreation. Transcreation aims at cultural impact and brand voice, starts from a creative brief, is done by a linguist-copywriter who "re-imagines" the piece, and is often tested with target-culture people. — [Lokalise: transcreation vs translation](https://lokalise.com/blog/transcreation-vs-translation/); [Lokalise: transcreation examples](https://lokalise.com/blog/transcreation-examples/) (vendor blog, so it has a commercial interest)
- Transcreation may change the wording, the metaphor, even the call-to-action if the original doesn't land. It keeps the "emotional intent" while adapting to local values and humor. — [Lokalise](https://lokalise.com/blog/transcreation/)
- The hardest jokes to translate are the ones that rely on puns, wordplay or cultural factors. — [ATA (American Translators Association)](https://www.atanet.org/?p=18559)
- Explaining a joke keeps the literal meaning "at the expense of the actual fun". Rewriting it to get the same effect is the alternative. — [EU Translation Centre knowledge centre](https://knowledge-centre-translation-interpretation.ec.europa.eu/en/node/23633)
- Common localization failure: strings with jokes sent to translators without context (scene, speaker, visuals). — summarized from [Alconost: humor in games](https://alconost.com/en/blog/humor-in-games) and [MultiLingual: adapting humor in game localization](https://multilingual.com/articles/adapting-humor-in-video-game-localization/)
- Game localizers treat puns, rhymes, riddles and irony as needing adaptation, and "rebuild the joke from scratch to produce the same effect". — [Alconost](https://alconost.com/en/blog/humor-in-games); [MultiLingual](https://multilingual.com/articles/adapting-humor-in-video-game-localization/)
- Machine translation handles puns poorly because they rest on semantic ambiguity and linguistic discontinuity. This applies to LLM/MT-produced PT scripts. — [arXiv 2507.06506 (2025)](https://arxiv.org/pdf/2507.06506v1)
- A PT-BR dissertation (PUCRS, 2018) analyzing jokes, puns and wordplay EN→PT through Relevance Theory concludes that adaptive translation is the most likely to achieve the goal when the text is for dubbing. — [PUCRS dissertation](https://meriva.pucrs.br/dspace/bitstream/10923/12316/1/000489464-Texto%2bCompleto-0.pdf) (search summary only)
- MrBeast's localization: he started with a Spanish channel, then made separate Spanish, Russian, Portuguese and French channels with native-speaker voice-overs. The Portuguese channel reportedly drew 5–10M views per video. After YouTube's multi-language audio tracks arrived he moved to dub tracks on the main channel. — [Rest of World (2023)](https://restofworld.org/2023/youtube-foreign-language-dub/?curator=MediaREDEF); [YouTube Blog interview](https://blog.youtube/news-and-events/multi-language-audio-mrbeast-interview/); [Fortune (2023)](https://fortune.com/2023/06/14/youtube-stars-mrbeast-adam-waheed-ai-translation-languages-supercharge-growth/)
- MrBeast used the vendor Unilingo TV for most dubbing, subtitling and captions on the international channels. — [Phrase blog](https://phrase.com/blog/posts/mrbeast-global-reach) (vendor blog)
- Netflix describes its dubbing as script adaptation into the dub language, followed by careful voice casting. The public overview has no humor-specific rules. — [Netflix: how dubbing connects the world to K-content](https://about.netflix.com/en/news/how-netflix-dubbing-connects-the-world-to-k-content)

### Inferences
- For Bix & Brutus, the workflow should be **"one premise, two native scripts"**. Keep a language-neutral beat sheet (setup, escalation beats, button/punchline, visual gags, timings). Write the PT script against the beats, not against the EN lines. Allow different jokes per beat when a joke depends on English wording ("ghost member", "That's not how fruit works").
- Classify each EN joke before adapting it:
  - (a) **Situational/visual** jokes (Bix falls off the treadmill) translate almost 1:1.
  - (b) **Character-attitude** jokes (Bix's excuses) need a natural PT phrasing of the same attitude.
  - (c) **Wordplay/idiom** jokes need a new PT joke of the same type in the same beat.
  - (d) **US-culture** jokes (Venmo, Planet Fitness, 401k) need a Brazilian equivalent (Pix, Smart Fit-style budget gym, FGTS/13º).
- If the PT line needs a footnote to be funny, replace it (EU Translation Centre principle).
- Give the PT writer (human or LLM) context with each line: who is speaking, what is on screen, and which word is the "laugh word".

### Gaps
- No public source on how MrBeast's team (or any big animated-shorts channel) handles untranslatable jokes. The sources cover channel strategy only.
- The Netflix Partner Help Center PT-BR dubbing guide could not be fetched (host blocked). The search only surfaced the PT-BR **Timed Text (subtitle)** guide. No public Netflix rule on humor in PT-BR dubbing was found.

---

## 2. How Brazilian dubbing (dublagem) adapts humor

### Takeaway
Brazilian dubbing is famous for domesticating comedy: it swaps references for local ones, adds slang and local voices, and sometimes rewrites jokes entirely. Shrek with the comedian Bussunda and Todo Mundo Odeia o Chris are the classic cases. Academic work confirms that adaptation reconstructs the humor of untranslatable jokes and puns. It also shows that dubs sometimes soften or drop cultural references, and that slang and *tu* are used deliberately to mark characters socially.

### Cited Findings
- Brazilian dubbing "aproxima o texto do público local e consegue reconstruir o efeito humorístico de piadas intraduzíveis ou trocadilhos" through adaptation. — [Intercom paper on Brazilian dubbing (2025)](https://sistemas.intercom.org.br/pdf/submissao/nacional/23/0621202520110768573c0b0119d.pdf) (search summary only; host blocked)
- Shrek 1 and 2 were dubbed by Bussunda (Casseta & Planeta comedian) in Brazil, not by a "neutral" dubbing voice. Universal confirmed it kept his original dub in a re-release. This was casting a known national comedian so his comic persona carries the jokes. — [Olhar Digital (2024)](https://olhardigital.com.br/2024/03/24/cinema-e-streaming/quem-sao-os-dubladores-brasileiros-de-shrek-2/); [Rolling Stone Brasil](https://rollingstone.com.br/cinema/universal-confirma-dublagem-original-de-bussunda-em-relancamento-de-shrek/)
- AdoroCinema notes that Mauro Ramos was initially slated to voice Shrek. — [AdoroCinema curiosidades](https://www.adorocinema.com/filmes/filme-27415/curiosidades/) (minor conflict with the Bussunda framing; Mauro Ramos voiced Shrek in later films per [Itatiaia](https://www.itatiaia.com.br/entretenimento/de-pumba-ao-shrek-conheca-o-dublador-mauro-ramos-que-marcou-geracoes-com-sua-voz/))
- Academic analyses of the Shrek 2 PT-BR dub study its cultural adaptations; a UnB TCC on Shrek 1 idioms says that the limits of dubbing forced the translator into specific strategies. — [UNISAGRADO (2022)](https://repositorio.unisagrado.edu.br/bitstream/handle/1370/1/TRADU%c3%87%c3%83O%20PARA%20DUBLAGEM.pdf); [UFRGS: script vs dubbed Shrek 2](https://www.lume.ufrgs.br/handle/10183/293802); [UnB TCC (2023)](https://bdm.unb.br/bitstream/10483/39204/1/2023_BrunnaArraisMedeiros_tcc.pdf) (search summaries)
- Todo Mundo Odeia o Chris (Everybody Hates Chris) is described as "talvez o maior exemplo moderno de sitcom gringa que virou brasileira por adoção". Translation choices affect how its characters are received in Brazil, and in dubbing, orality and vocal performance add another layer. — [Legião dos Heróis (2021)](https://www.legiaodosherois.com.br/2021/por-que-original-diferente-dublado-traducao-dublagem.html) (snippet); [Revista Tópicos](https://revistatopicos.com.br/artigos/o-impacto-das-escolhas-tradutorias-na-construcao-de-personagens-na-serie-todo-mundo-odeia-o-chris); [UNIP monograph on cultural adaptation in EHC](https://repositorio.unip.br/wp-content/uploads/tainacan-items/99630/224527/ADAPTACAO-CULTURAL-NA-TRADUCAO-DA-SERIE-DE-COMEDIA-EVERYBODY-HATES-CHRIS.pdf) (blocked; could not extract its line-by-line examples)
- Legião dos Heróis: dubbing changes are not only about jokes. Any expression may be changed to fit lip sync and timing. — [Legião dos Heróis](https://www.legiaodosherois.com.br/2021/por-que-original-diferente-dublado-traducao-dublagem.html) (snippet)
- Counterpoint: an undergraduate study comparing an English series with its PT-BR dub found that the dub **tended to soften humor and omit specific cultural references**. Adaptation is not always successful. — [UESPI TCC](https://sistemas2.uespi.br/bitstream/tede/3173/2/Trabalho%20de%20Conclus%c3%a3o%20de%20Curso%20Completo.pdf) (search summary)
- In the PT-BR dub of *Rio*, the dub used slang, the pronoun **tu** and nonstandard verb conjugation to mark lower-class Carioca characters, where the English original relied on paralinguistic features. Foreignization was used sparingly and only for specific effects such as humor. — [Translatio/UFRGS (2020)](https://seer.ufrgs.br/translatio/article/viewFile/104782/59053)
- A Brazilian article on dubbing and box office describes a comedy whose localization used "typical local slangs and expressions" that fans still admire. — [JBox](https://www.jbox.com.br/?p=89720)
- Streaming services have changed norms toward more permissive profanity in PT-BR subtitles. — [Cadernos de Tradução/UFSC: "Curse words and turpiloquies galore"](https://periodicos.ufsc.br/index.php/traducao/article/view/99146)
- Netflix's Portuguese Timed Text guide says that both formal and colloquial styles are acceptable if they suit the program, citing *Orange Is the New Black* as a show that calls for colloquial style. (Possibly the European-Portuguese guide; snippet only.) — [Netflix Portuguese Timed Text Style Guide](https://backlothelp.netflix.com/hc/en-us/articles/216787938-Portuguese-Timed-Text-Style-Guide)

### Inferences
- The Brazilian dubbing lesson for this channel: **voice and persona carry the joke** (Bussunda as Shrek). Brutus's PT voice should sound like a recognizable Brazilian gym "coach/maromba" type, not a translated American coach. Bix should sound like a Brazilian *folgado/enrolão*.
- Local slang works best when it fits a character, not sprinkled everywhere. *Rio* used slang and *tu* to characterize specific people. Give each character a small, consistent PT lexicon. Bix: "pô", "mano", "tipo", "sei lá", "relaxa". Brutus: "bora", "foco", "sem desculpa", "tá pago", "monstro".
- Keep "huss" untranslated as Brutus's catchphrase. A catchphrase is a brand asset, and selective foreignization fits the *Rio* finding.

### Gaps
- I could not find a direct interview with the Shrek or Simpsons PT-BR translators (e.g. on specific jokes) in the accessible results, and no verified line-by-line examples (EN line vs PT dub line) from Shrek, Simpsons or Todo Mundo Odeia o Chris. The UNIP and Intercom PDFs likely contain them but were blocked.
- Claims online that a specific person (e.g. "Garcia Júnior") adapted The Simpsons' jokes could not be verified.

---

## 3. What makes short comedy dialogue sound native in PT-BR

### Takeaway
Native-sounding PT-BR skit dialogue uses spoken forms (tá, tô, pra, cê, né, aí, pô) and short clauses. It drops subject pronouns and possessives that English requires, keeps one consistent second-person system (você + te + seu is the safe national choice), uses reais with Brazilian-looking prices, and avoids calques (literal idioms, false friends like "atualmente" for "actually", English word order). Current Gen-Z slang ages fast and sounds forced on adult characters. Gym and broke vocabulary (shape, frango, monstro, maromba, tá pago, liso/duro/quebrado, boleto, Pix) is safer and evergreen.

### Cited Findings
**Second person (você/tu):**
- Most of Brazil falls in the "só você" subsystem, per the reference map of Scherre et al. (2015). North and Northeast may use more *tu* (>60%) with partial verb agreement. In Rio Grande do Sul, *tu* is the majority pronoun. — [UFC article (2021) reproducing Scherre et al. 2015](https://repositorio.ufc.br/bitstream/riufc/65548/1/2021_art_mmpscherrecqandrade.pdf)
- Simplified teaching summary: *tu* with 2nd-person verb in RS and Belém; *tu* with 3rd-person verb ("tu vai") in Rio de Janeiro and much of the Northeast. — [Elon.io: regional pronoun variation](https://elon.io/grammar/portuguese-brazil/regional/pronoun-variation) (less authoritative)
- In the Federal District/Goiás, tu/você oscillation is described as variation "em expansão". — [UnB TCC (2023)](https://bdm.unb.br/bitstream/10483/39626/1/2023_TifannySilvaMartins_tcc.pdf) (search summary)

**Calques:**
- "Aplicar (para uma vaga)" in the sense of "to apply/candidatar-se" is a semantic loan from English. — [UFPel SIIEPE (2025)](https://anais-siiepe.ufpel.edu.br/2025/LA_04675.pdf)
- Some verb+noun combos are legit ("fazer sentido" = "make sense" is accepted), and there is no rule predicting which combos are calques. You have to learn the collocation. — [Elon.io: calque errors](https://elon.io/grammar/portuguese-brazil/errors/calque-errors)
- English idioms translated "ao pé da letra" don't make sense to Brazilians (e.g. "fall short" ≠ "cair curto"). Literal translation of idioms is not recommended. — [Educa Mais Brasil](https://www.educamaisbrasil.com.br/enem/ingles/expressoes-em-ingles); [Quero Bolsa](https://querobolsa.com.br/revista/expressoes-ingles-nao-fazem-sentido-quando-traduzidas-ao-pe-da-letra)

**Numbers (subtitle convention, not dialogue):**
- The Netflix PT-BR Timed Text guide says to spell out numbers 1–10 in subtitles. — [Netflix PT-BR Timed Text Style Guide](https://backlothelp.netflix.com/hc/en-us/articles/215600497-Portuguese-Brazil-Timed-Text-Style-Guide) (snippet; host blocked)

**Gym slang (academês):**
- "Marombeiro" means someone who takes weight training very seriously. Malhar, maromba and sarado are listed as physical-education slang. — [Centauro: guia rato de academia (2026)](https://www.centauro.com.br/arena/artigo/fitness/guia-rato-de-academia); [UERJ Palimpsesto](https://www.e-publicacoes.uerj.br/palimpsesto/article/download/35127/24840/117124)
- "Shape" means body shape. "O shape está vindo" is called the biggest compliment among gym rats. — [Gazeta SP: "você fala academês?"](https://www.gazetasp.com.br/gazeta-mais/as-academias-tem-idioma-proprio-voce-fala-academes/)
- "Frango" means someone who is still weak or skinny ("não tá no shape ainda"). One user report says that in some Northeast states "frango" can be a pejorative for gay. — user comments on [Pelando](https://www.pelando.com.br/d/regata-frango-meu-ovo-r-25-fd6a) (UNVERIFIED, user-generated; flag the risk)
- "Tá pago" is current gym slang on social media for "workout done / mission accomplished" (Correio Braziliense, 2025). Its etymology is undocumented. — [Correio Braziliense (2025-04-27)](https://edicao.correiobraziliense.com.br/correiobraziliense/2025/04/27/124339/pdf/R18-REV-2704-DIG.pdf); [Pensador: frases de treino](https://www.pensador.com/frases_de_treino)
- "Treino fofo" means a soft/too-easy workout, a recent expression explained by a specialist. — [Vitat](https://vitat.com.br/treino-fofo/)
- A 2025 trend: the GymRats app turning even sedentary people into "ratos de academia". — [Correio 24 Horas (2025)](https://www.correio24horas.com.br/em-alta/o-que-e-gymrats-app-vira-tendencia-e-transforma-ate-sedentarios-em-ratos-de-academia-0625)

**Broke slang:**
- "Liso" means without money. It is attested in Bahia and Ceará glossaries and also listed for the Southeast, so it is not exclusively Northeastern (it also exists in European Portuguese). — [Dicio: gírias regionais](https://www.dicio.com.br/girias-e-expressoes-regionais-brasileiras/); [Toda Matéria: gírias por região](https://www.todamateria.com.br/girias-de-cada-regiao-do-brasil-dicionario-regionalista/); [BlaBlaCar: gírias nordestinas](https://blog.blablacar.com.br/dicas/girias-nordestinas)
- "Quebrado" ("Tô quebrado esse mês") is listed among Northeastern slang but is used nationally. "Durango", "lascado" and "a perigo" are Ceará variants. — [BlaBlaCar](https://blog.blablacar.com.br/dicas/girias-nordestinas); [Dicio](https://www.dicio.com.br/girias-e-expressoes-regionais-brasileiras/)
- "Duro" is old slang, still widely used, more in urban centers. "Boleto" is heavily used in memes and jokes about adult life. — [Nubank: glossário financeiro brasileiro](https://blog.nubank.com.br/glossario-financeiro-brasileiro/)

**Current youth/internet slang (2024–2026):**
- 2025–2026 Gen Z/Alpha slang in Brazilian press: "farmar aura" (TikTok, "+1000 de aura"), "ficou gag" (shocking, left speechless), "tankar" (to put up with), "6-7" (Dictionary.com word of 2025, "brain rot"), "delulu", "cringe", "plot", "ghosting", "juro" as an intensifier, "10/10". — [O Imparcial (Jun 2026)](https://oimparcial.com.br/noticias/2026/06/farmar-aura-ficou-gag-tankar-entenda-as-principais-girias-usadas-pelas-novas-geracoes/); [Itatiaia](https://www.itatiaia.com.br/trends/farmar-aura-six-seven-e-cringe-o-que-significam-as-girias-dos-jovens-de-hoje/); [TNH1](https://www.tnh1.com.br/noticia/nid/farmar-aura-ficar-gag-e-six-seven-veja-7-girias-que-estao-dominando-a-internet/); [Olhar Digital (Jun 2025): 40 gírias](https://olhardigital.com.br/2025/06/07/internet-e-redes-sociais/40-girias-da-internet-para-voce-conhecer-e-saber-como-usa-las-online/)
- Preply's ranking of the most popular slang in Brazil in **2024**: "calabreso" (1st), "244", "PPRT" (papo reto), "paia", "BTF" (bota fé). — [Itatiaia (2024)](https://www.itatiaia.com.br/brasil/ranking-revela-as-10-girias-mais-populares-de-2024-no-brasil/) (flag: 2024, may already feel dated)
- Big 2025 Brazilian memes recapped by Band included "Patixa", "Telo" and "brainrot". — [Band Entretê (Dec 2025)](https://www.band.com.br/entretenimento/patixa-telo-brainrot-e-mais-relembre-10-memes-que-marcaram-2025-202512261524)

### Inferences
These are rules for the style guide based on native-usage judgment. They are unsourced and need a native-speaker check.

**R1. Write how it is spoken.** Use tá/tô/tava, pra/pro, cê (sparingly: TTS may mispronounce it, so test in ElevenLabs), né, aí, pô, cara/mano, bora, vamo. Example: "Você está indo para a academia?" becomes "Cê tá indo pra academia?". Avoid "vamos nós", "Eu estou" in casual lines, and the mesóclise/formal "Fá-lo-ei".

**R2. Drop what English forces you to say.**
- Subject pronouns: "Eu acho que eu vou comer" → "Acho que vou comer".
- Possessives on body parts and obvious things: "Eu machuquei minha perna" → "Machuquei a perna".
- Direct translations of "you know", "like", "I mean": use "tipo", "sabe?", "quer dizer" only where a Brazilian would.

**R3. Pick one 2nd-person system per character and stick to it.** For a national YouTube audience: **você/cê + te + seu/sua** ("Cê sabe que eu te avisei, né? A culpa é sua."). "Te" with você is universal colloquial PT-BR, so it is fine. Avoid *você + teu* in the same breath (that is the "mixing você and teu" problem the owner noticed). Use *tu* only as a deliberate regional character trait (Gaúcho, Carioca, Nordestino), and then conjugate consistently ("tu vai" is colloquial RJ/NE; "tu vais" sounds Gaúcho or formal).

**R4. Calque blacklist with native alternatives** (EN → literal → natural):
- "That's not how fruit works" → "Não é assim que fruta funciona" → rewrite the joke: "Banana não é pré-treino, Bix." / "Isso não é fruta, é sobremesa." The "That's not how X works" frame exists in PT ("não funciona assim") but sounds dubbed when X is concrete.
- "A shrug with confidence" → "Um dar de ombros com confiança" → "É um 'sei lá' com convicção." / "É um 'tanto faz' cheio de atitude."
- "Ghost member" → "sócio fantasma" → "Cê é patrocinador da academia: paga e nunca vem." / "aluno fantasma" (closer to Brazilian usage; "sócio" sounds like a country club).
- "Pay with MY card" → "Paga com o MEU cartão" → "Passa no meu cartão." / "Deixa que eu passo no meu." In PT, emphasis comes from word order and particles ("no MEU, não; no seu") rather than vocal stress alone. Also note that Brazilians mostly "passam o cartão" or "fazem um Pix".
- "Actually…" → "Atualmente…" (false friend: means "currently") → "Na real…", "Na verdade…".
- "Are you kidding me?" → "Você está me zoando?" (OK but long) → "Tá de brincadeira?", "Fala sério!", "Cê tá de sacanagem?" (mildly vulgar).
- "No way!" → "Sem caminho" (nonsense) → "Nem ferrando!", "Nem a pau!", "De jeito nenhum!", "Nem pensar!".
- "Let's go!" → "Vamos ir!" → "Bora!", "Vamo que vamo!".
- "You got this!" → "Você tem isso!" → "Cê consegue!", "Vai que dá!".
- "Good job" → "Bom trabalho" (sounds corporate) → "Mandou bem!", "Boa!".
- "Oh my God" → "Oh meu Deus" → "Nossa!", "Caramba!", "Meu Deus do céu!", "Misericórdia!".
- "At the end of the day" → "No final do dia" → "No fim das contas".
- "I'm broke" → "Eu estou quebrado" (OK) → "Tô liso.", "Tô duro.", "Tô zerado.", "Tô sem um real.".
- "Excuse me?!" (indignant) → "Com licença?!" → "Como é que é?!", "Oi?!".
- "Dude/bro" → "Cara/mano" OK. "Bro/brother" is actually used in Brazilian gym culture, so Brutus can say it.
- Gerundismo ("Vou estar fazendo") is a classic translated-English tic. Avoid it.

**R5. Keep lines short.** One idea per line, around 6–12 words. English → PT tends to run longer, so cut words rather than speed up the TTS. Prefer stacking two short lines.

**R6. Money: localize to reais and Brazilian-looking prices.**
- Use "R$ 49,90" / "quarenta e nove e noventa", not "$50"/"cinquenta dólares".
- Colloquially, "dez conto", "cinco pila" (pila is southern-ish). Note that in Brazil "conto" in speech is singular even for plurals: "dez conto".
- Use broke-life objects: boleto vencido, fatura do cartão, "caiu o salário", "fim do mês", Pix, "parcelar em 12x sem juros", "tá no vermelho", "cheque especial", vale-refeição.

**R7. Slang triage.**
- Safe/evergreen: shape, frango, monstro, maromba/marombeiro, rato de academia, tá pago, treino fofo, bora, mano, liso, duro, quebrado, boleto, fim do mês.
- Risky/fast-aging (use only as a deliberate joke, e.g. Brutus trying to sound young and failing): farmar aura, 6-7, gag, delulu, calabreso, PPRT, BTF.
- Regional: liso (strong in NE, but understood nationally), tu, véi (Brasília/Goiás), "bah/tchê" (RS), "oxe/vixe" (NE; widely understood thanks to the internet).
- Avoid "frango" as a standalone insult in a way that can read as a homophobic slur (regional risk, see the cited user report). Keep it clearly about being skinny ("peito de frango", "shape de frango").

**R8. For ElevenLabs PT voices.** Write colloquial forms phonetically only where needed. "Pra" and "tá" are generally read correctly; "cê" and "vamo" should be tested. Put the laugh word last (see section 5) so the TTS's natural end-of-phrase intonation lands on it.

### Gaps
- No reliable 2026 source on Brazilian gym slang trending specifically this year (e.g. newer terms beyond shape, frango, tá pago, treino fofo). Popular memes like Bambam's "Birl!" and "Hora do show" are well known but I found no source in this session; they are also 2010s-era, so possibly dated.
- No source found on how ElevenLabs PT-BR voices handle colloquial spellings (cê, vamo, tô). This needs an A/B test.
- No source found quantifying PT vs EN length expansion for dubbing (a common industry rule of thumb is 15–30%, but it is unverified here).
- Current typical prices (pizza, Smart Fit-style monthly plans) were not researched. Check before writing price jokes.

---

## 4. Natural American-English short comedy dialogue

### Takeaway
American comedic dialogue relies on contractions, short punchy lines, the funny word at the very end, and silence after the punchline ("don't step on your laugh"). Gym vocabulary (gains, leg day, bulking/cutting, PR, natty, broscience, swole, yoked) is safe and evergreen. Gen-Z slang ages in months, and teens/Gen Z rank terms like "6-7", "skibidi", "rizz" and "pookie" as cringe, so use them only as character jokes (e.g. Brutus misusing them).

### Cited Findings
- Gym slang: "gains" = progress in size/strength; "broscience" = locker-room myths passed between gym bros; "guns" = big arms; "yolked/yoked" = big neck/trap mass; "cutting" = opposite of bulking; "maxing out" = one rep at the heaviest weight. — [Garage Gym Reviews: gym lingo](https://garagegymreviews.com/gym-lingo); [BarBend: gym slang](https://barbend.com/gym-slang/); [Fitness Mentors: 2026 Guide to Gym Lingo](https://www.fitnessmentors.com/guide-to-gym-lingo/); [Legion Athletics](https://legionathletics.com/gym-terms)
- Current Gen Z slang in 2025 coverage includes "crashing out", "locking in", "6-7", "mogging", "glazing", "aura farming", "Ohio" (= weird/absurd), "huzz". — [Fox News: Gen Z slang 2025](https://www.foxnews.com/lifestyle/test-yourself-gen-z-slang-2025-can-you-decode-huzz-glazing); [Yahoo: rizz, 6-7, aura, twin, chopped, gagged, washed](https://www.yahoo.com/news/articles/rizz-6-7-aura-twin-120808184.html); [AOL: 15 slang words Gen Zers are using in 2025](https://www.aol.com/articles/14-slang-words-gen-zers-170107146.html)
- A Preply survey (reported by Vice) ranked "6-7", "skibidi", "sorry not sorry", "pookie", "wifey" and "rizz" among the cringiest expressions for Gen Z respondents. — [Vice](https://www.vice.com/en/article/gen-z-hates-these-popular-words-for-being-insanely-cringe/) (informal survey)
- "Cheugy" became mainstream, and Gen Z now considers the word itself cheugy. Millennial "on fleek" burned out fast. "Adulting", "YOLO" and "I was today years old" are joked about as dated. — [Reader's Digest](https://www.rd.com/list/gen-z-slang/); [Upworthy](https://www.upworthy.com/millennial-slang-cringe-but-love/?nb=1)
- Teens say they cringe when brands use slang. — [Business Insider India](https://www.businessinsider.in/slideshows/miscellaneous/teens-say-they-cringe-when-brands-use-these-7-outdated-slang-words-heres-what-gen-z-is-saying-instead/slidelist/64712045.cms) (older article)
- A Colorado State guide for social media managers on 2026 slang exists. — [CSU Social: New year, new slang 2026](https://social.colostate.edu/best-practices/new-year-new-slang-words-social-media-managers-should-know-in-2026/) (could not fetch; host blocked)

### Inferences
- **Contractions always**: "I'm", "you're", "gonna", "wanna", "gotta", "ain't" (for emphasis only). "I am not going to the gym" reads robotic. Use "I'm not going to the gym." or "Gym? Nah."
- **Bix lexicon**: "bro, chill", "technically…", "in my defense…", "that's a future-me problem", "I'm broke broke", "my bank account said no", "Venmo me". **Brutus lexicon**: "Let's GO", "huss", "no excuses", "leg day", "gains", "PR", "lock in", "we're bulking", "that's cardio".
- **Slang policy**: evergreen gym terms are fine. Current Gen Z slang (aura, lock in, crash out, mog, glazing) is okay in about one line per episode, ideally as a joke about the character (Brutus: "Your aura is at negative leg day."). Avoid the Preply "cringe list" unless the joke IS the cringe.
- US broke humor reference points: rent, student loans, Venmo requests, $7 coffee, overdraft fees, "my card got declined", Klarna/"buy now pay later" on pizza.

### Gaps
- The CSU 2026 slang list and any December 2026 slang roundup could not be accessed. Slang currency for 2026 is based on 2025 coverage plus a June 2026 Brazilian article, and should be refreshed.
- "Skip leg day", "PR" and "natty" were not defined in the fetched glossaries (they are standard gym terms: personal record and natural/no steroids), so this rests on general knowledge, not a citation.

---

## 5. Comedy structure that survives across languages and punchline placement in PT

### Takeaway
Rule of three, callbacks, "funny word last" and "stop talking after the laugh" all work in both languages. The main risk in PT is that literal translation from English moves the laugh word into the middle of the sentence. Portuguese's flexible word order (topic first, fronted objects, sentence-final "não", tags like "né") makes it easy to put the punch word last if the writer does it deliberately.

### Cited Findings
- Rule of three: two expected items, then a third that breaks the pattern (groundwork, pattern, break). — [Writer's Digest: Triple the funny](https://writersdigest.com/there-are-no-rules/comedy-writing-secrets-triples); [The Script Lab](https://thescriptlab.com/?p=443)
- Warning: using the rule of three by default comes out "VERY mechanical and choppy". — [Goodreads author blog: WriteTip rule of threes](https://www.goodreads.com/author_blog_posts/20586785-writetip-using-the-rule-of-threes-to-up-humor-tension-and-nuance) (opinion)
- Callbacks are a payoff for earlier setups, "a laugh-inducing Chekhov's gun", and can serve as the final punchline. One callback is enough. — [Backstage: callbacks](https://www.backstage.com/magazine/article/callback-comedy-explained-76712/)
- In sketches the final punchline is "by far the hardest element to get right". A good test is moving the funny element to the end. — [British Comedy Guide: final punchline tips](https://comedy.co.uk/pro/inside_track/sketch-writing-final-punchline-tips)
- Order beats "least funny to funniest". "You can ruin a joke by saying three more words after the punchline… It's called stepping on your laugh" (sketch writer Hogan, quoted in the same set of sketch-writing results; exact URL uncertain between [British Comedy Guide](https://comedy.co.uk/pro/inside_track/sketch-writing-final-punchline-tips) and [Final Draft: 10 sketch tips](https://www.finaldraft.com/blog/10-sketch-writing-tips-on-writing-from-sketch-masters)).
- Joke structure: setup plus punchline, with the reveal at the end. — [MasterClass: what is a punchline](https://www.masterclass.com/articles/what-is-a-punchline); [Backstage: how to write a joke](https://www.backstage.com/magazine/article/art-writing-joke-742/)

### Inferences
**PT punchline placement techniques**, each with EN → bad literal PT → good PT:
1. **Front the topic, end on the twist.** "I skipped leg day because I respect my legs." → "Eu pulei o treino de perna porque eu respeito minhas pernas." → "Treino de perna eu pulei. Por respeito às pernas."
2. **Use the sentence-final "não" or a tag to land the beat.** "I'm not lazy, I'm energy-efficient." → "Eu não sou preguiçoso, eu sou eficiente em energia." → "Preguiçoso não. Econômico." / "Preguiça? Isso é economia de energia, mano."
3. **Turn English adjective+noun jokes into short noun phrases.** "a confident shrug" → "um 'sei lá' com convicção".
4. **Put the reveal word after the comma**, never before a long relative clause. PT relative clauses ("que…") push the punch word into the middle.
5. **Rule of three in PT**: keep items parallel and short. "Pizza, sofá e… agachamento? Não, pizza de novo."
6. **Callbacks**: in PT, the callback phrase must be identical both times. If the EN callback is wordplay, invent a PT phrase that can repeat ("tá pago" is a natural callback for Brutus; "amanhã eu começo" for Bix).
7. **After the punchline, end the line.** No "né, mano?" after the laugh word, which is the PT version of stepping on the laugh. Put tags *before* the punch ("Mano, sabe o que é isso? Preguiça.").
8. For the AI voice, keep the punch word in the last 1–2 words so the falling intonation and any pause/cut land on it. This connects to the near-continuous dialogue preference: use pauses only as deliberate comic beats.

### Gaps
- I found no academic source specifically on how Portuguese word order affects punchline timing in dubbing. The techniques above are inferences.

---

## 6. Brazilian gym and broke-humor culture references to replace US ones

### Takeaway
Brazil has a rich, meme-ready money-anxiety culture ("o brasileiro não teme o fim do mundo, teme o fim do mês", boleto, Pix, salário que acaba) and a strong academia/marombeiro culture (shape, frango, tá pago, rato de academia, marmita, frango com batata-doce, whey/creatina). Statistics support "broke at the end of the month" as relatable: about half of workers run out of money before the month ends.

### Cited Findings
- Serasa Experian (2026): 53% of workers end the month without enough money (54% in 2025). — [BP Money](https://bpmoney.com.br/?p=417769)
- SalaryFits: for 54% of formal/PJ workers the salary doesn't last until the end of the month, the lowest rate since 2018. — [Seu Dinheiro (2025)](https://www.seudinheiro.com/2025/financas-pessoais/seu-salario-dura-ate-o-fim-do-mes-para-a-maioria-dos-brasileiros-a-resposta-ainda-e-nao-mas-isso-ja-foi-pior-otpr/)
- Klavi (7k+ people): one-third of Brazilians spend their whole salary within 36 hours. — [O Hoje (Aug 2025)](https://ohoje.com/2025/08/28/um-terco-dos-brasileiros-gasta-todo-o-salario-em-ate-36-horas/)
- The joke "o brasileiro não teme o fim do mundo, teme o fim do mês", when the boletos arrive. — [Canal Rural](https://www.canalrural.com.br/opiniao-noticias/o-brasileiro-nao-teme-o-fim-do-mundo-teme-o-fim-do-mes/)
- Humor listicles about payday and end of month: juntar moedinhas, "no negativo". — [Guia da Semana: fim do mês](https://www.guiadasemana.com.br/comportamento/noticia/11-situacoes-que-todo-mundo-enfrenta-no-final-do-mes); [Guia da Semana: dia do pagamento](https://www.guiadasemana.com.br/comportamento/noticia/16-pensamentos-que-todo-mundo-tem-no-primeiro-dia-de-pagamento-do-salario)
- "Boleto" is widely used in slang, memes and jokes about adult life. — [Nubank glossary](https://blog.nubank.com.br/glossario-financeiro-brasileiro/)
- Pix is a meme topic: the 2025 "taxação do Pix" rumors and the Central Bank's criticized meme reply; "O Pix é nosso" memes after the US investigation of Pix (2025). — [Contábeis](https://www.contabeis.com.br/noticias/68885/bc-usa-meme-e-gera-polemica-ao-desmentir-fake-news-sobre-pix/); [Correio 24 Horas](https://www.correio24horas.com.br/brasil/investigacao-de-trump-contra-o-pix-gera-memes-nas-redes-sociais-0725); [Revista Oeste](https://revistaoeste.com/politica/monitoramento-do-pix-vira-meme-nas-redes-sociais/)
- Academia culture terms: rato de academia, marombeiro, shape, tá pago, treino fofo (see section 3). — [Centauro](https://www.centauro.com.br/arena/artigo/fitness/guia-rato-de-academia); [Gazeta SP](https://www.gazetasp.com.br/gazeta-mais/as-academias-tem-idioma-proprio-voce-fala-academes/); [Vitat](https://vitat.com.br/treino-fofo/)
- Gyms are booming in Brazil. — [Band: "academia em alta"](https://www.band.com.br/nacional/brasil/academia-em-alta) (search result only; details not extracted)

### Inferences
Swap table (US reference → Brazilian replacement). These are unsourced suggestions; check each with a native speaker.
- Venmo me / split the check → "Faz um Pix aí" / "Me manda um Pix" / "Racha a conta".
- Card declined → "Cartão recusado" / "Deu saldo insuficiente" / "Tá no limite".
- Rent is due / bills → "O boleto venceu" / "Fatura do cartão chegou" / "É dia 5 ainda e eu já tô liso".
- Payday → "Caiu o salário" / "Dia do pagamento" (and gone in 36 h, which is the Klavi stat as a joke).
- Buy now, pay later → "Parcela em 12x sem juros".
- Ramen noodles (broke food) → "miojo", "pão com ovo", "arroz, feijão e ovo".
- Meal prep / chicken and rice → "marmita", "frango com batata-doce", "ovo cozido", "whey".
- Protein shake / pre-workout → "whey", "creatina", "pré-treino".
- Planet Fitness, the cheap gym membership → "academia de 99 e noventa" (generic; avoid brand names unless deliberate).
- "Gym membership I never use" → "Pago academia pra não ir" / "aluno fantasma" / "patrocinador da academia".
- Leg day → "treino de perna" / "dia de perna" (both are used; "dia de perna" is a direct calque that IS used in gym memes, but "treino de perna" is safer).
- Swole / jacked → "monstro", "trincado", "grandão", "no shape".
- Skinny guy → "frango" (see the regional caveat), "magrelo", "shape de frango".
- New Year's resolution → "Segunda eu começo" / "Ano que vem eu começo" (a very Brazilian procrastination trope).
- Pizza night → "Pizza de sexta", "rodízio de pizza" (all-you-can-eat pizza is a strongly Brazilian reference that fits Bix perfectly).
- Thanksgiving / Super Bowl → "Ceia de Natal", "Carnaval", "churrasco de domingo", "jogo do Brasil".

### Gaps
- No sourced data on Brazilian pizza/rodízio prices, typical budget-gym prices in 2026, or the most-memed gym influencers of 2026. Verify before price- or person-specific jokes.
- "Rodízio de pizza", "segunda eu começo", "marmita" and "frango com batata-doce" as memes are common knowledge to Brazilians but were not sourced in this session.
