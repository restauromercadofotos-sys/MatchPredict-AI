# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-19T22:16:55.675827+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2787 | 44.71% | 0.64711 | 1.07043 |
| Todas | Elo | 2787 | 50.95% | 0.60691 | 1.01483 |
| Todas | Logística | 2787 | 50.77% | 0.59982 | 1.00510 |
| Todas | Poisson | 2787 | 50.88% | 0.59936 | 1.00367 |
| Todas | Dixon-Coles | 2787 | 50.88% | 0.59938 | 1.00363 |
| Premier League | Frequência | 529 | 42.53% | 0.65706 | 1.08528 |
| Premier League | Elo | 529 | 48.02% | 0.62590 | 1.04089 |
| Premier League | Logística | 529 | 46.69% | 0.62494 | 1.03781 |
| Premier League | Poisson | 529 | 46.50% | 0.62091 | 1.03372 |
| Premier League | Dixon-Coles | 529 | 46.69% | 0.62013 | 1.03207 |
| La Liga | Frequência | 542 | 46.49% | 0.64098 | 1.06174 |
| La Liga | Elo | 542 | 51.85% | 0.59377 | 0.99909 |
| La Liga | Logística | 542 | 52.77% | 0.57956 | 0.98032 |
| La Liga | Poisson | 542 | 52.77% | 0.58008 | 0.97754 |
| La Liga | Dixon-Coles | 542 | 52.77% | 0.58022 | 0.97799 |
| Bundesliga | Frequência | 424 | 45.28% | 0.64663 | 1.06849 |
| Bundesliga | Elo | 424 | 52.12% | 0.59052 | 0.99158 |
| Bundesliga | Logística | 424 | 52.59% | 0.58843 | 0.98898 |
| Bundesliga | Poisson | 424 | 52.83% | 0.59124 | 0.99374 |
| Bundesliga | Dixon-Coles | 424 | 52.83% | 0.59144 | 0.99352 |
| Serie A | Frequência | 532 | 41.35% | 0.65357 | 1.07864 |
| Serie A | Elo | 532 | 53.57% | 0.59402 | 0.99657 |
| Serie A | Logística | 532 | 54.51% | 0.57983 | 0.98098 |
| Serie A | Poisson | 532 | 53.57% | 0.57927 | 0.97647 |
| Serie A | Dixon-Coles | 532 | 53.38% | 0.57925 | 0.97647 |
| Brasileirão Série A | Frequência | 380 | 48.68% | 0.63223 | 1.04985 |
| Brasileirão Série A | Elo | 380 | 51.84% | 0.61446 | 1.02383 |
| Brasileirão Série A | Logística | 380 | 51.05% | 0.60529 | 1.00677 |
| Brasileirão Série A | Poisson | 380 | 52.37% | 0.60623 | 1.01037 |
| Brasileirão Série A | Dixon-Coles | 380 | 52.37% | 0.60689 | 1.01153 |
| Brasileirão Série B | Frequência | 380 | 45.26% | 0.64836 | 1.07338 |
| Brasileirão Série B | Elo | 380 | 47.89% | 0.62798 | 1.04349 |
| Brasileirão Série B | Logística | 380 | 46.05% | 0.62900 | 1.04498 |
| Brasileirão Série B | Poisson | 380 | 46.84% | 0.62716 | 1.04160 |
| Brasileirão Série B | Dixon-Coles | 380 | 46.84% | 0.62731 | 1.04199 |

## Calibração de Poisson

Cada partida contribui com três previsões binárias, agrupadas por décimo.

| Estimada | Observada | N |
|---:|---:|---:|
| 7.46% | 5.97% | 134 |
| 16.24% | 15.59% | 917 |
| 25.20% | 25.70% | 3483 |
| 34.52% | 32.63% | 1508 |
| 44.75% | 45.13% | 1077 |
| 54.28% | 53.91% | 716 |
| 64.21% | 67.78% | 360 |
| 74.21% | 81.36% | 118 |
| 83.83% | 78.26% | 46 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 909 placares até 2026-12-13. 0 jogos sem hora no arquivo e 1 sem placar há mais de dois dias em todas as temporadas.
- La Liga — 922 placares até 2026-12-14. 188 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Bundesliga — 730 placares até 2026-12-18. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Serie A — 912 placares até 2026-12-18. 210 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série A — 760 placares até 2026-12-02. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série B — 760 placares até 2026-11-14. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.

O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.

## Candidatos em paralelo

Amostra comum após aquecimento. Nenhum candidato altera as probabilidades de produção.

| Modelo | N | Log Loss | Brier | RPS | Δ Log Loss |
|---|---:|---:|---:|---:|---:|
| Frequência | 2281 | 1.07118 | 0.64749 | 0.22801 | +0.06357 |
| Elo | 2281 | 1.01798 | 0.60926 | 0.20935 | +0.01037 |
| Logística | 2281 | 1.01009 | 0.60336 | 0.20644 | +0.00248 |
| Poisson | 2281 | 1.00761 | 0.60212 | 0.20609 | +0.00000 |
| Dixon-Coles | 2281 | 1.00749 | 0.60213 | 0.20613 | -0.00011 |
| Histórico curto | 2281 | 1.00548 | 0.60092 | 0.20546 | -0.00213 |
| Mando por liga | 2281 | 1.01131 | 0.60475 | 0.20708 | +0.00370 |
| Platt | 2281 | 1.00822 | 0.60290 | 0.20641 | +0.00061 |
| Ensemble | 2281 | 1.00665 | 0.60159 | 0.20585 | -0.00095 |
| Gradient Boosting | 2281 | 1.02449 | 0.61165 | 0.20988 | +0.01688 |
| Poisson bivariada | 2281 | 1.00760 | 0.60213 | 0.20608 | -0.00000 |
| Gamma global | 2281 | 1.00745 | 0.60211 | 0.20605 | -0.00015 |
| Gamma por liga | 2281 | 1.00899 | 0.60315 | 0.20655 | +0.00138 |
| Entrada na liga | 2281 | 1.01172 | 0.60466 | 0.20665 | +0.00411 |
| Elo 40/90 | 2281 | 1.01425 | 0.60693 | 0.20836 | +0.00665 |

## Previsões prospectivas

- 24h · 12 partidas registradas e 6 conferidas.
- 1h · 3 partidas registradas e 0 conferidas.
- early · 68 partidas registradas e 12 conferidas.
