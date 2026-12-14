# Fontes, direitos e cobertura

Consulta em 13/12/2026, horário de Brasília. Os links abaixo remetem às páginas dos provedores. Antes de ativar outra fonte, confira as regras atuais de acesso, atribuição, armazenamento e republicação, inclusive o histórico em Git.

| Fonte examinada | Dados, acesso e limites | Decisão |
|---|---|---|
| [OpenFootball](https://github.com/openfootball/football.json#license) | JSON de jogos e placares, CC0 1.0, sem chave. O projeto não garante latência nem publica uma cota própria para os arquivos. | Fonte principal. A licença permite distribuir as tabelas. O conteúdo comunitário pode conter horários provisórios, lacunas e correções retroativas. |
| [football-data.org](https://docs.football-data.org/general/v4/policies.html) | Plano gratuito registrado com dez consultas por minuto. A [FAQ](https://www.football-data.org/documentation/faq) exige atribuição visível. | Alternativa para agenda. Acesso gratuito e crédito por si sós não demonstram licença para espelhar a base em Git. |
| [API-Football](https://www.api-football.com/pricing) | [Limites gratuitos](https://www.api-football.com/news/post/how-ratelimit-works) de 100 consultas/dia e dez/minuto. [Escalações e lesões](https://www.api-football.com/documentation_v3) variam por temporada e competição. | [Termos](https://www.api-football.com/terms) atribuem ao usuário a verificação de direitos de terceiros. Integração direta desativada. |
| [Hudl StatsBomb Open Data](https://github.com/hudl/open-data) | Eventos e escalações de competições selecionadas. Finalizações com xG permitem calcular o xGA do adversário. O repositório solicita crédito e logotipo na divulgação de estudos. | Histórico parcial. Sem garantia de atualização diária ou compatibilidade temporal com as quatro ligas. Não incorporado. |
| [Open-Meteo](https://open-meteo.com/en/terms) | API gratuita não comercial, CC BY 4.0, abaixo de 600 consultas/minuto, 5 mil/hora, 10 mil/dia e 300 mil/mês. | Requer atribuição e coordenadas verificadas de cada estádio. Para backtest seria preciso recuperar a previsão disponível antes do jogo, e não o clima observado depois. Sem coleta nesta versão. |
| [The Odds API](https://the-odds-api.com/historical-odds-data/) | O histórico de cotações exige plano pago. | Sem série autorizada com hora de captura anterior à previsão. Para comparação futura, usar o inverso da odd decimal de cada resultado dividido pela soma dos três inversos, com a mesma casa e instante. |

## Contexto editorial opcional

A versão distribuída não habilita provedores de notícias. Não há uma licença genérica para copiar textos de clubes, ligas ou veículos por RSS. Para ativar, cadastre em GitHub Actions o segredo **CONTEXT_URLS** com uma URL HTTPS pública por linha. O processo Python deve receber a variável de mesmo nome. Use somente endpoints de confiança autorizados para coleta e publicação dos fatos extraídos. URLs sem parâmetros, credenciais ou redirecionamentos. O link de origem de cada item será público. Nenhuma chave vai ao navegador.

Priorize boletins médicos e escalações do próprio clube, decisões disciplinares da federação e comunicados oficiais da liga. Para fatos ainda em apuração, mantenha a atribuição ao veículo e o estado de confirmação. Uma notícia identificada por expressão regular exige verificação humana. O módulo não autentica o conteúdo nem confere a identidade do autor.

### Formatos

- RSS 2.0 em UTF-8 com title, pubDate com fuso e link HTTPS. Regras em português e inglês detectam apenas títulos com uma equipe reconhecida e um tema. São ignorados títulos ambíguos e algumas negações. Para informar jogador, use o formato explícito `Equipe | Jogador | tema da notícia`. O título não é republicado. O classificador identifica rumor e probabilidade por palavras, atribuindo “Não verificado” nos demais casos. Nunca confirma um fato automaticamente.
- Lista JSON em UTF-8, com cada objeto contendo `team` (nome da equipe), `type`, `date` (publicação ISO 8601 com fuso), `source` (link público original), e opcionalmente `player`, `status` e `detail` (resumo factual próprio de até 400 caracteres, com a possível relevância para o jogo). Estados aceitos — Confirmado, Provável, Rumor e Não verificado. Apenas a curadoria da fonte estruturada pode marcar Confirmado. Tipos aceitos — Lesão, Suspensão, Retorno, Escalação, Treinador, Desfalque, Tática, Viagem, Clima, Rivalidade, Calendário e Competição. Para a escalação completa, envie um resumo por equipe e identifique o confronto no detalhe.

O reconhecimento remove acentos e siglas FC/AFC nas extremidades. Grafias diferentes e nomes ambíguos podem impedir o vínculo. São processadas até cinco fontes de 1 MB, em série, com intervalo de um segundo e timeout de oito segundos por operação de rede. O cache privado local em `.cache/context/` dura 30 minutos por URL. Em falha de transporte ou de leitura do documento, aceita-se uma cópia de até 24 horas marcada como desatualizada. Sem cache persistente entre executores, cada execução começa vazia. A hora de coleta é registrada em `collectedAt` UTC.

O módulo descarta itens futuros e anteriores aos últimos sete dias. Agrupa por equipe, tipo e jogador, preferindo coleta válida, maior nível de confirmação e publicação mais recente, nessa ordem. A regra pode unir duas ocorrências diferentes sem jogador ou separar grafias distintas de uma mesma pessoa. O contexto é por equipe e pode mencionar outra partida. Não entra nos modelos, nas métricas ou no backtest. Ausência de itens não significa elenco completo.

Verificação local com `python -m unittest test_context -v`. Os testes usam respostas simuladas e não representam uma validação editorial ou uma coleta real de desfalques.

## Atualização de dezembro

A cobertura atual está detalhada no [README](README.md), em [BR](BR.md), [WIKI](WIKI.md), [NEWS](NEWS.md) e [EXTRAS](EXTRAS.md). A API-Football possui integração opcional. A fonte gratuita automática para Alemanha e Inglaterra é a [OpenLigaDB](https://www.openligadb.de/en/license), licenciada sob ODbL 1.0.
