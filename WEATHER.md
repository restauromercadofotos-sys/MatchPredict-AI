# Previsão meteorológica

Dados de [Open-Meteo](https://open-meteo.com/) sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [API](https://open-meteo.com/en/docs) e [condições para uso gratuito não comercial](https://open-meteo.com/en/terms). O aplicativo usa os valores horários em °C, probabilidade de precipitação em % e vento a 10 m em km/h. Seleciona a hora UTC mais próxima do início, arredondando meia hora para cima.

A tabela manual relaciona 118 nomes de mandantes das seis ligas a coordenadas aproximadas de suas cidades ou regiões metropolitanas. A proximidade das coordenadas com localidades foi conferida com [GeoNames](https://www.geonames.org/) via geonamescache. A cidade pode divergir do local real em mudanças de sede, estádios compartilhados e partidas em campo neutro. Nomes novos precisam de revisão.

Cada atualização consulta apenas jogos futuros com hora conhecida nos próximos sete dias. Há deduplicação por local e lotes de até 25 locais, sem chave. O cache em data/weather/forecast.json guarda o instante de coleta UTC e vale por três horas para o mesmo jogo e horário. Sem resposta válida, o painel omite a informação. Previsões não entram nos modelos, no backtest nem nas estratégias. O instante de coleta difere do horário de execução do modelo meteorológico.

Use `python -m unittest test_weather` para testar conversão de hora, unidades, ausência de valores, filtro temporal e comportamento do cache sem rede.
