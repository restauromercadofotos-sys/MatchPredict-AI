# Brasileirão · Séries A e B

A pasta data/br contém tabelas de confrontos adaptadas dos colaboradores da Wikipédia em espanhol. Os dados adaptados seguem a mesma licença [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Atribua os colaboradores, mantenha os links e indique mudanças ao redistribuir. O código do coletor é independente das tabelas.

- [Série A 2025](https://es.wikipedia.org/wiki/Campeonato_Brasile%C3%B1o_de_F%C3%BAtbol_Serie_A_2025)
- [Série A 2026](https://es.wikipedia.org/wiki/Campeonato_Brasile%C3%B1o_de_F%C3%BAtbol_Serie_A_2026)
- [Série B 2025](https://es.wikipedia.org/wiki/Campeonato_Brasile%C3%B1o_de_F%C3%BAtbol_Serie_B_2025)
- [Série B 2026](https://es.wikipedia.org/wiki/Campeonato_Brasile%C3%B1o_de_F%C3%BAtbol_Serie_B_2026)

O coletor lê as tabelas de rodadas, expande células agrupadas e normaliza clubes, placares, datas e horários. Interpreta a hora das tabelas como Brasília e guarda também o instante em UTC. Esta convenção pode divergir do horário local de alguns estádios. A data sem hora permanece registrada sem início confirmado. O placar ausente permanece nulo. As fases eliminatórias ficam de fora. O teste histórico deve usar 2025 para treino inicial e iniciar a avaliação em 2026.

Em 14/12/2026 foram importados 380 jogos por divisão e temporada, com dois horários ausentes na Série B de 2025. A última rodada regular de 2026 foi em 02/12 na Série A e 14/11 na Série B. O calendário das ligas não cobre estaduais ou Copa do Brasil.

As páginas comunitárias podem atrasar ou apresentar erros e mudanças de formato. O calendário futuro depende da publicação de novas rodadas pelos editores. Não há garantia de tempo real. O arquivo data/br/sources.json registra URLs, coleta em UTC e falhas. O coletor faz no máximo uma leitura por edição por execução, em série com pausa de um segundo e cache de três horas após cada sucesso. Uma resposta com perda de jogos, placares ou horários preserva a versão anterior. A temporada atual é consultada novamente mesmo quando os 380 jogos já foram disputados. Para testar, execute `python -m unittest test_brazil -v`.
