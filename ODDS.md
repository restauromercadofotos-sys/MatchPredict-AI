# Cotações 1X2 e cobertura

A previsão probabilística funciona sem chave. Sem uma cotação válida, o painel pode calcular a odd justa a partir da probabilidade. Cotação de mercado, vantagem, EV e retorno realizado em simulação ficam indisponíveis para a seleção. Uma cotação de um único jogo não demonstra que a mesma casa aceitaria ou pagaria o produto das cotações de uma múltipla. Os cálculos são hipóteses analíticas.

## Coleta pessoal gratuita no navegador

Em [Múltiplas Inteligentes](https://restauromercadofotos-sys.github.io/MatchPredict-AI/), abra **Odds → Odds pessoais**. Instale [Tampermonkey](https://www.tampermonkey.net/) e o [coletor do projeto](https://restauromercadofotos-sys.github.io/MatchPredict-AI/matchpredict.user.js). Habilite a execução de scripts do usuário no navegador e recarregue o painel. Confira se aparece “Automático”. O site também lê um arquivo CSV original escolhido manualmente, sem extensão. Não há cadastro nem chave.

- A região padrão usa [fixtures.csv](https://football-data.co.uk/fixtures.csv) para Premier League, Bundesliga, La Liga e Serie A italiana. Para o Brasileirão Série A, escolha “Usar Brasileirão Série A” no menu do script. A troca de região respeita a mesma cota e pode exigir espera. O [arquivo internacional](https://football-data.co.uk/new_league_fixtures.csv) depende da temporada e do preenchimento dos campos Bet365. Série B não está incluída nessa fonte.
- Conforme a [política de uso pessoal](https://football-data.co.uk/contact.php), use em um único navegador e perfil. A extensão registra inclusive tentativas com falha. Faz até duas consultas em sete dias, uma por janela, após terça às 14h UTC e sexta às 18h UTC, considerando o [calendário habitual](https://football-data.co.uk/matches.php). Com a aba aberta, verifica o cache a cada 30 minutos. Pode perder janelas se ficar fechada ou se o limite já tiver sido atingido. Não apague o cache para antecipar consultas.
- O script lê somente um CSV por consulta e guarda o último lote no armazenamento do gerenciador. O painel processa os preços em memória. Nenhum lote é enviado ao GitHub, ao servidor do painel, ao laboratório ou ao treinamento. O GitHub Actions testa o código e publica o coletor. Não executa a coleta pessoal.
- A data automática é Last-Modified do arquivo. A manual é a data local do arquivo e pode diferir da original. Ambas são distintas do instante de cotação individual, que a fonte não informa. O painel remove lotes a partir de 96 horas e partidas iniciadas na próxima atualização do relógio. Jogos cancelados ou preços suspensos entre publicações podem não ser detectados.
- A leitura exige liga, par ordenado, data e minuto de Londres, com horário de verão, e três odds Bet365 válidas. Linhas com aspas, colunas divergentes ou preços conflitantes são descartadas. A análise individual mostra EV e probabilidade sem margem. A comparação pessoal escolhe o maior produto de probabilidades e preços por tamanho sob independência. Fica separada das estratégias com preços recentes.
- Em 14/12/2026 o arquivo de 11/12 foi comparado retrospectivamente com a agenda de 11 a 14/12, simulando o corte no horário de modificação do arquivo e ignorando placares. Houve correspondência dos 39 jogos disponíveis na agenda e nenhum deles ainda era futuro na verificação atual. O arquivo internacional consultado não continha partidas brasileiras. Teste de integração de dados, sem inferência de desempenho.

## Conector público opcional



O conector usa [The Odds API v4](https://the-odds-api.com/liveapi/guides/v4/) e os [códigos publicados para os seis campeonatos](https://the-odds-api.com/sports-odds-data/sports-apis.html). O [plano gratuito](https://the-odds-api.com/) consultado em 14/12/2026 indica 500 créditos mensais. Pode haver restrições por casa, partida e liga. Os [termos de uso](https://the-odds-api.com/terms-and-conditions.html) permitem painéis analíticos e proíbem a redistribuição como fonte de dados brutos. O conector não arquiva o payload. Como este projeto armazena dados derivados e preços pontuais em JSON e Git públicos, a ativação depende de confirmação de permissão para esse uso. Se houver dúvida, mantenha a coleta desligada até obter autorização escrita.

Outras fontes foram avaliadas. [Football-Data.co.uk](https://football-data.co.uk/data) restringe o uso automatizado e disponibiliza prévias em lotes, sem garantia de atualização para esta análise. [OpenFootball](https://github.com/openfootball/football.json) cobre jogos e placares, sem um mercado 1X2 comparável. Não foi verificado um feed aberto e sem chave com odds recentes para as seis ligas e permissão inequívoca de redistribuição.

## Configuração opcional em Settings → Secrets and variables → Actions

1. Cadastre a chave de The Odds API no secret `THE_ODDS_API_KEY`. Não use variável pública, prefixo VITE, arquivo versionado nem parâmetros no navegador.
2. Opcionalmente escolha um único código na variável `ODDS_BOOK`, conforme o [catálogo](https://the-odds-api.com/sports-odds-data/bookmaker-apis.html). O padrão é `pinnacle`, que pode apresentar atraso. Não se comparam cotações de casas diferentes na mesma combinação.
3. Somente se a publicação e o arquivamento forem autorizados, defina a variável `ODDS_PUBLISH` como `yes`. A remoção dessa variável suspende novas cotações mas não apaga o histórico.
4. Execute o workflow e confira a cobertura. A coleta acontece exclusivamente no Python e usa HTTPS, sem seguir redirecionamentos. Exceções de transporte são omitidas do log para evitar registrar a URL com a chave.

## Regras dos dados

- Somente jogos futuros com início em até 26 horas da análise, uma requisição por liga ativa, uma casa por consulta e apenas o mercado decimal `h2h`. Exige três resultados incluindo empate. Não usa prorrogação, pênaltis, handicaps, mercado ao vivo ou mercados de classificação.
- A associação de liga, instante UTC e times na ordem casa/fora é estrita após normalização e aliases explícitos. Grafias desconhecidas e remarcações podem diminuir a cobertura. Preços precisam ser finitos, maiores que 1 e até 10.000. Empates de horário com preços conflitantes invalidam a amostra. Nenhuma estimativa do modelo é usada para preencher lacunas.
- A hora da fonte usa a atualização do mercado ou, na ausência, da casa. São aceitos registros anteriores ou iguais ao corte e com menos de 60 minutos. O JSON da publicação anterior serve como cache, com os mesmos critérios. Uma cotação exibida em uma fotografia passada pode estar vencida hoje. Não há atualização em tempo real.
- `market` normaliza os inversos das três odds pela soma. `movement` é a diferença decimal desde a última observação disponível no painel anterior, para o mesmo jogo, casa e início. Não é uma série contínua nem necessariamente a variação desde a abertura. Alterações intermediárias podem passar despercebidas.
- Limite de 16 tentativas por dia UTC e intervalo de 30 minutos por liga. A janela diária limita a 496 tentativas em 31 dias com o arquivo de controle preservado. As requisições usam um único mercado e uma única casa. A cota restante informada pelo servidor também limita a execução. Jogos mais próximos têm prioridade. O controle em data/odds/budget.json depende do commit do workflow. Falhas antes de persistir, execuções externas e outros clientes da mesma conta podem consumir mais créditos.
- As comparações financeiras dependem de observações registradas antes do início. O provedor de odds históricas não é consultado e a automação não inventa preços passados. Amostras parciais não permitem inferir proveito em jogos sem cobertura.

## Verificação

Execute `python -m unittest test_odds_feed -v`. Os testes simulam respostas em memória e cobrem validação, correspondência, movimento, cache, cota, ausência de permissão e falhas sem exposição do segredo. Não foi possível verificar uma consulta autenticada real sem a chave e a autorização de uso. Nenhum dado simulado integra o painel.
