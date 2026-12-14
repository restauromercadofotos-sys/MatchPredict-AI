# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-14T02:49:44.743698+00:00

Treino inicial em 2024/25 e avaliação mensal expansiva desde julho de 2025. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 1651 | 43.61% | 0.64991 | 1.07428 |
| Todas | Elo | 1651 | 51.00% | 0.60370 | 1.01072 |
| Todas | Logística | 1651 | 51.00% | 0.59465 | 0.99903 |
| Todas | Poisson | 1651 | 51.24% | 0.59441 | 0.99730 |
| Todas | Dixon-Coles | 1651 | 51.36% | 0.59430 | 0.99695 |
| Premier League | Frequência | 430 | 41.86% | 0.65870 | 1.08760 |
| Premier League | Elo | 430 | 48.60% | 0.62538 | 1.04081 |
| Premier League | Logística | 430 | 46.51% | 0.62473 | 1.03865 |
| Premier League | Poisson | 430 | 46.28% | 0.62192 | 1.03568 |
| Premier League | Dixon-Coles | 430 | 46.51% | 0.62116 | 1.03408 |
| La Liga | Frequência | 449 | 48.33% | 0.63413 | 1.05219 |
| La Liga | Elo | 449 | 51.67% | 0.59393 | 0.99894 |
| La Liga | Logística | 449 | 52.78% | 0.57963 | 0.98086 |
| La Liga | Poisson | 449 | 52.78% | 0.58132 | 0.97917 |
| La Liga | Dixon-Coles | 449 | 52.78% | 0.58148 | 0.97962 |
| Bundesliga | Frequência | 342 | 44.74% | 0.64881 | 1.07169 |
| Bundesliga | Elo | 342 | 51.75% | 0.58927 | 0.99068 |
| Bundesliga | Logística | 342 | 52.34% | 0.58515 | 0.98457 |
| Bundesliga | Poisson | 342 | 53.51% | 0.58618 | 0.98753 |
| Bundesliga | Dixon-Coles | 342 | 53.51% | 0.58640 | 0.98720 |
| Serie A | Frequência | 430 | 39.53% | 0.65846 | 1.08607 |
| Serie A | Elo | 430 | 52.09% | 0.60369 | 1.00886 |
| Serie A | Logística | 430 | 52.56% | 0.58783 | 0.98986 |
| Serie A | Poisson | 430 | 52.79% | 0.58713 | 0.98562 |
| Serie A | Dixon-Coles | 430 | 53.02% | 0.58712 | 0.98567 |

## Calibração de Poisson

Cada partida contribui com três previsões binárias, agrupadas por décimo.

| Estimada | Observada | N |
|---:|---:|---:|
| 7.39% | 5.75% | 87 |
| 16.21% | 15.33% | 561 |
| 25.07% | 25.97% | 2045 |
| 34.54% | 32.06% | 867 |
| 44.58% | 43.51% | 632 |
| 54.31% | 54.29% | 431 |
| 64.33% | 68.40% | 231 |
| 74.57% | 87.69% | 65 |
| 83.68% | 81.25% | 32 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 810 placares até 2026-09-20. 0 jogos sem hora no arquivo e 90 sem placar há mais de dois dias no ano corrente.
- La Liga — 829 placares até 2026-09-20. 290 jogos sem hora no arquivo e 81 sem placar há mais de dois dias no ano corrente.
- Bundesliga — 648 placares até 2026-09-20. 198 jogos sem hora no arquivo e 72 sem placar há mais de dois dias no ano corrente.
- Serie A — 800 placares até 2026-09-20. 260 jogos sem hora no arquivo e 90 sem placar há mais de dois dias no ano corrente.

O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.
