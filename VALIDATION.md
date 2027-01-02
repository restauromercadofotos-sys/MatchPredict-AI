# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2027-01-02T14:39:17.538808+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2845 | 44.64% | 0.64711 | 1.07041 |
| Todas | Elo | 2845 | 51.11% | 0.60644 | 1.01413 |
| Todas | Logística | 2845 | 50.97% | 0.59900 | 1.00381 |
| Todas | Poisson | 2845 | 51.07% | 0.59862 | 1.00263 |
| Todas | Dixon-Coles | 2845 | 51.11% | 0.59862 | 1.00251 |
| Premier League | Frequência | 561 | 42.07% | 0.65786 | 1.08635 |
| Premier League | Elo | 561 | 48.31% | 0.62413 | 1.03824 |
| Premier League | Logística | 561 | 47.24% | 0.62154 | 1.03252 |
| Premier League | Poisson | 561 | 46.88% | 0.61858 | 1.03038 |
| Premier League | Dixon-Coles | 561 | 47.24% | 0.61777 | 1.02853 |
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
| 25.21% | 25.63% | 3559 |
| 34.51% | 32.49% | 1539 |
| 44.74% | 45.58% | 1108 |
| 54.27% | 53.98% | 728 |
| 64.20% | 67.76% | 366 |
| 74.20% | 81.51% | 119 |
| 83.88% | 78.72% | 47 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 941 placares até 2027-01-01. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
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
| Frequência | 2339 | 1.07114 | 0.64749 | 0.22822 | +0.06491 |
| Elo | 2339 | 1.01706 | 0.60863 | 0.20925 | +0.01082 |
| Logística | 2339 | 1.00840 | 0.60227 | 0.20607 | +0.00217 |
| Poisson | 2339 | 1.00623 | 0.60116 | 0.20579 | +0.00000 |
| Dixon-Coles | 2339 | 1.00605 | 0.60115 | 0.20581 | -0.00019 |
| Histórico curto | 2339 | 1.00393 | 0.59986 | 0.20512 | -0.00230 |
| Mando por liga | 2339 | 1.00978 | 0.60373 | 0.20676 | +0.00355 |
| Platt | 2339 | 1.00675 | 0.60189 | 0.20609 | +0.00052 |
| Ensemble | 2339 | 1.00520 | 0.60060 | 0.20553 | -0.00104 |
| Gradient Boosting | 2339 | 1.02244 | 0.61038 | 0.20948 | +0.01620 |
| Poisson bivariada | 2339 | 1.00622 | 0.60117 | 0.20577 | -0.00002 |
| Gamma global | 2339 | 1.00607 | 0.60114 | 0.20575 | -0.00016 |
| Gamma por liga | 2339 | 1.00754 | 0.60214 | 0.20624 | +0.00130 |
| Entrada na liga | 2339 | 1.01042 | 0.60379 | 0.20639 | +0.00419 |
| Elo 40/90 | 2339 | 1.01331 | 0.60630 | 0.20824 | +0.00708 |

## Previsões prospectivas

- 24h · 28 partidas registradas e 26 conferidas.
- 1h · 18 partidas registradas e 15 conferidas.
- early · 156 partidas registradas e 60 conferidas.
