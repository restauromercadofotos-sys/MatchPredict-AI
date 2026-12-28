# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-28T01:19:30.077584+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2831 | 44.75% | 0.64687 | 1.07008 |
| Todas | Elo | 2831 | 51.11% | 0.60647 | 1.01420 |
| Todas | Logística | 2831 | 50.90% | 0.59928 | 1.00429 |
| Todas | Poisson | 2831 | 51.01% | 0.59884 | 1.00294 |
| Todas | Dixon-Coles | 2831 | 51.04% | 0.59885 | 1.00286 |
| Premier League | Frequência | 547 | 42.60% | 0.65688 | 1.08502 |
| Premier League | Elo | 547 | 48.26% | 0.62473 | 1.03920 |
| Premier League | Logística | 547 | 46.80% | 0.62358 | 1.03569 |
| Premier League | Poisson | 547 | 46.44% | 0.62019 | 1.03271 |
| Premier League | Dixon-Coles | 547 | 46.80% | 0.61940 | 1.03098 |
| La Liga | Frequência | 552 | 46.74% | 0.63978 | 1.05993 |
| La Liga | Elo | 552 | 52.36% | 0.59129 | 0.99550 |
| La Liga | Logística | 552 | 53.44% | 0.57602 | 0.97518 |
| La Liga | Poisson | 552 | 53.44% | 0.57667 | 0.97267 |
| La Liga | Dixon-Coles | 552 | 53.44% | 0.57682 | 0.97311 |
| Bundesliga | Frequência | 432 | 45.60% | 0.64605 | 1.06773 |
| Bundesliga | Elo | 432 | 52.55% | 0.59012 | 0.99104 |
| Bundesliga | Logística | 432 | 52.78% | 0.58880 | 0.98950 |
| Bundesliga | Poisson | 432 | 53.01% | 0.59155 | 0.99417 |
| Bundesliga | Dixon-Coles | 432 | 53.01% | 0.59173 | 0.99391 |
| Serie A | Frequência | 540 | 41.11% | 0.65390 | 1.07910 |
| Serie A | Elo | 540 | 53.33% | 0.59580 | 0.99912 |
| Serie A | Logística | 540 | 54.26% | 0.58169 | 0.98366 |
| Serie A | Poisson | 540 | 53.52% | 0.58056 | 0.97830 |
| Serie A | Dixon-Coles | 540 | 53.33% | 0.58054 | 0.97830 |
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
| 7.45% | 5.88% | 136 |
| 16.25% | 15.50% | 929 |
| 25.21% | 25.67% | 3537 |
| 34.52% | 32.51% | 1535 |
| 44.74% | 45.59% | 1101 |
| 54.28% | 53.60% | 722 |
| 64.21% | 67.95% | 365 |
| 74.20% | 81.51% | 119 |
| 83.88% | 78.72% | 47 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 927 placares até 2026-12-26. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- La Liga — 932 placares até 2026-12-21. 188 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Bundesliga — 738 placares até 2026-12-20. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Serie A — 920 placares até 2026-12-20. 210 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série A — 760 placares até 2026-12-02. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série B — 760 placares até 2026-11-14. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.

O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.

## Candidatos em paralelo

Amostra comum após aquecimento. Nenhum candidato altera as probabilidades de produção.

| Modelo | N | Log Loss | Brier | RPS | Δ Log Loss |
|---|---:|---:|---:|---:|---:|
| Frequência | 2325 | 1.07074 | 0.64720 | 0.22812 | +0.06410 |
| Elo | 2325 | 1.01715 | 0.60868 | 0.20932 | +0.01052 |
| Logística | 2325 | 1.00900 | 0.60263 | 0.20629 | +0.00237 |
| Poisson | 2325 | 1.00664 | 0.60143 | 0.20598 | +0.00000 |
| Dixon-Coles | 2325 | 1.00648 | 0.60143 | 0.20601 | -0.00015 |
| Histórico curto | 2325 | 1.00426 | 0.60008 | 0.20528 | -0.00238 |
| Mando por liga | 2325 | 1.01014 | 0.60395 | 0.20692 | +0.00350 |
| Platt | 2325 | 1.00716 | 0.60217 | 0.20627 | +0.00053 |
| Ensemble | 2325 | 1.00566 | 0.60090 | 0.20573 | -0.00098 |
| Gradient Boosting | 2325 | 1.02286 | 0.61064 | 0.20966 | +0.01622 |
| Poisson bivariada | 2325 | 1.00664 | 0.60145 | 0.20596 | +0.00000 |
| Gamma global | 2325 | 1.00643 | 0.60139 | 0.20592 | -0.00021 |
| Gamma por liga | 2325 | 1.00785 | 0.60235 | 0.20639 | +0.00121 |
| Entrada na liga | 2325 | 1.01053 | 0.60387 | 0.20650 | +0.00389 |
| Elo 40/90 | 2325 | 1.01350 | 0.60639 | 0.20834 | +0.00686 |

## Previsões prospectivas

- 24h · 15 partidas registradas e 15 conferidas.
- 1h · 13 partidas registradas e 13 conferidas.
- early · 117 partidas registradas e 49 conferidas.
