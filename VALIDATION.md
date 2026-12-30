# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-30T16:16:35.045563+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2837 | 44.70% | 0.64705 | 1.07034 |
| Todas | Elo | 2837 | 51.04% | 0.60672 | 1.01453 |
| Todas | Logística | 2837 | 50.86% | 0.59954 | 1.00456 |
| Todas | Poisson | 2837 | 50.97% | 0.59910 | 1.00328 |
| Todas | Dixon-Coles | 2837 | 51.00% | 0.59908 | 1.00315 |
| Premier League | Frequência | 553 | 42.31% | 0.65768 | 1.08621 |
| Premier League | Elo | 553 | 47.92% | 0.62582 | 1.04062 |
| Premier League | Logística | 553 | 46.65% | 0.62462 | 1.03678 |
| Premier League | Poisson | 553 | 46.29% | 0.62132 | 1.03414 |
| Premier League | Dixon-Coles | 553 | 46.65% | 0.62040 | 1.03218 |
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
| 16.25% | 15.48% | 930 |
| 25.21% | 25.70% | 3545 |
| 34.51% | 32.51% | 1538 |
| 44.74% | 45.52% | 1105 |
| 54.28% | 53.67% | 723 |
| 64.20% | 67.76% | 366 |
| 74.20% | 81.51% | 119 |
| 83.88% | 78.72% | 47 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 933 placares até 2026-12-29. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- La Liga — 932 placares até 2026-12-21. 178 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Bundesliga — 738 placares até 2026-12-20. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Serie A — 920 placares até 2026-12-20. 190 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série A — 760 placares até 2026-12-02. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série B — 760 placares até 2026-11-14. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.

O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.

## Candidatos em paralelo

Amostra comum após aquecimento. Nenhum candidato altera as probabilidades de produção.

| Modelo | N | Log Loss | Brier | RPS | Δ Log Loss |
|---|---:|---:|---:|---:|---:|
| Frequência | 2331 | 1.07106 | 0.64741 | 0.22807 | +0.06402 |
| Elo | 2331 | 1.01755 | 0.60898 | 0.20931 | +0.01050 |
| Logística | 2331 | 1.00933 | 0.60293 | 0.20629 | +0.00229 |
| Poisson | 2331 | 1.00704 | 0.60175 | 0.20597 | +0.00000 |
| Dixon-Coles | 2331 | 1.00683 | 0.60171 | 0.20599 | -0.00021 |
| Histórico curto | 2331 | 1.00470 | 0.60041 | 0.20528 | -0.00235 |
| Mando por liga | 2331 | 1.01045 | 0.60420 | 0.20689 | +0.00340 |
| Platt | 2331 | 1.00754 | 0.60247 | 0.20626 | +0.00050 |
| Ensemble | 2331 | 1.00603 | 0.60121 | 0.20572 | -0.00101 |
| Gradient Boosting | 2331 | 1.02315 | 0.61088 | 0.20963 | +0.01610 |
| Poisson bivariada | 2331 | 1.00703 | 0.60176 | 0.20595 | -0.00001 |
| Gamma global | 2331 | 1.00685 | 0.60171 | 0.20591 | -0.00019 |
| Gamma por liga | 2331 | 1.00825 | 0.60265 | 0.20638 | +0.00121 |
| Entrada na liga | 2331 | 1.01112 | 0.60429 | 0.20653 | +0.00407 |
| Elo 40/90 | 2331 | 1.01395 | 0.60675 | 0.20836 | +0.00690 |

## Previsões prospectivas

- 24h · 25 partidas registradas e 18 conferidas.
- 1h · 14 partidas registradas e 14 conferidas.
- early · 142 partidas registradas e 52 conferidas.
