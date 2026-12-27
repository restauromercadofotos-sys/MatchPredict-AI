# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-27T08:58:57.973848+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2831 | 44.79% | 0.64676 | 1.06990 |
| Todas | Elo | 2831 | 51.11% | 0.60633 | 1.01400 |
| Todas | Logística | 2831 | 50.94% | 0.59917 | 1.00413 |
| Todas | Poisson | 2831 | 51.08% | 0.59870 | 1.00273 |
| Todas | Dixon-Coles | 2831 | 51.08% | 0.59873 | 1.00269 |
| Premier League | Frequência | 547 | 42.78% | 0.65628 | 1.08413 |
| Premier League | Elo | 547 | 48.26% | 0.62403 | 1.03819 |
| Premier League | Logística | 547 | 46.98% | 0.62303 | 1.03488 |
| Premier League | Poisson | 547 | 46.80% | 0.61950 | 1.03165 |
| Premier League | Dixon-Coles | 547 | 46.98% | 0.61882 | 1.03010 |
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
| 25.21% | 25.64% | 3538 |
| 34.52% | 32.53% | 1534 |
| 44.73% | 45.55% | 1100 |
| 54.28% | 53.80% | 723 |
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
| Frequência | 2325 | 1.07053 | 0.64706 | 0.22815 | +0.06414 |
| Elo | 2325 | 1.01692 | 0.60852 | 0.20934 | +0.01053 |
| Logística | 2325 | 1.00881 | 0.60250 | 0.20632 | +0.00243 |
| Poisson | 2325 | 1.00639 | 0.60127 | 0.20600 | +0.00000 |
| Dixon-Coles | 2325 | 1.00628 | 0.60129 | 0.20604 | -0.00011 |
| Histórico curto | 2325 | 1.00402 | 0.59993 | 0.20532 | -0.00236 |
| Mando por liga | 2325 | 1.00992 | 0.60380 | 0.20694 | +0.00353 |
| Platt | 2325 | 1.00692 | 0.60200 | 0.20629 | +0.00053 |
| Ensemble | 2325 | 1.00543 | 0.60075 | 0.20575 | -0.00095 |
| Gradient Boosting | 2325 | 1.02262 | 0.61043 | 0.20963 | +0.01624 |
| Poisson bivariada | 2325 | 1.00640 | 0.60130 | 0.20599 | +0.00001 |
| Gamma global | 2325 | 1.00616 | 0.60121 | 0.20594 | -0.00023 |
| Gamma por liga | 2325 | 1.00757 | 0.60216 | 0.20640 | +0.00118 |
| Entrada na liga | 2325 | 1.01028 | 0.60370 | 0.20653 | +0.00390 |
| Elo 40/90 | 2325 | 1.01322 | 0.60620 | 0.20835 | +0.00684 |

## Previsões prospectivas

- 24h · 15 partidas registradas e 13 conferidas.
- 1h · 12 partidas registradas e 12 conferidas.
- early · 111 partidas registradas e 46 conferidas.
