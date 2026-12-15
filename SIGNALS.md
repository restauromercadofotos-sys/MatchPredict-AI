# Sinais pré-jogo no laboratório

O Poisson publicado fica intacto. O módulo registra observações novas em `data/signals/observations-v1.jsonl` e devolve o resumo `signals`. O arquivo contém registros por acréscimo, sob o histórico Git. Nenhuma observação passada é criada a partir do resultado conhecido.

## Leitura

- `eligible` conta jogos futuros com previsão registrada, sem placar ou alerta de desatualização. Os números em `coverage` contam partidas com cada sinal válido na coleta atual. Zero indica ausência de cobertura. `archived` conta lotes de observações e `settled` conta partidas únicas já liberadas para treino.
- O primeiro valor disponível de cada grupo fica congelado em cada janela de antecedência. As faixas são mais de 24 horas, de 1 a 24 horas inclusive e menos de 1 hora. A coleta pode perder uma janela. Não se interpola o valor ausente nem se usa um dado tardio para preenchê-la.
- Uma previsão e seu resultado usam o mesmo ID e o mesmo início. O arquivo registra data da observação, emissões das fontes, versão e probabilidades do Poisson. Somente um placar validado pelo pipeline, pelo menos 130 minutos depois do início, pode gerar rótulo. O rótulo entra a partir da coleta seguinte. Divergência com o primeiro placar gravado exclui o jogo e aumenta `conflicts`. A nova partida em caso de remarcação não herda a cotação anterior.
- Depois de 100 rótulos anteriores, três classes e variação no grupo, estima-se uma correção por grupo e faixa usando somente observações disponíveis. A função softmax recebe o log das probabilidades de referência mais uma regressão linear nas variáveis padronizadas no treino. A penalização é cinco vezes a soma dos quadrados dos coeficientes. Esse valor e a amostra mínima são parâmetros experimentais. As dimensões constantes têm efeito zero.
- A previsão experimental é congelada antes do jogo e avaliada somente após o encerramento. As métricas comparam os mesmos jogos e incluem Log Loss, Brier de três classes, RPS e acurácia. `delta` representa a diferença de Log Loss contra o Poisson, com ganho quando negativa. Não há promoção automática. A amostra inicial de treinamento não conta como teste. Exigir estabilidade adicional por liga e temporada antes de qualquer adoção.
- `history` inclui o número de partidas no histórico de cada equipe. `leagueRest` mede dias desde o jogo anterior apenas na liga. `weather` usa temperatura, probabilidade de chuva e velocidade do vento da [Open-Meteo](https://open-meteo.com/) sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), na cidade aproximada do mandante, com três horas de validade e hora-alvo conferida.
- `context` arquiva o tipo e a fonte de relatos confirmados do jogo, separados por lado, sem gravar nomes ou textos adicionais. `lineups` exige confirmação dos dois lados. Uma ausência publicada não prova que a lista esteja completa. Não se atribui efeito ao nome de um titular nem se tratam rumores como fatos.
- `market` compara diretamente os inversos das três odds normalizados, com origem e coleta dentro da última hora. Segue os controles de publicação do [conector público](ODDS.md). Os lotes privados do navegador não entram no arquivo.

## Fonte opcional autorizada

O funcionamento padrão usa somente os dados do projeto e não exige chave. Para incluir sinais externos, configure `SIGNALS_URL` em GitHub Secrets e a variável de Actions `SIGNALS_PUBLISH=yes` somente se a origem autorizar coleta automática e publicação permanente das variáveis agregadas e referências. A assinatura ou chave pode estar no endereço secreto da integração. O campo público `source` deve conter apenas a referência pública do fornecedor, sem autenticação nem parâmetros privados.

A consulta usa HTTPS, sem redirecionamento, uma vez por atualização com jogos elegíveis, até 2 MB e 1.000 registros. O retorno é uma lista JSON. O status pode ser `disabled`, `offline`, `ok` ou `failed`. Sucesso na leitura não comprova cobertura. O endpoint precisa produzir este contrato ou usar um adaptador autorizado. Não há fonte automática universal de xG embutida.

Cada item precisa de `id`, `home`, `away`, `league` e `kickoff` correspondentes ao jogo do painel. Pares de ID e horário duplicados são rejeitados. Inclua `source` com URL HTTPS pública, `publishedAt` emitido nas últimas 24 h e `through` com o último instante usado no cálculo, até a emissão. Todos os horários têm fuso explícito. O fornecedor deve comprovar que os atributos derivam apenas de jogos anteriores ou informações pré-jogo genuínas. O código verifica horários declarados e impede uso antes da primeira coleta local, mas não consegue certificar a história interna de um fornecedor.

| Campos opcionais | Formato |
|---|---|
| `xg`, `sample` | Médias de xG e xGA dos últimos jogos encerrados na liga em ordem [xG casa, xGA casa, xG fora, xGA fora]. Tamanhos da amostra em [casa, fora], de 5 a 10 jogos cada |
| `injuries`, `suspensions` | Contagens completas e confirmadas de jogadores ausentes por motivo, em [casa, fora] |
| `rotation` | Quantidade de alterações nos onze confirmados ante o último jogo, em [casa, fora] |
| `ppda`, `shotsInBox` | Médias anteriores de PPDA ou chutes dentro da área, em [casa, fora] |
| `load14`, `restDays`, `travelKm`, `coachGames` | Jogos oficiais em 14 dias, dias desde o último compromisso, percurso da viagem em km e jogos do atual técnico, em [casa, fora] |
| `neutral` | Lista com um inteiro, 1 para campo neutro e 0 para mando confirmado |

Omita campos desconhecidos. Nenhum valor zero é inferido de lista parcial, notícia ou falha de coleta. Mantenha a mesma definição dos agregados ao longo do tempo. Para trocar o contrato ou a família de fontes, separe a série com nova versão antes de comparar resultados.
