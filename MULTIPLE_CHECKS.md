# Diagnóstico das múltiplas

Em **Estratégias**, escolha a amostra e depois a quantidade de jogos na seção “As chances das múltiplas se confirmam?”. O cálculo usa os líderes por dia, estratégia e tamanho do laboratório. Conta uma vez cada conjunto idêntico de partidas e resultados dentro da mesma data. A leitura das previsões anteriores ao início usa somente os registros já conferidos do diário encadeado. O diagnóstico não escreve nesse diário e não altera a seleção principal.

## Calibração

Para cada tamanho, a diferença é a taxa de acerto menos a média das probabilidades publicadas. Um resultado de +3 pontos percentuais indica que a frequência de acerto superou a média prevista em três pontos. No ECE, agrupam-se as previsões em décimos e calcula-se a média dos desvios absolutos entre frequência e previsão, ponderada pelo número de combinações em cada faixa. Brier binário e Log Loss estão disponíveis no JSON. Compare sempre o mesmo tamanho e períodos equivalentes. Eventos extremamente raros tendem a ter Brier baixo mesmo com pouca informação.

O intervalo percentil de 95% para a diferença usa 2.000 reamostragens com reposição das datas de São Paulo. As combinações de uma mesma data ficam juntas. A cada sorteio divide-se a soma dos resíduos pelo número de combinações sorteadas. Isso mantém a ponderação por combinação. O intervalo fica oculto com menos de 30 datas, percentis iguais ou menos de cinco acertos ou cinco erros. Essas regras de supressão são salvaguardas descritivas. Não garantem a cobertura nominal. Datas consecutivas podem estar relacionadas e os blocos não capturam toda a dependência entre temporadas e equipes.

A divergência entre modelos usa a amplitude das probabilidades conjuntas para as mesmas seleções, com pelo menos dois modelos elegíveis. Exclui frequência histórica e preços de mercado. É um indicador parcial de sensibilidade à especificação dos modelos. O intervalo de Monte Carlo do ranking mede somente o ruído amostral dos sorteios com probabilidades fixas. Nenhuma dessas duas medidas quantifica completamente a incerteza dos parâmetros.

## Dependência e redundância

Em jogos retrospectivos da mesma data sem equipes em comum, o resultado mais provável gera um resíduo binário, acerto menos probabilidade. Toma-se a média dos produtos dos resíduos dos pares, separando campeonatos iguais e diferentes. O mesmo bootstrap por data produz limites exploratórios. Uma associação pode resultar de erro sistemático de calibração ou de dependência. Um valor perto de zero também pode esconder efeitos opostos entre ligas. Essa medida não substitui testes de correlação condicionais. O motor preserva a hipótese de independência.

As estratégias A e D podem compartilhar o mesmo líder. Para um conjunto fixo, maximizar o produto sem restrições sobre os resultados equivale a escolher o favorito de cada partida. O painel conta a igualdade exata das seleções nos dias em que ambas estão disponíveis.

## Regra adaptativa em paralelo

No retrospecto, cada tamanho tem seu próprio histórico. Para decidir no dia D entram somente datas até D−3, permitindo duas datas completas de atraso. Isso não comprova o instante em que cada resultado ficou disponível. O teste replica a regra de superar A em dois blocos sucessivos de 40 datas comparáveis. Exclui D como sinal duplicado e I para impedir autorreferência. Se não há escolha elegível ou a estratégia não oferece candidato no dia, vale A. O resultado comparado é a diferença de acertos nas mesmas datas após aquecimento. As estratégias selecionam eventos distintos, por isso não se promove um método comparando Log Loss em seleções de dificuldades diferentes.

O JSON em `multipleChecks` separa `backtest`, `live` e `dependence`. Execute `python -m unittest test_multiple_checks test_journal` para conferir agrupamento, duplicatas, ordem temporal, sobreposição e leitura sem gravação.
