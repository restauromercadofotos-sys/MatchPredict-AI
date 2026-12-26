# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-26T06:08:00.503523+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2823 | 44.85% | 0.64665 | 1.06976 |
| Todas | Elo | 2823 | 51.15% | 0.60616 | 1.01377 |
| Todas | Logística | 2823 | 50.97% | 0.59891 | 1.00378 |
| Todas | Poisson | 2823 | 51.12% | 0.59845 | 1.00238 |
| Todas | Dixon-Coles | 2823 | 51.12% | 0.59847 | 1.00233 |
| Premier League | Frequência | 539 | 43.04% | 0.65586 | 1.08357 |
| Premier League | Elo | 539 | 48.42% | 0.62339 | 1.03732 |
| Premier League | Logística | 539 | 47.12% | 0.62200 | 1.03353 |
| Premier League | Poisson | 539 | 46.94% | 0.61846 | 1.03022 |
| Premier League | Dixon-Coles | 539 | 47.12% | 0.61776 | 1.02862 |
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
| 25.21% | 25.63% | 3527 |
| 34.52% | 32.53% | 1528 |
| 44.74% | 45.52% | 1094 |
| 54.27% | 53.88% | 722 |
| 64.21% | 67.95% | 365 |
| 74.20% | 81.51% | 119 |
| 83.88% | 78.72% | 47 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 919 placares até 2026-12-20. 0 jogos sem hora no arquivo e 1 sem placar há mais de dois dias em todas as temporadas.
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
| Frequência | 2317 | 1.07035 | 0.64693 | 0.22808 | +0.06439 |
| Elo | 2317 | 1.01664 | 0.60831 | 0.20923 | +0.01067 |
| Logística | 2317 | 1.00841 | 0.60219 | 0.20619 | +0.00244 |
| Poisson | 2317 | 1.00597 | 0.60097 | 0.20586 | +0.00000 |
| Dixon-Coles | 2317 | 1.00585 | 0.60099 | 0.20590 | -0.00011 |
| Histórico curto | 2317 | 1.00361 | 0.59962 | 0.20517 | -0.00235 |
| Mando por liga | 2317 | 1.00944 | 0.60347 | 0.20678 | +0.00348 |
| Platt | 2317 | 1.00647 | 0.60168 | 0.20614 | +0.00050 |
| Ensemble | 2317 | 1.00502 | 0.60045 | 0.20562 | -0.00094 |
| Gradient Boosting | 2317 | 1.02223 | 0.61012 | 0.20948 | +0.01627 |
| Poisson bivariada | 2317 | 1.00597 | 0.60099 | 0.20585 | +0.00000 |
| Gamma global | 2317 | 1.00571 | 0.60089 | 0.20579 | -0.00025 |
| Gamma por liga | 2317 | 1.00710 | 0.60183 | 0.20625 | +0.00114 |
| Entrada na liga | 2317 | 1.01015 | 0.60360 | 0.20643 | +0.00419 |
| Elo 40/90 | 2317 | 1.01281 | 0.60590 | 0.20820 | +0.00684 |

## Previsões prospectivas

- 24h · 13 partidas registradas e 13 conferidas.
- 1h · 7 partidas registradas e 7 conferidas.
- early · 100 partidas registradas e 38 conferidas.
