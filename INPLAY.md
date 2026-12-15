# Probabilidades durante a partida

Este experimento lê as probabilidades de Poisson já calculadas e não modifica o diário, os modelos de referência ou as múltiplas. O painel **Partidas → Durante o jogo** mostra as estimativas no instante observado. O GitHub Pages é estático e depende de novas execuções do Actions. Uma coleta periódica pode perder uma partida inteira. Não há cobertura minuto a minuto.

## Dados e validação

- O intervalo retrospectivo exige placar de intervalo explícito do [OpenFootball](https://github.com/openfootball/football.json), ID e data correspondentes, placar final compatível e placar parcial que não exceda o final. Uma partida terminada em 0 × 0 sem registro de intervalo continua excluída.
- Para os cortes de 30, 60 e 75 minutos, o teste usa a Bundesliga. A [OpenLigaDB](https://www.openligadb.de/) disponibiliza os eventos sob ODbL 1.0. Um exemplo de consulta é [Bundesliga 2025/26](https://api.openligadb.de/getmatchdata/bl1/2025). A cronologia deve ser monotônica, adicionar um gol por evento e reproduzir o placar dos 90 minutos. Os acréscimos fazem parte do resultado. O filtro de completude é retrospectivo e pode enviesar a seleção. Cada projeção usa somente os eventos até o corte.
- Para partidas em andamento da Bundesliga ou Premier League, o horário precisa coincidir em UTC e os clubes na ordem correta. Exige-se previsão registrada antes do início, sem atraso sinalizado ou placar final. Usa-se o último gol com minuto explícito ou um intervalo explícito. Não se presume 0 × 0 na ausência de informação. O relógio civil só rejeita estados incompatíveis ou antigos. O minuto 90 e posteriores não geram projeção, pois os acréscimos restantes são desconhecidos.
- Dados em andamento só aparecem se a consulta à fonte tiver menos de cinco minutos. O painel expira a observação no navegador. A fonte comunitária pode ter atualizações tardias. Há tolerância máxima de 24 minutos entre tempo civil decorrido e minuto informado para acomodar intervalo e pausas. Após 130 minutos do início, não se solicita mais estado para o jogo.
- O cache em `.cache/inplay` usa cinco minutos com partida elegível, seis horas na temporada corrente e 30 dias em temporadas passadas. Falhas preservam dados antigos apenas para o retrospecto. A publicação inclui os agregados dos testes, diagnósticos por fonte e projeções elegíveis. Nenhuma chave é necessária.

## Método

A função `shadow.rates` recupera as duas médias de gols implícitas no Poisson original. No minuto m, ambas são multiplicadas por (90 − m) / 90. A distribuição de Skellam da diferença de gols restantes deslocada pelo saldo observado produz o vetor 1X2 final. O algoritmo considera intensidade constante, não incorpora substituições, expulsões, pressão ou xG. Esses sinais exigem histórico confiável e comparação incremental contra essa referência.

O objeto `data.inplay` contém `states`, `eligible`, `sources` e `replay`. Antes e depois de observar o placar, a mesma amostra é avaliada por Log Loss, Brier de três classes, RPS e acurácia. Uma melhora mede o benefício de observar o jogo após o início. O intervalo agrega campeonatos diferentes dos demais cortes. Não se deve inferir desempenho prospectivo a partir da comparação entre linhas.

Para conferir os testes, execute `python -m unittest test_inplay -v`. O teste de evento corrente usa dados de teste em memória, separados da aplicação.
