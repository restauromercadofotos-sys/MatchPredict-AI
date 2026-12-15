# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-15T19:39:09.989243+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2784 | 44.72% | 0.64714 | 1.07049 |
| Todas | Elo | 2784 | 50.90% | 0.60725 | 1.01530 |
| Todas | Logística | 2784 | 50.72% | 0.60024 | 1.00572 |
| Todas | Poisson | 2784 | 50.86% | 0.59974 | 1.00425 |
| Todas | Dixon-Coles | 2784 | 50.86% | 0.59976 | 1.00420 |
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
| Bundesliga | Frequência | 423 | 45.15% | 0.64697 | 1.06897 |
| Bundesliga | Elo | 423 | 52.01% | 0.59158 | 0.99307 |
| Bundesliga | Logística | 423 | 52.48% | 0.58975 | 0.99097 |
| Bundesliga | Poisson | 423 | 52.72% | 0.59256 | 0.99572 |
| Bundesliga | Dixon-Coles | 423 | 52.72% | 0.59276 | 0.99549 |
| Serie A | Frequência | 530 | 41.51% | 0.65349 | 1.07860 |
| Serie A | Elo | 530 | 53.40% | 0.59487 | 0.99776 |
| Serie A | Logística | 530 | 54.34% | 0.58085 | 0.98253 |
| Serie A | Poisson | 530 | 53.58% | 0.58015 | 0.97777 |
| Serie A | Dixon-Coles | 530 | 53.40% | 0.58013 | 0.97778 |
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
| 7.45% | 6.11% | 131 |
| 16.24% | 15.61% | 916 |
| 25.20% | 25.70% | 3482 |
| 34.52% | 32.58% | 1507 |
| 44.75% | 45.17% | 1076 |
| 54.28% | 53.91% | 716 |
| 64.21% | 67.78% | 360 |
| 74.19% | 81.20% | 117 |
| 83.80% | 77.78% | 45 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 909 placares até 2026-12-13. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- La Liga — 922 placares até 2026-12-14. 198 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Bundesliga — 729 placares até 2026-12-13. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Serie A — 910 placares até 2026-12-14. 220 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série A — 760 placares até 2026-12-02. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série B — 760 placares até 2026-11-14. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.

O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.

## Candidatos em paralelo

Amostra comum após aquecimento. Nenhum candidato altera as probabilidades de produção.

| Modelo | N | Log Loss | Brier | RPS | Δ Log Loss |
|---|---:|---:|---:|---:|---:|
| Frequência | 2278 | 1.07126 | 0.64753 | 0.22795 | +0.06294 |
| Elo | 2278 | 1.01856 | 0.60968 | 0.20947 | +0.01025 |
| Logística | 2278 | 1.01085 | 0.60387 | 0.20659 | +0.00254 |
| Poisson | 2278 | 1.00831 | 0.60259 | 0.20622 | +0.00000 |
| Dixon-Coles | 2278 | 1.00820 | 0.60260 | 0.20625 | -0.00011 |
| Histórico curto | 2278 | 1.00619 | 0.60140 | 0.20560 | -0.00212 |
| Mando por liga | 2278 | 1.01202 | 0.60523 | 0.20721 | +0.00371 |
| Platt | 2278 | 1.00887 | 0.60334 | 0.20653 | +0.00056 |
| Ensemble | 2278 | 1.00738 | 0.60208 | 0.20599 | -0.00093 |
| Gradient Boosting | 2278 | 1.02499 | 0.61199 | 0.20996 | +0.01668 |
| Poisson bivariada | 2278 | 1.00831 | 0.60261 | 0.20621 | -0.00000 |
| Gamma global | 2278 | 1.00814 | 0.60257 | 0.20617 | -0.00017 |
| Gamma por liga | 2278 | 1.00970 | 0.60362 | 0.20668 | +0.00139 |
| Entrada na liga | 2278 | 1.01244 | 0.60513 | 0.20677 | +0.00413 |
| Elo 40/90 | 2278 | 1.01490 | 0.60739 | 0.20850 | +0.00659 |

## Previsões prospectivas

- 24h · 0 partidas registradas e 0 conferidas.
- 1h · 0 partidas registradas e 0 conferidas.
- early · 51 partidas registradas e 0 conferidas.
