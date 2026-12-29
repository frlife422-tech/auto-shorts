# Brickville Studio 3D

Um estúdio de gravação vivo: o elenco ensaia, grava, escreve e testa sozinho, e você assiste. Roda só no seu computador e não gasta crédito nenhum.

## Abrir
- **Windows:** dois cliques em `INICIAR_ESTUDIO_BRICKVILLE.bat`. Precisa do Python 3.12 (python.org, com "Add python.exe to PATH" marcado). A primeira vez baixa os pacotes e usa a internet; depois disso funciona sem ela.
- **Mac ou Linux:** `sh iniciar.sh`

## O que tem na tela
- **Câmeras:** Drone geral, Set de gravação, Sala de roteiro, Oficina 3D, Ilha de montagem e Telão cheio. Arraste para olhar em volta.
- **Episódio e versão:** trocam o vídeo do telão, o cenário do set, o storyboard do mural e o selo da auditoria.
- **Telão cheio:** tocar, avançar, ampliar o vídeo e ligar o som, quando o arquivo tem som.
- **Evolução do canal:** o painel e o mural 3D com o que já entrou nos episódios e o que espera sua aprovação.

## Vídeos
Coloque o arquivo em `midia/ep01`, `midia/ep02` ou `midia/ep05`. O nome vira a versão: `v3_mudo.mp4` aparece como "Versão 3, muda". Uma pasta nova, como `midia/ep06`, vira episódio novo.

## Evolução contínua
`dados/evolucao_continua.json` guarda tudo. O motor (`backend/evolucao.py`) olha o projeto a cada 20 segundos e registra sozinho:
- versão nova de vídeo, medida contra a anterior;
- relatório novo do Blender;
- regra que mudou na bíblia e lição nova na memória;
- uma ideia por dia em cada área, tirada de `backend/banco_ideias.json`, com rodízio das 5 estruturas.

O resumo vai para o fim de `docs/biblia_producao.md`. Ideia fica na fila até você aprovar: o motor não altera roteiro nem vídeo.

## Trava de gastos
O servidor não tem endereço, chave nem código de serviço pago. `python testes/testar.py` confere isso e o resto.

## Para programar
`INICIAR_ESTUDIO_BRICKVILLE.bat dev` abre com recarga automática (precisa do Node.js 20). O elenco e as atuações vêm do Blender: `tools/blender/pro/studio_export.py` e `studio_acting.py`.
