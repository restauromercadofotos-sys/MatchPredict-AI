# Validação retrospectiva · v1.0

Coleta mais recente em UTC — 2026-12-14T23:40:16.931690+00:00

Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.

| Liga | Modelo | N | Acurácia | Brier | Log Loss |
|---|---|---:|---:|---:|---:|
| Todas | Frequência | 2781 | 44.73% | 0.64723 | 1.07066 |
| Todas | Elo | 2781 | 50.95% | 0.60707 | 1.01492 |
| Todas | Logística | 2781 | 50.52% | 0.60024 | 1.00553 |
| Todas | Poisson | 2781 | 50.85% | 0.59961 | 1.00394 |
| Todas | Dixon-Coles | 2781 | 50.88% | 0.59964 | 1.00391 |
| Premier League | Frequência | 529 | 42.53% | 0.65706 | 1.08528 |
| Premier League | Elo | 529 | 48.02% | 0.62590 | 1.04089 |
| Premier League | Logística | 529 | 46.69% | 0.62494 | 1.03781 |
| Premier League | Poisson | 529 | 46.50% | 0.62091 | 1.03372 |
| Premier League | Dixon-Coles | 529 | 46.69% | 0.62013 | 1.03207 |
| La Liga | Frequência | 541 | 46.58% | 0.64058 | 1.06115 |
| La Liga | Elo | 541 | 51.94% | 0.59335 | 0.99844 |
| La Liga | Logística | 541 | 52.87% | 0.57921 | 0.97980 |
| La Liga | Poisson | 541 | 52.87% | 0.57977 | 0.97709 |
| La Liga | Dixon-Coles | 541 | 52.87% | 0.57992 | 0.97754 |
| Bundesliga | Frequência | 423 | 45.15% | 0.64697 | 1.06897 |
| Bundesliga | Elo | 423 | 52.01% | 0.59158 | 0.99307 |
| Bundesliga | Logística | 423 | 52.48% | 0.58975 | 0.99097 |
| Bundesliga | Poisson | 423 | 52.72% | 0.59256 | 0.99572 |
| Bundesliga | Dixon-Coles | 423 | 52.72% | 0.59276 | 0.99549 |
| Serie A | Frequência | 528 | 41.48% | 0.65427 | 1.07991 |
| Serie A | Elo | 528 | 53.60% | 0.59421 | 0.99620 |
| Serie A | Logística | 528 | 53.41% | 0.58082 | 0.98152 |
| Serie A | Poisson | 528 | 53.41% | 0.57963 | 0.97642 |
| Serie A | Dixon-Coles | 528 | 53.60% | 0.57962 | 0.97646 |
| Brasileirão Série A | Frequência | 380 | 48.68% | 0.63223 | 1.04985 |
| Brasileirão Série A | Elo | 380 | 51.84% | 0.61446 | 1.02383 |
| Brasileirão Série A | Logística | 380 | 51.05% | 0.60529 | 1.00677 |
| Brasileirão Série A | Poisson | 380 | 52.37% | 0.60623 | 1.01037 |
| Brasileirão Série A | Dixon-Coles | 380 | 52.37% | 0.60689 | 1.01153 |
| Brasileirão Série B | Frequência | 380 | 45.26% | 0.64851 | 1.07366 |
| Brasileirão Série B | Elo | 380 | 47.89% | 0.62812 | 1.04367 |
| Brasileirão Série B | Logística | 380 | 45.79% | 0.62943 | 1.04558 |
| Brasileirão Série B | Poisson | 380 | 46.84% | 0.62723 | 1.04171 |
| Brasileirão Série B | Dixon-Coles | 380 | 46.58% | 0.62740 | 1.04216 |

## Calibração de Poisson

Cada partida contribui com três previsões binárias, agrupadas por décimo.

| Estimada | Observada | N |
|---:|---:|---:|
| 7.46% | 6.02% | 133 |
| 16.23% | 15.67% | 919 |
| 25.20% | 25.59% | 3474 |
| 34.51% | 32.89% | 1499 |
| 44.71% | 45.07% | 1074 |
| 54.29% | 53.48% | 718 |
| 64.32% | 68.22% | 365 |
| 74.38% | 82.46% | 114 |
| 83.82% | 77.78% | 45 |
| 91.65% | 50.00% | 2 |

## Cobertura

- Premier League — 909 placares até 2026-12-13. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias no ano corrente.
- La Liga — 921 placares até 2026-12-13. 198 jogos sem hora no arquivo e 0 sem placar há mais de dois dias no ano corrente.
- Bundesliga — 729 placares até 2026-12-13. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias no ano corrente.
- Serie A — 898 placares até 2026-12-13. 220 jogos sem hora no arquivo e 0 sem placar há mais de dois dias no ano corrente.
- Brasileirão Série A — 760 placares até 2026-12-02. 0 jogos sem hora no arquivo e 0 sem placar há mais de dois dias no ano corrente.
- Brasileirão Série B — 758 placares até 2026-11-14. 2 jogos sem hora no arquivo e 0 sem placar há mais de dois dias no ano corrente.

O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.
