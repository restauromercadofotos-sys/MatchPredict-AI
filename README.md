# MatchPredict AI

Painel analítico 1X2 em português. Acompanhe chances de vitória da casa, empate e vitória fora em 90 minutos mais acréscimos. Nenhuma transação, conta de apostas ou promessa de retorno.

O painel abre em **Partidas**, na data de hoje ou na próxima data coberta. O verde destaca a maior probabilidade 1X2. Selecione o jogo para ver comparativos, cotações e notícias. A aba **Notícias** permite filtrar por clube e consultar as fontes. Veja a [coleta automática com Firecrawl](NEWS.md#coleta-html-com-firecrawl).

## Validação paralela

Em **Modelos → Testes em paralelo**, compare a simulação histórica com os registros pré-jogo. O Poisson segue como referência. O filtro de novos clubes considera apenas divisões com edição anterior completa. Consulte o [protocolo de decisão](VALIDATION_PROTOCOL.md), os [modelos](SHADOW.md), a [revisão dos dados](REPAIRS.md), os [sinais pré-jogo](SIGNALS.md), a [análise durante a partida](INPLAY.md) e a [calibração das múltiplas](MULTIPLE_CHECKS.md).

## Múltiplas Inteligentes · motor 2.0

[Abrir o painel](https://restauromercadofotos-sys.github.io/MatchPredict-AI/)

O MatchPredict organiza cada dia pela chance de acerto e pelo valor esperado quando existem preços comparáveis. A aba Múltiplas traz a primeira data com pelo menos dois jogos elegíveis. O botão Partidas abre a agenda de hoje. Os filtros do ranking atuam sobre uma lista reduzida. O editor permite substituir jogos e resultados, e a aba Manual preserva o combinador original.

- [Busca, estratégias e simulação](ENGINE.md) — análise de 2 a 20 jogos, até um milhão de sorteios compartilhados, risco, sobreposição e sensibilidade. A probabilidade conjunta pressupõe independência. O intervalo de Monte Carlo mede erro de simulação.
- [Cotações](ODDS.md) — em **Múltiplas → Odds → Odds pessoais**, instale o coletor gratuito para uso privado ou abra o CSV no navegador. A coleta por lote funciona com a página aberta, até duas vezes em sete dias. Só o conector de publicação exige autorização e chave. Sem cotação, EV, ROI e queda em unidades ficam ausentes. Em “Comparar o EV com minhas cotações”, digite três preços decimais por confronto, da mesma casa. Para cada jogo o navegador escolhe o maior produto entre probabilidade e preço. Ordenar esses máximos e multiplicar os k primeiros fornece o maior EV por tamanho sob independência, sem busca pesada. A comparação recusa clubes repetidos. Entradas manuais são locais e não são gravadas.
- [Laboratório](JOURNAL.md) — backtest e registros pré-jogo são separados. A cada atualização o Python confere o diário e acrescenta previsões e resultados. A primeira escolha por tamanho, estratégia e data é a unidade de comparação.
- [Modelos candidatos](CHALLENGER.md) — boosting e ensemble são reavaliados com janelas temporais. A previsão oficial permanece Poisson. Ver [condições de uso do clima](WEATHER.md).

A arquitetura segue o fluxo coleta → normalização → treino por liga → análise de mercado → busca por dia → registro e conferência → publicação. O módulo daily.py coordena o processamento com pipeline.py. Os jogos são agrupados pela data em São Paulo, sem incluir partidas em andamento em novos rankings. As consultas externas e os cálculos intensivos ocorrem no Actions. A atualização horária é solicitada, sem SLA.

## Executar

Use Python 3.12 e Node 24. Na raiz extraída, execute

```sh
npm ci
npm run dev
```

Abra o endereço local indicado pelo Vite. O JSON já está incluído. Para reproduzir a avaliação com os arquivos fornecidos e depois buscar novas informações, execute

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1
python pipeline.py
python -m unittest discover -v
node --test *.test.mjs
python pipeline.py --refresh
npm run build
npm run preview
```

Sem o argumento de atualização o pipeline trabalha offline, marca o painel como desatualizado e não cria previsões futuras. O diretório dist pode ser servido por HTTP. O procedimento de publicação e agendamento está em [DEPLOY.md](DEPLOY.md).

## Como usar

O painel abre em hoje no fuso de Brasília. Selecione uma liga e use as setas para ver os dias com jogos. Confira a data e o último placar por liga. Use as setas para trocar de rodada e abra uma partida para examinar os dados. Marque jogos, entre em Combinações e ajuste os resultados permitidos e o número de jogos. Desempenho separa simulações de previsões registradas antes do início.

## Atualização 1.1 · seis ligas

O calendário inclui [Brasileirão A e B](BR.md) nas fases regulares. Jogos sem previsão aparecem separadamente na agenda dos próximos 14 dias. As simulações brasileiras começam em 2026. Para as ligas europeias, o calendário original recebe correções da [Wikipédia](WIKI.md) e da [OpenLigaDB](https://www.openligadb.de/en/license).

A base adaptada da OpenLigaDB para Premier League e Bundesliga é oferecida sob [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Os arquivos data/openliga-*.json contêm as alterações por identificador de partida. O código openliga.py reconcilia os nomes, converte UTC para São Paulo e só aceita placares de 90 minutos em partidas encerradas. O coletor preserva o cache se houver perda de resultados ou calendário parcial. As tabelas adaptadas de colaboradores da Wikipédia em data/br e data/wiki estão sob [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Cada conjunto mantém suas fontes e condições de reutilização.

A aba [Notícias](NEWS.md) indexa publicações recentes de clubes selecionados. [Escalações e desfalques](EXTRAS.md) podem vir de um provedor autorizado. A revisão editorial em data/reviewed.json cobre os quatro jogos de 14/12/2026 e indica o horário da consulta. O resumo de escalação provável indica o goleiro, o esquema quando disponível e o link para os onze previstos. Essas notas só aparecem na data do jogo. Registros estruturados do provedor têm prioridade por time. A cobertura nominal diária de todos os times depende de fontes adicionais. Os dados de elenco não alteram previsões.

A agenda pode ser provisória. Um intervalo entre registros não mede descanso real. Jogos de copas e outras competições não entram. O aviso de seis horas mede idade da coleta, e o aviso de cobertura mede lacunas da fonte. A fonte pode demorar vários dias para publicar resultados.

## Fluxo de dados

1. O OpenFootball fornece três temporadas de Premier League, La Liga, Bundesliga e Serie A italiana. O cache local em data/ mantém os arquivos históricos. O modo de atualização busca a temporada corrente de cada liga, com até três tentativas, pausa progressiva e controle de tamanho. data/sources.json registra origem e horário UTC de ingestão. Conferir [fontes e configuração](SOURCES.md).
2. O coletor usa horário civil da liga com horário de verão e apresenta America/Sao_Paulo. Jogos sem hora são excluídos das previsões. Uma partida por par ordenado de clubes por temporada e liga permite identificar remarcações. A normalização usa Unicode, caixa e espaços. Mudanças de grafia ainda podem criar clubes distintos.
3. O backtest mensal reestima todos os modelos separadamente por liga com meses anteriores. A avaliação usa acurácia do máximo, Brier multiclasse somado nas três classes e Log Loss natural. [Metodologia](METHODS.md) e [relatório](VALIDATION.md). Poisson é a referência predefinida. Nenhuma seleção automática pelo melhor resultado no teste.
4. Para os próximos 14 dias o treino considera placares de dias anteriores em São Paulo. O ledger.json registra versões com mudanças de previsão, horário, qualidade, versão ou corte. A primeira data de registro permanece quando nada muda. Depois do início o registro fica bloqueado. A avaliação usa a última versão compatível com o horário de início, exclui dados marcados como defasados e aguarda placar e pelo menos 130 minutos desde o início para pontuar. Esse intervalo reduz o risco de placares parciais, mas a confirmação depende da fonte. Uma remarcação após o horário original pode ficar sem prognóstico. A proteção é da aplicação e depende da integridade do Git e do relógio do executor.
5. public/data.json separa partidas, amostras, fontes, cobertura e notícias. A interface React usa apenas esse arquivo e recursos locais. [Cenários e independência](COMBINATIONS.md). Em falha o JSON anterior recebe aviso local. Se o workflow falhar, o site anterior permanece e o alerta de idade funciona no navegador.

## Limites do MVP

Sem chaves obrigatórias. O módulo opcional de contexto usa fontes autorizadas RSS ou JSON e regras conservadoras. O adaptador de escalações confirmadas vem desligado. Ainda faltam séries completas de xG, xGA, finalizações, distâncias e desgaste. O histórico de 5, 10 e 20 jogos cobre a liga. A classificação é aproximada por pontos, saldo e gols. Rivalidades, trocas de técnicos, necessidade de vitória e importância competitiva não têm cobertura sistemática. Nenhum valor ausente é estimado como fato. Não há calibração posterior treinada, CatBoost ou ensemble promovido. A versão publicada fora do Pages é uma cópia estática. O cron exige o repositório e as permissões descritas em DEPLOY.md.
