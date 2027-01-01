# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2027-01-01T23:50:29.590256+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2844 | 44.62% | 0.64716 | 1.07048 |
| Todas | Elo | 2844 | 51.09% | 0.60653 | 1.01425 |
| Todas | Logística | 2844 | 50.95% | 0.59909 | 1.00394 |
| Todas | Poisson | 2844 | 51.05% | 0.59870 | 1.00274 |
| Todas | Dixon-Coles | 2844 | 51.09% | 0.59869 | 1.00261 |
| Premier League | Frequência | 560 | 41.96% | 0.65811 | 1.08671 |
| Premier League | Elo | 560 | 48.21% | 0.62459 | 1.03889 |
| Premier League | Logística | 560 | 47.14% | 0.62203 | 1.03320 |
| Premier League | Poisson | 560 | 46.79% | 0.61902 | 1.03099 |
| Premier League | Dixon-Coles | 560 | 47.14% | 0.61815 | 1.02907 |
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
| 16.25% | 15.47% | 931 |
| 25.21% | 25.64% | 3557 |
| 34.51% | 32.49% | 1539 |
| 44.74% | 45.58% | 1108 |
| 54.28% | 53.92% | 727 |
| 64.20% | 67.76% | 366 |
| 74.20% | 81.51% | 119 |
| 83.88% | 78.72% | 47 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 940 placares até 2026-12-30. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- La Liga — 932 placares até 2026-12-21. 178 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Bundesliga — 738 placares até 2026-12-20. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Serie A — 920 placares até 2026-12-20. 190 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série A — 760 placares até 2026-12-02. 190 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série B — 760 placares até 2026-11-14. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.

O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.

## Candidatos em paralelo

Amostra comum após aquecimento. Nenhum candidato altera as probabilidades de produção.

| Modelo | N | Log Loss | Brier | RPS | Δ Log Loss |
|---|---:|---:|---:|---:|---:|
| Frequência | 2338 | 1.07123 | 0.64755 | 0.22822 | +0.06486 |
| Elo | 2338 | 1.01720 | 0.60874 | 0.20927 | +0.01083 |
| Logística | 2338 | 1.00856 | 0.60238 | 0.20610 | +0.00219 |
| Poisson | 2338 | 1.00637 | 0.60126 | 0.20581 | +0.00000 |
| Dixon-Coles | 2338 | 1.00617 | 0.60123 | 0.20584 | -0.00020 |
| Histórico curto | 2338 | 1.00406 | 0.59995 | 0.20514 | -0.00230 |
| Mando por liga | 2338 | 1.00992 | 0.60382 | 0.20679 | +0.00355 |
| Platt | 2338 | 1.00690 | 0.60200 | 0.20612 | +0.00053 |
| Ensemble | 2338 | 1.00534 | 0.60070 | 0.20556 | -0.00103 |
| Gradient Boosting | 2338 | 1.02257 | 0.61048 | 0.20951 | +0.01620 |
| Poisson bivariada | 2338 | 1.00635 | 0.60127 | 0.20580 | -0.00002 |
| Gamma global | 2338 | 1.00622 | 0.60125 | 0.20577 | -0.00015 |
| Gamma por liga | 2338 | 1.00769 | 0.60224 | 0.20627 | +0.00132 |
| Entrada na liga | 2338 | 1.01056 | 0.60388 | 0.20641 | +0.00419 |
| Elo 40/90 | 2338 | 1.01353 | 0.60646 | 0.20829 | +0.00716 |

## Previsões prospectivas

- 24h · 26 partidas registradas e 26 conferidas.
- 1h · 15 partidas registradas e 15 conferidas.
- early · 149 partidas registradas e 60 conferidas.
