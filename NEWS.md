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
