# Motor de múltiplas

A função `multiples.analyze(matches, adaptive=None, simulate=True)` recebe uma única data de São Paulo. O chamador controla o corte pré-jogo, a validade das cotações e a disponibilidade de informações na data da previsão. O motor não realiza transações. Está preparado para se abster quando houver menos de dois jogos elegíveis ou quando uma estratégia não conseguir atender seus critérios.

## Como os cenários são encontrados

Cada jogo pode ficar de fora ou assumir um dos resultados 1, X e 2. A busca considera de 2 a 20 partidas, até o total disponível. Com n jogos elegíveis há, antes das restrições de clubes, uma soma de C(n,k) × 3ᵏ possibilidades para esses tamanhos. Esse total teórico é uma string decimal para preservar inteiros grandes. O campo `evaluated` conta cada combinação válida de tamanho 2 a 20 gerada, inclusive as posteriormente descartadas.

Partidas marcadas como defasadas ficam de fora. O algoritmo elimina IDs repetidos, rejeita versões conflitantes e impede jogos do mesmo clube na mesma múltipla por nome normalizado. Depende da padronização anterior dos nomes. Cada nova rodada de programação dinâmica visita os tamanhos em ordem decrescente para impedir a reutilização de uma partida.

Até 65.536 possibilidades, a enumeração é exaustiva. Acima disso, cada camada de tamanho k usa busca em feixe. Quando há mais de 27 candidatos, preserva a união dos nove melhores prefixos por objetivo. Um prefixo de EV negativo ainda pode ser ampliado. A poda pode deixar escapar a melhor solução global. O ranking publica até nove resultados por tamanho e estratégia, unindo cenários iguais e guardando as posições por estratégia em `ranks`. Os filtros sobre esse ranking não refazem a busca.

## Objetivos

| Estratégia | Critério de ordenação e elegibilidade |
|---|---|
| A | Maior probabilidade conjunta. |
| B | Maior EV estritamente positivo. |
| C | Maior probabilidade sob estresse entre os cenários com EV ainda positivo sob estresse. O EV nominal desempata. |
| D | Maior probabilidade entre as seleções compostas só pelos resultados de maior probabilidade individual. Empates de probabilidade são aceitos. |
| E | Maior probabilidade com pelo menos um empate no placar. |
| F | Maior EV positivo com probabilidade superior à implícita sem margem em todas as escolhas. |
| G | Maior proporção de ligas distintas, com desempate por probabilidade. Essa diversidade não assegura independência. |
| H | Maior probabilidade sob estresse entre jogos com pelo menos 20 observações por equipe. O corte indica profundidade amostral e não garante qualidade. |
| I | Replica a ordenação da estratégia indicada pelo histórico disponível no corte. Fica ausente sem escolha válida. |

As posições são globais por estratégia. Para comparar o mesmo tamanho, selecione os cenários desse tamanho e ordene pelo rank escolhido. A tende a priorizar duplas porque multiplicar probabilidades menores que um reduz o produto. Uma lista com alta probabilidade não implica vantagem sobre o mercado.

## Cálculos e limites

- As probabilidades da múltipla pressupõem independência entre partidas. Não há ajuste estimado para fatores compartilhados. A probabilidade P é o produto dos termos individuais. A chance de pelo menos um erro é 1 − P e a odd justa é 1/P.
- Para a mesma casa, a odd composta O é o produto das odds decimais unitárias. O EV teórico por unidade é P × O − 1. Esse produto pode divergir de uma oferta real de múltipla. Se faltar uma cotação, a odd de mercado e o EV ficam nulos. As estratégias B, C e F precisam de cotações completas. A probabilidade implícita sem margem divide o inverso de cada odd pela soma dos três inversos.
- A entropia normalizada média mede dispersão dos resultados em uma escala de 0 a 1. O cenário de estresse multiplica a menor probabilidade de cada escolha entre o modelo principal e os demais modelos de equipes. A referência de frequência agregada fica de fora. O estresse é um teste de sensibilidade à divergência entre modelos e não um intervalo de confiança. Sem modelos alternativos, coincide com P.
- Cada escolha inclui a probabilidade e, com cotação integral, o EV ao removê-la. O impacto absoluto na probabilidade é P/pᵢ − P. A concentração é a maior fração dos cenários publicados que usam uma mesma escolha desta múltipla, medida antes dos filtros visuais.
- A correlação entre os indicadores de acerto da múltipla e da líder de A é (P₁₂ − P₁P₂) dividido pela raiz de P₁(1 − P₁)P₂(1 − P₂). Em P₁₂, uma escolha comum é contada uma só vez e resultados incompatíveis tornam a interseção impossível.

## Monte Carlo e validação

O ranking é decidido pelos cálculos analíticos. Em cada análise com candidatos, o gerador NumPy de semente 20261214 sorteia o dia inteiro em lotes de 100.000 cenários. As máscaras de bits de cada resultado são compartilhadas entre todos os cenários publicados. O orçamento busca pelo menos 100 acertos esperados para a combinação mais rara publicada, limitado a um milhão de rodadas. Eventos raros ainda podem não aparecer nenhuma vez. O intervalo de Wilson de 95% reflete apenas o erro amostral dessa simulação sob as probabilidades fixadas. Não inclui o erro do modelo, dependências desconhecidas ou correção por comparações múltiplas.

A avaliação retrospectiva pode usar `simulate=False` para reproduzir as classificações sem gerar frequência simulada. Os testes `python -m unittest test_multiples` verificam a enumeração por um algoritmo independente, probabilidades, risco, preços, exposição, estresse, dependências, reprodutibilidade e o limite de 20 partidas.

Medição local em 14/12/2026 com o arquivo public/data.json disponível no desenvolvimento, sem odds e sem contabilizar download ou renderização. Quatro jogos de 14/12 levaram 17 ms para examinar 243 combinações e simular 100.000 cenários. Com 37 jogos de 17/05, o feixe avaliou 40.707 combinações e simulou um milhão de cenários em 233 ms. O processo Python, incluindo dados em memória, atingiu 41.164 KiB de RSS nesse ponto. As 358 datas agrupadas sem simulações levaram 3,79 s e o pico chegou a 65.372 KiB. São medições pontuais e não previsões de tempo em outros equipamentos.
