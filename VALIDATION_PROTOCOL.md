# Protocolo prospectivo v1.0

O Poisson de produção continua em models.py. O código de avaliação não altera o ranking. As correções nos dados de entrada podem alterar novos ajustes. Para verificar a implementação, rode `python -m unittest discover -v`, `node --test *.test.mjs`, `python pipeline.py` e `npm run build`. Somente a execução com `--refresh` acrescenta observações reais. Use uma cópia isolada para testes de coleta.

## Proveniência e separação temporal

1. O arquivo data/validation/results.jsonl registra a primeira observação local dos jogos com horário conhecido até 15 dias à frente, mudanças de horário, placares, revisões e confirmações. Cada linha referencia a anterior por hash. O histórico do Git permite inspecionar mudanças. O carimbo de consulta da fonte pode ser anterior ao registro local. Não reconstruímos o momento exato do apito inicial ou final quando o fornecedor não o informa.
2. O filtro exige ao menos 130 minutos desde o início publicado. Para resultados recentes exige sinal final de 90 minutos ou duas observações válidas separadas por 15 minutos ou mais. Depois de 48 horas aceita um arquivo atualizado após os 130 minutos. É uma salvaguarda operacional sujeita a atrasos extraordinários. Na migração, placares já publicados com o mesmo início e resultado são identificados como legados. Não há garantia retroativa de confirmação. Jogos sem horário não geram previsões. Os avisos por liga apontam fonte ausente, coleta com seis horas ou mais, dados provisórios e lacunas.
3. A simulação reconstituída continua incluindo os jogos que entram no diário real. Os dois conjuntos têm interseção e não se somam. A janela comum entre os candidatos começa depois do aquecimento. Resultados históricos corrigidos podem mudar o retrospecto.
4. O arquivo data/validation/forecasts.jsonl registra o Poisson e os candidatos juntos. A primeira previsão antecipada requer ao menos 26 horas de antecedência. As janelas padronizadas são [24,26) e [1,3) horas. Vale a última emissão observada em cada janela. O cron horário pode perder janelas. Não há preenchimento retroativo. Um horário remarcado exige nova previsão. Correções de resultados acrescentam eventos. Comparamos o mercado apenas para jogos com cotação válida de menos de uma hora na emissão.

## Regra de decisão prévia

A comparação primária usa Histórico curto contra Poisson no recorte de 1 a menos de 3 horas. O estimador de histórico curto pode mudar o limiar pelo procedimento mensal documentado, sem intervenção manual. O primeiro bloco vai de janeiro a agosto de 2027 e a replicação vai de setembro de 2027 a abril de 2028, no fuso de São Paulo. As métricas descritivas continuam públicas. O teste formal só computa cada bloco após o último mês. Não ajustar algoritmos ou critérios com esses resultados. Alterações exigem nova versão e nova janela. Conferir revisões e jogos pendentes antes de tomar decisões.

Em cada bloco, exigir as seis ligas, oito meses observados, pelo menos 500 jogos, cinco meses com ganho, redução média de Log Loss de pelo menos 0,001 e limite superior do intervalo pareado de 95% abaixo de zero. Brier, RPS e ECE não devem piorar globalmente ou por liga. São limites conservadores de triagem definidos para esta versão, sem garantia de poder. O campo prospective.protocol.review apenas permite revisão humana. Nenhum modelo é automaticamente promovido. Resultados de outros candidatos, tamanhos e subconjuntos são exploratórios.

## Limitações de cobertura

O agendamento continua horário. O Pages não é um serviço de transmissão em tempo real. Sem fonte autorizada e datada, xG, faltas de titulares, expulsões e outras variáveis permanecem sem efeito. Estimar o efeito causal de treinador, necessidade de classificação, impacto de reservas e eventos em jogo exige séries adicionais com regulamento, composição de elenco e cronologias. A dependência em múltiplas é um diagnóstico. Não convertemos correlação amostral em multiplicadores. As seis ligas atuais não cobrem copas.
