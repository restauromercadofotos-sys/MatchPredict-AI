# Comparação de modelos em paralelo

O cenário principal usa o Poisson atual. O laboratório lê as previsões e devolve uma estrutura independente. Nenhum resultado deste módulo promove um modelo, altera a probabilidade publicada, entra no cálculo de risco ou substitui o diário. Para reproduzir os testes, execute `python -m unittest test_shadow -v`.

## Corte temporal

A função `shadow.evaluate(matches, now, history)` aceita uma lista com partidas retrospectivas e registros pré-jogo. O argumento opcional `history` é a lista plana de partidas confirmadas, incluindo o aquecimento inicial das ligas. O modelo Elo 40/90 exige esse argumento.

- O treino dos modelos-base no retrospecto deve terminar antes do mês avaliado. Testes usam os mesmos jogos para todos os candidatos. A partir de 400 resultados retrospectivos com as três classes presentes, os modelos de segunda etapa são reajustados com previsões fora da amostra de meses estritamente anteriores.
- Para previsões futuras, apenas o mês fechado anterior e os anteriores a ele entram no ajuste de segunda etapa, conforme o relógio de São Paulo. A base pré-jogo pode incorporar resultados posteriores ao mês fechado, conforme o corte do registro original. Uma partida iniciada, encerrada, obsoleta ou sem registro válido fica fora das novas previsões.
- As estatísticas históricas reconstituídas estão sujeitas a revisões das fontes. As medidas operacionais dependem dos registros prospectivos. Um candidato que compartilha informação com outro não fornece confirmação independente.

## Modelos

- Frequência, Elo, logística, Poisson e Dixon-Coles são lidos sem alteração. O Elo 40/90 é uma variante exploratória de Davidson com K 40 e bônus 90. Atualiza por data dentro de cada liga e ajusta a propensão ao empate até o último dia de treino disponível.
- Histórico curto escolhe a cada mês o menor Log Loss acumulado anterior entre manter Poisson ou usar logística se um dos clubes tiver menos de 5, 10 ou 20 jogos na base do respectivo treino. O limite 0 mantém Poisson. Os empates na escolha privilegiam o primeiro limite em ordem crescente. A lista de limites surgiu na auditoria e precisa de confirmação prospectiva.
- Mando por liga ajusta os logaritmos das probabilidades de referência por interceptos 1X2 globais e desvios por liga. A penalização quadrática de 5 vezes a soma dos quadrados limita correções em amostras pequenas. Platt ajusta uma regressão logística para cada classe sobre o logit e normaliza as três previsões.
- O ensemble usa os cinco modelos-base com pesos não negativos que somam 1, otimizados pelo Log Loss anterior. Gradient Boosting utiliza as probabilidades de mandante e empate desses modelos, que também determinam as chances do visitante. A configuração acompanha `challenger.py`.
- As médias de gols de referência são recuperadas invertendo a distribuição de Skellam com erro absoluto em 1X2 abaixo de 1e-9. Não são xG observados. A Poisson bivariada preserva essas médias marginais e subtrai a contribuição comum para obter a distribuição da diferença. Estima a contribuição pela média dos produtos de resíduos anteriores, truncada entre zero e 95% da menor média.
- Gamma global atualiza fatores multiplicativos dos gols por lado sob prior Gamma de forma e taxa 100. Gamma por liga usa o fator das demais ligas como média de um prior de taxa 100 e o atualiza apenas com os resultados da liga-alvo. Esse compartilhamento parcial é uma aproximação empírica. A intensidade de regularização é uma hipótese experimental.

## Leitura dos resultados

Em `metrics` e `seasonMetrics`, delta é o Log Loss do candidato menos o da referência nos mesmos jogos. Valores negativos indicam redução média do erro. Os limites lo e hi são percentis de 95% de 10 mil reamostragens pareadas de meses inteiros, com reposição e peso por partida. Ficam ausentes com menos de dois meses. wins conta meses em que a diferença média foi negativa. A temporada é o ano de início, com transição em julho para ligas europeias e janeiro para brasileiras.

O Brier soma os erros quadráticos das três classes por partida. O RPS é a média dos erros quadráticos nas duas primeiras probabilidades acumuladas na ordem 1, X, 2. ECE usa dez faixas da probabilidade da classe mais provável e pondera desvios absolutos pela frequência. bias é a frequência observada menos a probabilidade média nas três classes. Em reliability, n, p e y são a quantidade, a previsão média e a frequência observada em cada faixa não vazia de cada classe. Em goals, p e y são as distribuições de gols totais de 0 a 5 e de 6 ou mais, e mae mede o erro absoluto médio da expectativa de gols.

Amostras pequenas, clubes repetidos, meses consecutivos dependentes, seleção exploratória e comparações simultâneas restringem a interpretação dos intervalos. Uma classificação favorável não autoriza promoção. A decisão exige um período futuro reservado, ganho útil em Log Loss e revisão conjunta de Brier, RPS e calibração por liga.

## Entrada na divisão

O candidato Entrada na liga usa o log da previsão Poisson como base. Aprendem-se correções regularizadas para o lado do novo clube, seu lado na liga e seu lado na edição por clube. O ajuste usa somente os meses anteriores. Colunas ainda sem observações recebem coeficiente zero. Sem participante novo a previsão coincide com a referência. A edição anterior deve conter todos os pares ordenados de 18 ou 20 clubes. Ausência de um nome nessa edição inclui clubes retornando à divisão e pode refletir renomeações. O recorte não certifica promoção formal. É possível conferir a diferença por classe, inclusive para visitantes, no filtro do painel.
