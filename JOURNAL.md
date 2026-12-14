# Laboratório de Estratégias

## Duas amostras

A **simulação retrospectiva** agrupa por data de São Paulo apenas partidas com placar final e previsão treinada com dados anteriores. A avaliação de partidas já usa janelas mensais expansivas. A cada dia, o motor recebe probabilidades e estatísticas pré-jogo, com os resultados ocultos. Seleciona a primeira opção de cada estratégia disponível para cada tamanho. Só depois os resultados desse dia são usados na avaliação. Não se sorteiam partidas passadas nem se atribuem cotações atuais a jogos encerrados.

A série é reconstruída com os arquivos históricos disponíveis hoje. Uma partida sem placar ou hora pode ficar ausente. A base não permite reconstituir as revisões e os atrasos de informação originais. Os resultados retrospectivos são exploratórios. As escolhas podem compartilhar jogos e as amostras por tamanho e estratégia podem diferir.

Na amostra **registrada antes dos jogos**, toda nova seleção do ranking publicado para partidas elegíveis é registrada pelo pipeline na atualização, inclusive as alternativas. Alterações apenas no navegador são locais. O laboratório considera a primeira escolha registrada por data, estratégia e tamanho para evitar escolher uma revisão retrospectivamente. Quando não há resultados confirmados de todas as partidas daquela escolha, ela não pontua. Uma remarcação com mudança de horário deixa a previsão anterior pendente. O contador de registros inclui as alternativas. O total avaliado elimina escolhas idênticas na mesma data e os agrupamentos por estratégia mantêm a atribuição a cada estratégia.

## Diário

O diretório data/journal recebe um arquivo JSONL por data das partidas. Cada linha contém um evento e o hash SHA-256 da linha lógica anterior. A primeira linha começa com 64 zeros. A leitura confere a cadeia antes de incluir novos registros. O aplicativo apenas acrescenta eventos. O versionamento do Git complementa a auditoria. A cadeia isolada não protege contra exclusão do final do arquivo, reescrita completa por um administrador ou comprometimento do relógio.

- **game** guarda os nomes, liga, horário do jogo, horário da previsão, versão, distribuições dos modelos e, quando disponíveis, cotações e probabilidades do mercado sem margem. Os dados idênticos são compartilhados por referência ao hash.
- **forecast** identifica a múltipla, data e horário de registro em UTC, versão do motor, resultados escolhidos em ordem 0, 1, 2 para mandante, empate e visitante, estratégias, probabilidade, cotação decimal conjunta e referências aos jogos na mesma ordem. O registro exige início futuro, previsão já existente e ausência de resultado. Cotações da mesma casa passam pelo controle de idade antes do motor.
- **settled** registra a primeira conferência completa após o início, placares, acerto e resultado hipotético por unidade, quando a cotação existia. Correções posteriores não reescrevem o evento. Investigue divergências pelos commits do repositório.

## Métricas

A ocorrência conjunta é binária. Brier é a média de (p−y)². Log Loss usa logaritmo natural e limita a probabilidade do evento observado a pelo menos 10⁻³⁰⁰. A calibração agrupa por décimo de probabilidade prevista. Os gráficos diários mostram as últimas 30 datas avaliadas. A comparação por modelo conserva as mesmas escolhas e multiplica as probabilidades respectivas sob independência. O quadro separado de modelos individuais usa o Brier multiclasse e não deve ser comparado diretamente ao Brier binário.

Somente múltiplas com cotação armazenada recebem retorno hipotético. Cada observação usa uma unidade fixa e resultado líquido de odd menos um no acerto ou menos uma unidade no erro. O ROI é a soma líquida dividida pelo número de observações com cotação. A queda máxima em unidades é a maior distância ao pico anterior da série acumulada em fechamentos por data dos jogos, incluindo saldo inicial zero. Sem observações cotadas, ambos ficam indisponíveis.

A estratégia adaptativa compara somente duplas nas últimas 80 datas retrospectivas em que houve duplas da referência A. Cada candidata precisa de cobertura completa e mais acertos que A em cada uma das duas janelas consecutivas de 40 datas. Entre as elegíveis escolhe a maior diferença total. A decisão para cada dia usa exclusivamente dias anteriores. Sem evidência suficiente, a estratégia se abstém. As janelas são uma regra de prudência, não um teste formal de significância. A regra mede acerto de duplas e não afirma vantagem de mercado nem promove novos modelos.

Execute `python -m unittest test_journal -v` para testar apuração, reexecução, alteração indevida do arquivo, cálculos, escolha temporal e restrições de registro.
