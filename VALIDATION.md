# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-21T09:05:46.921774+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2813 | 44.72% | 0.64693 | 1.07016 |
| Todas | Elo | 2813 | 51.08% | 0.60662 | 1.01443 |
| Todas | Logística | 2813 | 50.87% | 0.59949 | 1.00464 |
| Todas | Poisson | 2813 | 51.01% | 0.59894 | 1.00309 |
| Todas | Dixon-Coles | 2813 | 51.01% | 0.59896 | 1.00304 |
| Premier League | Frequência | 530 | 42.45% | 0.65714 | 1.08537 |
| Premier League | Elo | 530 | 47.92% | 0.62624 | 1.04136 |
| Premier League | Logística | 530 | 46.60% | 0.62527 | 1.03827 |
| Premier League | Poisson | 530 | 46.42% | 0.62135 | 1.03430 |
| Premier League | Dixon-Coles | 530 | 46.60% | 0.62059 | 1.03270 |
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
| 16.25% | 15.51% | 922 |
| 25.21% | 25.68% | 3516 |
| 34.52% | 32.52% | 1525 |
| 44.74% | 45.41% | 1090 |
| 54.26% | 53.75% | 720 |
| 64.20% | 68.04% | 363 |
| 74.21% | 81.36% | 118 |
| 83.88% | 78.72% | 47 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 910 placares até 2026-12-19. 0 jogos sem hora no arquivo e 1 sem placar há mais de dois dias em todas as temporadas.
- La Liga — 931 placares até 2026-12-20. 188 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Bundesliga — 738 placares até 2026-12-20. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Serie A — 920 placares até 2026-12-20. 210 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série A — 760 placares até 2026-12-02. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série B — 760 placares até 2026-11-14. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.

O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.

## Candidatos em paralelo

Amostra comum após aquecimento. Nenhum candidato altera as probabilidades de produção.

| Modelo | N | Log Loss | Brier | RPS | Δ Log Loss |
|---|---:|---:|---:|---:|---:|
| Frequência | 2307 | 1.07084 | 0.64728 | 0.22819 | +0.06399 |
| Elo | 2307 | 1.01746 | 0.60888 | 0.20946 | +0.01061 |
| Logística | 2307 | 1.00947 | 0.60292 | 0.20649 | +0.00263 |
| Poisson | 2307 | 1.00685 | 0.60158 | 0.20612 | +0.00000 |
| Dixon-Coles | 2307 | 1.00674 | 0.60160 | 0.20615 | -0.00011 |
| Histórico curto | 2307 | 1.00464 | 0.60033 | 0.20545 | -0.00220 |
| Mando por liga | 2307 | 1.01047 | 0.60417 | 0.20708 | +0.00362 |
| Platt | 2307 | 1.00749 | 0.60238 | 0.20644 | +0.00065 |
| Ensemble | 2307 | 1.00598 | 0.60110 | 0.20589 | -0.00087 |
| Gradient Boosting | 2307 | 1.02336 | 0.61087 | 0.20980 | +0.01651 |
| Poisson bivariada | 2307 | 1.00686 | 0.60161 | 0.20611 | +0.00001 |
| Gamma global | 2307 | 1.00668 | 0.60157 | 0.20607 | -0.00017 |
| Gamma por liga | 2307 | 1.00811 | 0.60254 | 0.20655 | +0.00127 |
| Entrada na liga | 2307 | 1.01102 | 0.60418 | 0.20669 | +0.00417 |
| Elo 40/90 | 2307 | 1.01376 | 0.60652 | 0.20845 | +0.00691 |

## Previsões prospectivas

- 24h · 13 partidas registradas e 12 conferidas.
- 1h · 7 partidas registradas e 7 conferidas.
- early · 78 partidas registradas e 29 conferidas.
