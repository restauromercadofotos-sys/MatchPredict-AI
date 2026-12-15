# Índice gratuito de notícias

O módulo news.py acessa uma lista fixa de fontes públicas, com três conexões simultâneas no máximo, uma solicitação por domínio a cada execução, limite de 1,2 MB e 10 segundos por resposta. Não requer cadastro, cartão ou segredo. O cache local em .cache/mpnews dura 30 minutos. Em caso de erro, registros anteriores de até 24 horas podem aparecer sinalizados como desatualizados se o cache ainda existir.

## Fontes verificadas em 14/12/2026

- RSS dos clubes [Atlético Mineiro](https://atletico.com.br/feed/), [Bahia](https://www.esporteclubebahia.com.br/feed/), [São Paulo](https://www.saopaulofc.net/feed/), [Santos](https://www.santosfc.com.br/feed/), [Chapecoense](https://chapecoense.com/feed/), [Vitória](https://ecvitoria.com.br/feed/), [Fortaleza](https://fortaleza1918.com.br/feed/) e [Sport](https://sportrecife.com.br/feed/). Para o Remo, [Remo 100%](https://www.remo100porcento.com/feed) é fonte independente.
- Índices oficiais do [Hull City](https://www.wearehullcity.co.uk/sitemap.xml) e do [Tottenham](https://www.tottenhamhotspur.com/sitemap/news_1.xml). O primeiro usa a data no endereço, sem inferir um horário. O segundo oferece o instante de publicação com fuso.
- O RSS testado do Palmeiras mostrou material de 2009. Alguns clubes retornaram 403 e outros entregaram HTML. Essas fontes ficaram de fora.

As fontes permitem consulta pública, sem garantia de disponibilidade. Não identificamos licença geral para espelhar as matérias. Por isso o índice mantém apenas links, data e metadados de classificação próprios. Nenhum título, texto, imagem ou feed bruto é copiado para publicação. A política de cada site deve ser revista em caso de mudança de finalidade.

## Interpretação

Uma notícia é um link sobre um clube e pode referir-se a outro jogo. Os temas são inferidos do título ou do endereço. Há filtros para categorias de base, modalidades distintas e futebol feminino, sujeitos a erros. O sistema retém o link mais recente de cada tema em sete dias, podendo agrupar ocorrências diferentes. Notícias gerais não comprovam presença, ausência ou escalação de atletas. O módulo não inventa nomes de jogadores, não atribui status confirmado e não altera as probabilidades. Cobertura depende das notícias recentes disponíveis por clube.

Execute `python news.py` para conferir as fontes atuais e `python -m unittest test_news` para validar identificação, deduplicação, tratamento de datas e filtragem sem conexão.

## Coleta HTML com Firecrawl

O trabalho `scrape` roda o [Firecrawl](https://github.com/firecrawl/firecrawl) em contêineres temporários no runner do GitHub. O serviço responde em loopback. A tarefa dispõe de leitura, sem receber chaves da etapa de publicação. O cabeçalho local usa um valor fixo sem privilégios externos. Nenhuma assinatura do Firecrawl Cloud ou conexão ativa do ChatGPT é necessária. O processamento consome recursos do GitHub Actions. Os contêineres oficiais usam a versão latest e podem mudar independentemente do código do painel.

A cada seis horas, em atualizações do código e por acionamento manual, o serviço recebe somente URLs da lista em web_sources.py. O extrator lê o HTML original, aceita apenas formatos reconhecidos e transporta ao próximo trabalho um JSON de fatos e links. O HTML da página não é publicado. Na falta de uma resposta válida, o processamento regular pode obter o HTML diretamente com identificação do projeto. O cache em data/web.json pode manter dados antigos por menos de 24 horas em caso de falha, com aviso. Em caso de paralisação completa do workflow, prevalece o aviso de desatualização do site. Novas temporadas exigem revisão da lista. Para testar os formatos e controles execute `python -m unittest test_web_sources`.

- Os colaboradores da Wikipédia disponibilizam as páginas de temporada sob [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Os dados adaptados dessas páginas mantêm a licença, com a URL de cada página e data de extração no JSON e no rodapé. São seis páginas de ligas e a página da temporada do Barcelona. O estádio é o habitual, sujeito a mudanças. Técnico e capitão vêm da tabela de pessoal, quando disponível. A tabela brasileira registra saídas e sucessores na edição. Uma mudança de técnico pode ter ocorrido depois.
- A data de nomeação só entra no teste de tempo de comando se coincidir com o técnico listado e houver informação dos dois clubes na mesma coleta válida. A medida usa dias de calendário UTC e segue as regras experimentais de SIGNALS.md. Não altera o Poisson.
- O índice de lesões do Barcelona usa linhas com fonte indicada, registro nos últimos 30 dias e campo de retorno vazio. A falta de atualização não confirma afastamento, recuperação ou condição para o jogo. A notícia não vira automaticamente um desfalque na análise da partida.
- Nos índices de Flamengo, Internacional e Fluminense, são publicados links com assunto inferido e data civil. O filtro usa até sete dias, remove categorias alheias ao time principal e conserva uma referência por assunto. Alguns avisos são apenas imagens e não fornecem um onze inicial em texto. Sem confirmação do jogo e identificação inequívoca do elenco não se preenche a escalação.
- O coletor não transforma gols em xG, não obtém PPDA de tabelas de placares e não republica cotações de uso pessoal. Consulte SIGNALS.md, ODDS.md e EXTRAS.md para conectores com autorização de publicação.
