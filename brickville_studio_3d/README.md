# Brickville Studio 3D

Um estúdio de gravação vivo: o elenco ensaia, grava, escreve e testa sozinho, e você assiste. Roda só no seu computador e não gasta crédito nenhum.

## Abrir
- **Windows:** dois cliques em `INICIAR_ESTUDIO_BRICKVILLE.bat`. Precisa do Python 3.12 (python.org, com "Add python.exe to PATH" marcado). A primeira vez baixa os pacotes e usa a internet; depois disso funciona sem ela.
- **Mac ou Linux:** `sh iniciar.sh`

## O que tem na tela
- **Brickville em volta:** o Complexo fica no meio de um quarteirão vivo, com cinema, estádio, hospital, pizzaria do Tony, academia e o apartamento dos dois. Moradores andam na calçada e os carros param na faixa.
- **Episódio:** troca o vídeo do telão, o cenário do set, o mural e acende o prédio daquele lugar na cidade.
- **Clima:** `Auto` segue o roteiro (o #1 é de noite; #2 e #5 são de dia). Dia, Noite e Chuva trocam à mão.
- **Câmeras:** Cidade e estúdio, Set de gravação, Sala de roteiro, Oficina 3D e props, Ilha e telão (um segundo clique abre o telão cheio). Arraste para olhar em volta.
- **Nível do estúdio e XP:** saem de fatos do projeto, nunca de tempo de uso.
- **Evolução e aprendizado:** a árvore do estúdio, as regras aprendidas, as próximas ideias, o histórico e a linha do tempo, que mostra os níveis 2 e 3 como simulação.

## Vídeos
Coloque o arquivo em `midia/ep01`, `midia/ep02` ou `midia/ep05`. O nome vira a versão: `v3_mudo.mp4` aparece como "Versão 3, muda". Uma pasta nova, como `midia/ep06`, vira episódio novo.

## Evolução contínua
`dados/evolucao_continua.json` guarda tudo. O motor (`backend/evolucao.py`) olha o projeto a cada 20 segundos e registra sozinho:
- versão nova de vídeo, medida contra a anterior;
- relatório novo do Blender;
- regra que mudou na bíblia e lição nova na memória;
- uma ideia por dia em cada área, tirada de `backend/banco_ideias.json`, com rodízio das 5 estruturas.

O resumo vai para o fim de `docs/biblia_producao.md`. Ideia fica na fila até você aprovar: o motor não altera roteiro nem vídeo.

## Níveis e XP
`backend/auto_evolucao.py` lê os roteiros em Blender, a auditoria e a memória, e guarda tudo em `dados/evolucao_state.json`.
- **Nível 2, Estúdio Profissional:** os 3 pilotos com a versão 3 montada, sem bloqueio na auditoria e aprovados por você.
- **Nível 3, Complexo Brickville Studios:** 3 episódios no ar e um cenário novo (Escola, Banco, Parque ou Shopping) num roteiro.
- **Regra aprendida:** um bloqueio que some da auditoria, ou uma correção anotada na memória, vira regra com erro e correção, e passa a ser exigida nas próximas propostas.

Só você aprova: `python backend/auto_evolucao.py aprovar ep01 v3`. Depois de postar: `python backend/auto_evolucao.py publicar ep01`.

## Trava de gastos
O servidor não tem endereço, chave nem código de serviço pago. `python testes/testar.py` confere isso e o resto.

## Para programar
`INICIAR_ESTUDIO_BRICKVILLE.bat dev` abre com recarga automática (precisa do Node.js 20). O elenco e as atuações vêm do Blender: `tools/blender/pro/studio_export.py` e `studio_acting.py`.
