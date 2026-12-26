# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-26T18:13:46.747625+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2824 | 44.83% | 0.64667 | 1.06978 |
| Todas | Elo | 2824 | 51.13% | 0.60617 | 1.01377 |
| Todas | Logística | 2824 | 50.96% | 0.59895 | 1.00384 |
| Todas | Poisson | 2824 | 51.10% | 0.59849 | 1.00243 |
| Todas | Dixon-Coles | 2824 | 51.10% | 0.59852 | 1.00239 |
| Premier League | Frequência | 540 | 42.96% | 0.65594 | 1.08367 |
| Premier League | Elo | 540 | 48.33% | 0.62338 | 1.03729 |
| Premier League | Logística | 540 | 47.04% | 0.62217 | 1.03378 |
| Premier League | Poisson | 540 | 46.85% | 0.61867 | 1.03046 |
| Premier League | Dixon-Coles | 540 | 47.04% | 0.61798 | 1.02889 |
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
| 25.21% | 25.62% | 3528 |
| 34.52% | 32.57% | 1529 |
| 44.74% | 45.48% | 1095 |
| 54.27% | 53.88% | 722 |
| 64.21% | 67.95% | 365 |
| 74.20% | 81.51% | 119 |
| 83.88% | 78.72% | 47 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 920 placares até 2026-12-21. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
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
| Frequência | 2318 | 1.07038 | 0.64695 | 0.22812 | +0.06435 |
| Elo | 2318 | 1.01664 | 0.60832 | 0.20926 | +0.01061 |
| Logística | 2318 | 1.00848 | 0.60224 | 0.20623 | +0.00244 |
| Poisson | 2318 | 1.00603 | 0.60102 | 0.20592 | +0.00000 |
| Dixon-Coles | 2318 | 1.00593 | 0.60105 | 0.20596 | -0.00011 |
| Histórico curto | 2318 | 1.00368 | 0.59968 | 0.20523 | -0.00235 |
| Mando por liga | 2318 | 1.00956 | 0.60356 | 0.20685 | +0.00353 |
| Platt | 2318 | 1.00657 | 0.60176 | 0.20621 | +0.00054 |
| Ensemble | 2318 | 1.00509 | 0.60049 | 0.20567 | -0.00094 |
| Gradient Boosting | 2318 | 1.02227 | 0.61016 | 0.20952 | +0.01624 |
| Poisson bivariada | 2318 | 1.00604 | 0.60105 | 0.20591 | +0.00001 |
| Gamma global | 2318 | 1.00580 | 0.60096 | 0.20586 | -0.00023 |
| Gamma por liga | 2318 | 1.00721 | 0.60192 | 0.20632 | +0.00117 |
| Entrada na liga | 2318 | 1.01022 | 0.60365 | 0.20649 | +0.00419 |
| Elo 40/90 | 2318 | 1.01282 | 0.60591 | 0.20822 | +0.00679 |

## Previsões prospectivas

- 24h · 15 partidas registradas e 13 conferidas.
- 1h · 12 partidas registradas e 11 conferidas.
- early · 110 partidas registradas e 44 conferidas.
