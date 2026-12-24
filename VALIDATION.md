# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-24T03:26:05.553439+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2822 | 44.83% | 0.64672 | 1.06986 |
| Todas | Elo | 2822 | 51.17% | 0.60614 | 1.01374 |
| Todas | Logística | 2822 | 50.96% | 0.59895 | 1.00384 |
| Todas | Poisson | 2822 | 51.10% | 0.59846 | 1.00241 |
| Todas | Dixon-Coles | 2822 | 51.10% | 0.59849 | 1.00236 |
| Premier League | Frequência | 539 | 43.04% | 0.65586 | 1.08357 |
| Premier League | Elo | 539 | 48.42% | 0.62339 | 1.03732 |
| Premier League | Logística | 539 | 47.12% | 0.62200 | 1.03353 |
| Premier League | Poisson | 539 | 46.94% | 0.61846 | 1.03022 |
| Premier League | Dixon-Coles | 539 | 47.12% | 0.61776 | 1.02862 |
| La Liga | Frequência | 551 | 46.64% | 0.64014 | 1.06044 |
| La Liga | Elo | 551 | 52.45% | 0.59115 | 0.99533 |
| La Liga | Logística | 551 | 53.36% | 0.57619 | 0.97543 |
| La Liga | Poisson | 551 | 53.36% | 0.57673 | 0.97276 |
| La Liga | Dixon-Coles | 551 | 53.36% | 0.57687 | 0.97321 |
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
| 25.21% | 25.64% | 3526 |
| 34.52% | 32.50% | 1526 |
| 44.74% | 45.52% | 1094 |
| 54.27% | 53.88% | 722 |
| 64.21% | 67.95% | 365 |
| 74.20% | 81.51% | 119 |
| 83.88% | 78.72% | 47 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 919 placares até 2026-12-20. 0 jogos sem hora no arquivo e 1 sem placar há mais de dois dias em todas as temporadas.
- La Liga — 931 placares até 2026-12-20. 188 jogos sem hora no arquivo e 1 sem placar há mais de dois dias em todas as temporadas.
- Bundesliga — 738 placares até 2026-12-20. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Serie A — 920 placares até 2026-12-20. 210 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série A — 760 placares até 2026-12-02. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série B — 760 placares até 2026-11-14. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.

O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.

## Candidatos em paralelo

Amostra comum após aquecimento. Nenhum candidato altera as probabilidades de produção.

| Modelo | N | Log Loss | Brier | RPS | Δ Log Loss |
|---|---:|---:|---:|---:|---:|
| Frequência | 2316 | 1.07048 | 0.64702 | 0.22809 | +0.06448 |
| Elo | 2316 | 1.01661 | 0.60829 | 0.20919 | +0.01061 |
| Logística | 2316 | 1.00848 | 0.60224 | 0.20619 | +0.00248 |
| Poisson | 2316 | 1.00600 | 0.60099 | 0.20585 | +0.00000 |
| Dixon-Coles | 2316 | 1.00589 | 0.60101 | 0.20588 | -0.00011 |
| Histórico curto | 2316 | 1.00365 | 0.59965 | 0.20516 | -0.00235 |
| Mando por liga | 2316 | 1.00951 | 0.60351 | 0.20678 | +0.00350 |
| Platt | 2316 | 1.00652 | 0.60172 | 0.20614 | +0.00052 |
| Ensemble | 2316 | 1.00507 | 0.60048 | 0.20561 | -0.00093 |
| Gradient Boosting | 2316 | 1.02225 | 0.61013 | 0.20947 | +0.01625 |
| Poisson bivariada | 2316 | 1.00600 | 0.60101 | 0.20584 | +0.00000 |
| Gamma global | 2316 | 1.00577 | 0.60093 | 0.20578 | -0.00024 |
| Gamma por liga | 2316 | 1.00715 | 0.60187 | 0.20624 | +0.00115 |
| Entrada na liga | 2316 | 1.01019 | 0.60362 | 0.20641 | +0.00419 |
| Elo 40/90 | 2316 | 1.01275 | 0.60586 | 0.20815 | +0.00675 |

## Previsões prospectivas

- 24h · 13 partidas registradas e 12 conferidas.
- 1h · 7 partidas registradas e 7 conferidas.
- early · 98 partidas registradas e 37 conferidas.
