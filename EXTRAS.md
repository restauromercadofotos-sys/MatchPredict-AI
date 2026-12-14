# Escalações e desfalques opcionais

O [plano gratuito da API-Football](https://www.api-football.com/pricing) prevê 100 consultas diárias, com [10 por minuto](https://www.api-football.com/news/post/how-ratelimit-works). Há restrições de temporada e de cobertura. A [documentação](https://www.api-football.com/documentation_v3) indica que as escalações costumam chegar de 20 a 40 minutos antes do início nas competições atendidas.

Os [termos do serviço](https://www.api-football.com/terms) deixam a cargo do usuário os direitos de publicação. O adaptador está desligado por padrão. No projeto público, ative somente com autorização aplicável à disponibilização e ao arquivamento público dos fatos em Git. O endpoint de desfalques pode incluir informações de saúde. O adaptador omite diagnósticos e publica apenas disponibilidade, suspensão ou dúvida.

1. Cadastre a chave direta da API-Sports no GitHub Secret `API_FOOTBALL_KEY`.
2. Somente após verificar os direitos, defina a variável de Actions `API_FOOTBALL_PUBLISH` como `yes`. Para desligar, remova a variável. Versões já publicadas continuarão no histórico.

A função `extras.collect(matches)` consulta o calendário do dia de São Paulo e exige coincidência única dos dois times e do instante exato. Siglas e grafias podem impedir o vínculo. A consulta de ausências é por data, com associação pelo identificador da partida e do time. Os jogadores marcados como dúvida não contam como desfalques. A escalação exige 11 IDs distintos, nomes preenchidos e o time correto. Os titulares prevalecem sobre ausências conflitantes. “Confirmado” indica a informação da API. O horário é o da coleta. O link aponta para a documentação do provedor, e o JSON inclui o identificador da partida. Nenhum evento entra no modelo.

Até 10 consultas por execução, incluindo até oito escalações de jogos do dia iniciados ou a até 45 minutos do início, priorizando proximidade temporal. O cron a cada três horas pode perder a janela pré-jogo. Em oito execuções diárias o limite local soma 80 consultas. Outras execuções manuais ou por push também consomem cota. O código observa os limites restantes informados nos cabeçalhos. Sem dados ou em falha, pode retornar resultados parciais ou vazios.

Teste com `python -m unittest test_extras -v`. As respostas de teste são simuladas. O acesso real não foi validado sem chave e autorização.
