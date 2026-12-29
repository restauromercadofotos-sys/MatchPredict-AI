# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-29T18:56:33.790929+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2834 | 44.74% | 0.64691 | 1.07013 |
| Todas | Elo | 2834 | 51.09% | 0.60655 | 1.01428 |
| Todas | Logística | 2834 | 50.92% | 0.59932 | 1.00428 |
| Todas | Poisson | 2834 | 51.02% | 0.59887 | 1.00295 |
| Todas | Dixon-Coles | 2834 | 51.06% | 0.59888 | 1.00286 |
| Premier League | Frequência | 550 | 42.55% | 0.65700 | 1.08519 |
| Premier League | Elo | 550 | 48.18% | 0.62505 | 1.03950 |
| Premier League | Logística | 550 | 46.91% | 0.62364 | 1.03548 |
| Premier League | Poisson | 550 | 46.55% | 0.62025 | 1.03262 |
| Premier League | Dixon-Coles | 550 | 46.91% | 0.61945 | 1.03084 |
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
| 25.21% | 25.67% | 3541 |
| 34.52% | 32.49% | 1536 |
| 44.73% | 45.64% | 1102 |
| 54.28% | 53.67% | 723 |
| 64.20% | 67.76% | 366 |
| 74.20% | 81.51% | 119 |
| 83.88% | 78.72% | 47 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 930 placares até 2026-12-27. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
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
| Frequência | 2328 | 1.07080 | 0.64724 | 0.22811 | +0.06415 |
| Elo | 2328 | 1.01725 | 0.60878 | 0.20933 | +0.01060 |
| Logística | 2328 | 1.00899 | 0.60267 | 0.20628 | +0.00234 |
| Poisson | 2328 | 1.00665 | 0.60147 | 0.20596 | +0.00000 |
| Dixon-Coles | 2328 | 1.00648 | 0.60146 | 0.20599 | -0.00016 |
| Histórico curto | 2328 | 1.00429 | 0.60013 | 0.20528 | -0.00236 |
| Mando por liga | 2328 | 1.01011 | 0.60396 | 0.20689 | +0.00346 |
| Platt | 2328 | 1.00714 | 0.60219 | 0.20625 | +0.00050 |
| Ensemble | 2328 | 1.00566 | 0.60094 | 0.20572 | -0.00099 |
| Gradient Boosting | 2328 | 1.02273 | 0.61058 | 0.20961 | +0.01608 |
| Poisson bivariada | 2328 | 1.00664 | 0.60149 | 0.20595 | -0.00000 |
| Gamma global | 2328 | 1.00644 | 0.60142 | 0.20590 | -0.00021 |
| Gamma por liga | 2328 | 1.00784 | 0.60237 | 0.20637 | +0.00119 |
| Entrada na liga | 2328 | 1.01058 | 0.60393 | 0.20650 | +0.00393 |
| Elo 40/90 | 2328 | 1.01367 | 0.60656 | 0.20839 | +0.00703 |

## Previsões prospectivas

- 24h · 25 partidas registradas e 15 conferidas.
- 1h · 14 partidas registradas e 13 conferidas.
- early · 139 partidas registradas e 49 conferidas.
