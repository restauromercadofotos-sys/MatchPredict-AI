# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-21T02:17:44.481686+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2800 | 44.71% | 0.64710 | 1.07042 |
| Todas | Elo | 2800 | 50.96% | 0.60695 | 1.01489 |
| Todas | Logística | 2800 | 50.75% | 0.59984 | 1.00513 |
| Todas | Poisson | 2800 | 50.89% | 0.59927 | 1.00355 |
| Todas | Dixon-Coles | 2800 | 50.89% | 0.59928 | 1.00349 |
| Premier League | Frequência | 530 | 42.45% | 0.65714 | 1.08537 |
| Premier League | Elo | 530 | 47.92% | 0.62624 | 1.04136 |
| Premier League | Logística | 530 | 46.60% | 0.62527 | 1.03827 |
| Premier League | Poisson | 530 | 46.42% | 0.62135 | 1.03430 |
| Premier League | Dixon-Coles | 530 | 46.60% | 0.62059 | 1.03270 |
| La Liga | Frequência | 546 | 46.52% | 0.64074 | 1.06134 |
| La Liga | Elo | 546 | 52.01% | 0.59296 | 0.99788 |
| La Liga | Logística | 546 | 52.93% | 0.57829 | 0.97840 |
| La Liga | Poisson | 546 | 52.93% | 0.57856 | 0.97532 |
| La Liga | Dixon-Coles | 546 | 52.93% | 0.57870 | 0.97577 |
| Bundesliga | Frequência | 429 | 45.45% | 0.64662 | 1.06860 |
| Bundesliga | Elo | 429 | 52.21% | 0.59085 | 0.99210 |
| Bundesliga | Logística | 429 | 52.45% | 0.58914 | 0.99002 |
| Bundesliga | Poisson | 429 | 52.91% | 0.59148 | 0.99415 |
| Bundesliga | Dixon-Coles | 429 | 52.91% | 0.59159 | 0.99376 |
| Serie A | Frequência | 535 | 41.31% | 0.65370 | 1.07885 |
| Serie A | Elo | 535 | 53.46% | 0.59477 | 0.99766 |
| Serie A | Logística | 535 | 54.39% | 0.58066 | 0.98220 |
| Serie A | Poisson | 535 | 53.46% | 0.58003 | 0.97757 |
| Serie A | Dixon-Coles | 535 | 53.27% | 0.58001 | 0.97757 |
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
| 16.25% | 15.54% | 920 |
| 25.21% | 25.74% | 3501 |
| 34.52% | 32.54% | 1512 |
| 44.75% | 45.24% | 1083 |
| 54.26% | 53.75% | 720 |
| 64.21% | 67.87% | 361 |
| 74.21% | 81.36% | 118 |
| 83.88% | 78.72% | 47 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 910 placares até 2026-12-19. 0 jogos sem hora no arquivo e 1 sem placar há mais de dois dias em todas as temporadas.
- La Liga — 926 placares até 2026-12-19. 188 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Bundesliga — 735 placares até 2026-12-19. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Serie A — 915 placares até 2026-12-19. 210 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série A — 760 placares até 2026-12-02. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.
- Brasileirão Série B — 760 placares até 2026-11-14. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias em todas as temporadas.

O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.

## Candidatos em paralelo

Amostra comum após aquecimento. Nenhum candidato altera as probabilidades de produção.

| Modelo | N | Log Loss | Brier | RPS | Δ Log Loss |
|---|---:|---:|---:|---:|---:|
| Frequência | 2294 | 1.07117 | 0.64748 | 0.22804 | +0.06374 |
| Elo | 2294 | 1.01804 | 0.60930 | 0.20941 | +0.01061 |
| Logística | 2294 | 1.01009 | 0.60336 | 0.20648 | +0.00266 |
| Poisson | 2294 | 1.00743 | 0.60200 | 0.20608 | +0.00000 |
| Dixon-Coles | 2294 | 1.00730 | 0.60200 | 0.20611 | -0.00013 |
| Histórico curto | 2294 | 1.00534 | 0.60082 | 0.20546 | -0.00209 |
| Mando por liga | 2294 | 1.01109 | 0.60461 | 0.20706 | +0.00366 |
| Platt | 2294 | 1.00808 | 0.60280 | 0.20641 | +0.00064 |
| Ensemble | 2294 | 1.00658 | 0.60153 | 0.20587 | -0.00085 |
| Gradient Boosting | 2294 | 1.02428 | 0.61152 | 0.20986 | +0.01685 |
| Poisson bivariada | 2294 | 1.00743 | 0.60201 | 0.20607 | -0.00000 |
| Gamma global | 2294 | 1.00729 | 0.60199 | 0.20604 | -0.00015 |
| Gamma por liga | 2294 | 1.00878 | 0.60300 | 0.20653 | +0.00135 |
| Entrada na liga | 2294 | 1.01137 | 0.60442 | 0.20657 | +0.00394 |
| Elo 40/90 | 2294 | 1.01443 | 0.60703 | 0.20846 | +0.00700 |

## Previsões prospectivas

- 24h · 13 partidas registradas e 12 conferidas.
- 1h · 7 partidas registradas e 7 conferidas.
- early · 78 partidas registradas e 29 conferidas.
