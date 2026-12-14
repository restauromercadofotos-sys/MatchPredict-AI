# Comparação mensal de modelos candidatos

A função `evaluate_challengers(matches)` produz métricas para o laboratório. Os jogos reais usados aqui vêm exclusivamente da reconstrução histórica. Resultados de previsões prospectivas permanecem separados. A função rejeita duplicatas, probabilidades inválidas e registros com mês de treino igual ou posterior ao mês avaliado.

Cada mês usa todos os meses anteriores, com pelo menos 400 jogos já encerrados e as três classes observadas. O corte é o mesmo para as seis ligas. A amostra de teste fica menor que a avaliação dos modelos básicos porque os primeiros meses servem para o treino dos candidatos. Os três comparados usam exatamente as mesmas partidas de teste.

- **Poisson** usa a probabilidade já gravada no backtest.
- **Gradient Boosting** usa a implementação por histogramas do scikit-learn. As entradas são as probabilidades de vitória da casa e empate de cada um dos cinco modelos básicos. A terceira probabilidade é determinada pelas outras duas. O ajuste usa 40 iterações, taxa de aprendizado 0,05, até cinco folhas por árvore, pelo menos 40 exemplos por folha e regularização L2 de 2. Não há divisão aleatória para parada antecipada.
- **Ensemble** estima pesos não negativos com soma um para frequência, Elo, regressão logística, Poisson e Dixon-Coles. Minimiza a log loss média nas previsões anteriores fora da amostra por SLSQP. Os pesos publicados correspondem ao ajuste para o último mês avaliado. O boosting é um concorrente independente.

Os ajustes são comuns às ligas, com métricas também calculadas separadamente por campeonato. Brier e log loss usam média por jogo. Para aferir estabilidade, a função compara a log loss mensal de cada concorrente com Poisson nos mesmos jogos, dando o mesmo peso a cada mês. Um mês conta como vitória se a diferença for negativa.

## Critério de revisão

O indicador `eligible` exige pelo menos 500 observações e oito meses, melhora de Brier e log loss, vitórias em pelo menos 60% dos meses e limite superior negativo para a diferença média mensal. O limite usa o quantil 97,5% da distribuição t de Student com um grau de liberdade a menos que o número de meses. A referência sempre tem indicador falso.

Esse filtro de engenharia apenas sinaliza candidatos para revisão. A aproximação t assume meses independentes, hipótese frágil com calendários e treinos sobrepostos. O mês corrente pode estar incompleto. As fontes históricas podem incluir correções posteriores. Nenhum resultado promove um modelo automaticamente, comprova ganho futuro ou estima vantagem de mercado.

## Verificação

Execute `python -m unittest test_challenger`. Na fotografia local de 14/12/2026, foram comparados 2.275 jogos em 13 meses. Poisson teve log loss 1,00811, Gradient Boosting 1,02252 e o Ensemble 1,00709. O Ensemble venceu em sete dos 13 meses e não superou o filtro. A execução local levou aproximadamente 0,61 segundo após carregar bibliotecas e dados com uma thread. O processo Python completo teve pico de memória residente de 141 MiB no Linux.
