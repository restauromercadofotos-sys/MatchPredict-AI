# Revisão de dados históricos

Verificação em 15/12/2026. `repairs.apply(data)` completa campos ausentes em memória depois de carregar os calendários. A identificação exige campeonato, data em Brasília e par ordenado de equipes. Na Série B também exige o placar conferido. A revisão não cria partidas, não regrava a fonte original nem edita o diário de previsões. Duplicidades e divergências permanecem pendentes para revisão humana.

## Serie A italiana

Os dez placares finais da rodada 38 de 2024/25 foram normalizados pelos nomes de equipe do OpenFootball. Fonte dos placares e datas — [colaboradores da Wikipédia em italiano, Serie A 2024-2025, 38ª giornata](https://it.wikipedia.org/wiki/Serie_A_2024-2025), [histórico de edições](https://it.wikipedia.org/w/index.php?title=Serie_A_2024-2025&action=history). Os dados adaptados dessa fonte seguem [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Conferência independente na [RSSSF, Italy 2024/25, Round 38](https://www.rsssf.org/tablesi/ital2025.html). Os horários e identificadores do arquivo original são preservados.

## Série B do Brasil

Dois horários oficiais de tabela em Brasília, obtidos das fichas da CBF. Os horários de início efetivo não foram medidos. Nenhum texto, imagem ou tabela integral da CBF foi incorporado.

| Data | Jogo | Brasília | UTC | Conferência do fuso |
|---|---|---|---|---|
| 16/09/2025 | [Chapecoense × Athletico Paranaense](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-b/2025/451607/chapecoense-x-athletico-paranaense/829946?view=documentos) | 21h35 | 17/09 às 00h35 | [ge](https://ge.globo.com/sc/futebol/brasileirao-serie-b/noticia/2025/09/16/chapecoense-x-athletico-onde-assistir-ao-vivo-horario-e-escalacoes.ghtml) |
| 21/09/2025 | [Cuiabá × Chapecoense](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-b/2025/551796/cuiaba-saf-x-chapecoense/829954) | 20h30 | 21/09 às 23h30 | [Chapecoense](https://chapecoense.com/2025/09/17/programacao-semanal-17-09-a-22-09/) |

## Interpretação

O diagnóstico distingue jogos completados (`applied`), já consistentes (`verified`), ausentes (`missing`) e divergentes (`conflicts`). A chave `changes` associa cada jogo aos campos preenchidos e sua fonte. O instante `checkedAt` registra a conferência histórica. É desconhecido o instante em que cada placar ou horário ficou disponível originalmente. Essas revisões enriquecem a reconstrução retrospectiva e as previsões futuras, sem comprovar a disponibilidade desses dados na data do jogo. O ajuste histórico pode mudar os números do backtest anterior.

A suíte `python -m unittest test_repairs -v` verifica os arquivos reais, a conversão de horário que muda de dia UTC, a reaplicação sem duplicação e os bloqueios de atualização ambígua.
