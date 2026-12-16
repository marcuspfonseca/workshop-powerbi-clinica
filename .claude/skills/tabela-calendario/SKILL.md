---
name: tabela-calendario
description: Cria a tabela Calendário padrão do Golden Labs em Power Query (M), com feriados do Rio de Janeiro, dia útil e índice de dias úteis, marcada como tabela de datas, editando o TMDL do PBIP com ou sem MCP. Use sempre que o pedido envolver tabela calendário, tabela de datas, dimensão de tempo, dia útil ou feriados. Nunca crie uma calendário do zero: use este script.
---

# Tabela calendário: Golden Labs

A calendário do Golden Labs tem sempre o mesmo formato. Não invente outro: use o script abaixo, que já traz as regras de negócio do `AGENTS.md`.

- **Dia útil** = segunda a sexta, fora dos feriados de `feriados_rj`. Sábado abre até o meio-dia, mas **não é dia útil**. O laboratório fecha em todos os feriados da lista, inclusive ponto facultativo.
- **Dias úteis entre duas datas** = `Índice Dia Útil` da data final − `Índice Dia Útil` da data inicial. É a base do **Laudo no Prazo** e da **meta proporcional** do mês aberto.
- **Período:** anos completos, cobrindo atendimentos, metas e datas previstas de recebimento. Hoje: **2025-01-01 a 2027-12-31**; o limite conservador dos recebimentos é 09/04/2027 (10/12/2026 + prazo máximo de 120 dias). Se os dados ou prazos mudarem, confira as datas de `f_atendimento` e `f_meta` e o maior prazo em `d_convenio`; ajuste os parâmetros para incluir o último ano necessário. Confira também os feriados para todos os anos abrangidos.
- **Recebimento potencialmente incompleto:** de 01/01 a 30/04/2025, a ausência de atendimentos de 2024 pode afetar o Faturamento Recebido, considerando o prazo máximo de 120 dias. O indicador na calendário não recupera o histórico nem cria alertas automáticos; medidas e visuais, inclusive totais que incluam essas datas, precisam indicar a limitação. Revise o período sinalizado se o histórico ou os prazos mudarem.

## Antes de editar

1. **Sem MCP, o Power BI Desktop tem que estar fechado.**
2. Se o modelo ainda tem uma calendário antiga (DAX com `CALENDAR` ou `CALENDARAUTO`) ou tabelas `LocalDateTable_*`, avise e proponha a troca. Para remover o auto date/time, siga a skill `modelagem-de-dados`, passo 3.
3. Confira se as colunas `f_atendimento[Data Atendimento]` e `f_atendimento[Data Liberação]` existem (só data, sem hora). Se não existirem, crie antes pela skill `modelagem-de-dados`, passo 2.

## Passo 1: `feriados_rj` vira consulta não carregada

`feriados_rj` só alimenta a calendário. Ela não deve aparecer no modelo como tabela.

1. Apague `tables/feriados_rj.tmdl`, a linha `ref table feriados_rj` em `model.tmdl` e qualquer relacionamento de `feriados_rj` em `relationships.tmdl`.
2. Em `definition/expressions.tmdl` (crie o arquivo se não existir), adicione a consulta como expressão. Copie o **caminho do CSV** que estava na partição antiga:

```tmdl
expression feriados_rj =
		let
		    Fonte = Csv.Document(File.Contents("<caminho>\feriados_rj.csv"), [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
		    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
		    Tipos = Table.TransformColumnTypes(Cabecalhos, {{"Data", type date}, {"Feriado", type text}, {"Abrangência", type text}})
		in
		    Tipos

	annotation PBI_ResultType = Table
```

## Passo 2: a tabela `Calendário`

Crie `tables/Calendário.tmdl` com o conteúdo abaixo e adicione `ref table Calendário` em `model.tmdl`. Se já existir uma `Calendário`, adapte a tabela existente preservando seus `lineageTag`, medidas, relacionamentos e outras personalizações compatíveis.

```tmdl
table Calendário
	dataCategory: Time

	column Data
		dataType: dateTime
		isKey
		formatString: dd/mm/yyyy
		summarizeBy: none
		sourceColumn: Data

		annotation UnderlyingDateTimeDataType = Date

	column Ano
		dataType: int64
		formatString: 0
		summarizeBy: none
		sourceColumn: Ano

	column 'Mês Número'
		dataType: int64
		formatString: 0
		isHidden
		summarizeBy: none
		sourceColumn: Mês Número

	column Mês
		dataType: string
		summarizeBy: none
		sourceColumn: Mês
		sortByColumn: 'Mês Número'

	column 'Mês Abrev'
		dataType: string
		summarizeBy: none
		sourceColumn: Mês Abrev
		sortByColumn: 'Mês Número'

	column 'Ano Mês Número'
		dataType: int64
		formatString: 0
		isHidden
		summarizeBy: none
		sourceColumn: Ano Mês Número

	column 'Ano Mês'
		dataType: string
		summarizeBy: none
		sourceColumn: Ano Mês
		sortByColumn: 'Ano Mês Número'

	column 'Início do Mês'
		dataType: dateTime
		formatString: dd/mm/yyyy
		summarizeBy: none
		sourceColumn: Início do Mês

		annotation UnderlyingDateTimeDataType = Date

	column 'Trimestre Número'
		dataType: int64
		formatString: 0
		isHidden
		summarizeBy: none
		sourceColumn: Trimestre Número

	column Trimestre
		dataType: string
		summarizeBy: none
		sourceColumn: Trimestre
		sortByColumn: 'Trimestre Número'

	column Dia
		dataType: int64
		formatString: 0
		summarizeBy: none
		sourceColumn: Dia

	column 'Dia da Semana Número'
		dataType: int64
		formatString: 0
		isHidden
		summarizeBy: none
		sourceColumn: Dia da Semana Número

	column 'Dia da Semana'
		dataType: string
		summarizeBy: none
		sourceColumn: Dia da Semana
		sortByColumn: 'Dia da Semana Número'

	column 'Fim de Semana'
		dataType: boolean
		formatString: """Sim"";""Sim"";""Não"""
		summarizeBy: none
		sourceColumn: Fim de Semana

	column Feriado
		dataType: string
		summarizeBy: none
		sourceColumn: Feriado

	column 'É Feriado'
		dataType: boolean
		formatString: """Sim"";""Sim"";""Não"""
		summarizeBy: none
		sourceColumn: É Feriado

	column 'Dia Útil'
		dataType: boolean
		formatString: """Sim"";""Sim"";""Não"""
		summarizeBy: none
		sourceColumn: Dia Útil

	column 'Índice Dia Útil'
		dataType: int64
		formatString: 0
		isHidden
		summarizeBy: none
		sourceColumn: Índice Dia Útil

	/// Indica datas de janeiro a abril de 2025 cujo Faturamento Recebido pode estar incompleto por falta de atendimentos de 2024, considerando o prazo contratual máximo de 120 dias. Não garante a integridade de outros períodos nem gera alerta automático nos visuais.
	column 'Recebimento Potencialmente Incompleto'
		dataType: boolean
		formatString: """Sim"";""Sim"";""Não"""
		summarizeBy: none
		sourceColumn: Recebimento Potencialmente Incompleto

	hierarchy 'Ano > Trimestre > Mês > Dia'

		level Ano
			column: Ano

		level Trimestre
			column: Trimestre

		level Mês
			column: Mês

		level Dia
			column: Dia

	partition Calendário = m
		mode: import
		source =
				let
				    // Período: anos completos, incluindo recebimentos previstos.
				    DataInicio = #date(2025, 1, 1),
				    DataFim = #date(2027, 12, 31),
				    Capitalizar = (t as text) as text => Text.Upper(Text.Start(t, 1)) & Text.Middle(t, 1),
				    Feriados = Table.Buffer(Table.Distinct(feriados_rj, {"Data"})),
				    Datas = List.Dates(DataInicio, Duration.Days(DataFim - DataInicio) + 1, #duration(1, 0, 0, 0)),
				    Base = Table.FromList(Datas, Splitter.SplitByNothing(), type table [Data = date]),
				    Ano = Table.AddColumn(Base, "Ano", each Date.Year([Data]), Int64.Type),
				    MesNumero = Table.AddColumn(Ano, "Mês Número", each Date.Month([Data]), Int64.Type),
				    Mes = Table.AddColumn(MesNumero, "Mês", each Capitalizar(Date.MonthName([Data], "pt-BR")), type text),
				    MesAbrev = Table.AddColumn(Mes, "Mês Abrev", each Text.Start([Mês], 3), type text),
				    AnoMesNumero = Table.AddColumn(MesAbrev, "Ano Mês Número", each [Ano] * 100 + [Mês Número], Int64.Type),
				    AnoMes = Table.AddColumn(AnoMesNumero, "Ano Mês", each [Mês Abrev] & "/" & Text.From([Ano]), type text),
				    InicioMes = Table.AddColumn(AnoMes, "Início do Mês", each Date.StartOfMonth([Data]), type date),
				    TrimestreNumero = Table.AddColumn(InicioMes, "Trimestre Número", each Date.QuarterOfYear([Data]), Int64.Type),
				    Trimestre = Table.AddColumn(TrimestreNumero, "Trimestre", each "T" & Text.From([Trimestre Número]), type text),
				    Dia = Table.AddColumn(Trimestre, "Dia", each Date.Day([Data]), Int64.Type),
				    DiaSemanaNumero = Table.AddColumn(Dia, "Dia da Semana Número", each Date.DayOfWeek([Data], Day.Monday) + 1, Int64.Type),
				    DiaSemana = Table.AddColumn(DiaSemanaNumero, "Dia da Semana", each Capitalizar(Date.DayOfWeekName([Data], "pt-BR")), type text),
				    FimSemana = Table.AddColumn(DiaSemana, "Fim de Semana", each [Dia da Semana Número] >= 6, type logical),
				    JuntaFeriados = Table.NestedJoin(FimSemana, {"Data"}, Feriados, {"Data"}, "F", JoinKind.LeftOuter),
				    Feriado = Table.AddColumn(JuntaFeriados, "Feriado", each if Table.IsEmpty([F]) then null else [F]{0}[Feriado], type nullable text),
				    SemJuncao = Table.RemoveColumns(Feriado, {"F"}),
				    EFeriado = Table.AddColumn(SemJuncao, "É Feriado", each [Feriado] <> null, type logical),
				    DiaUtil = Table.AddColumn(EFeriado, "Dia Útil", each not [Fim de Semana] and not [É Feriado], type logical),
				    DiasUteis = List.Buffer(Table.SelectRows(DiaUtil, each [Dia Útil])[Data]),
				    IndiceDiaUtil = Table.AddColumn(DiaUtil, "Índice Dia Útil", each List.Count(List.Select(DiasUteis, (d) => d <= [Data])), Int64.Type),
				    RecebimentoIncompleto = Table.AddColumn(IndiceDiaUtil, "Recebimento Potencialmente Incompleto", each [Data] >= #date(2025, 1, 1) and [Data] <= #date(2025, 4, 30), type logical),
				    Ordenada = Table.Sort(RecebimentoIncompleto, {{"Data", Order.Ascending}})
				in
				    Ordenada

	annotation PBI_ResultType = Table
```

As linhas `isKey` em `Data` e `dataCategory: Time` na tabela **marcam a Calendário como tabela de datas**. Não remova: sem elas, as funções de inteligência de tempo (`DATEADD`, `TOTALYTD`) não funcionam direito.

## Passo 3: relacionamentos com a calendário

Em `relationships.tmdl`:

```tmdl
relationship f_atendimento_Calendario
	fromColumn: f_atendimento.'Data Atendimento'
	toColumn: Calendário.Data

relationship f_atendimento_Calendario_Liberacao
	isActive: false
	fromColumn: f_atendimento.'Data Liberação'
	toColumn: Calendário.Data

relationship f_meta_Calendario
	fromColumn: f_meta.Mês
	toColumn: Calendário.Data
```

- A data da **liberação** fica **inativa**: só entra em medida com `USERELATIONSHIP`.
- `f_meta[Mês]` é sempre o dia 1 do mês. A meta responde por mês e ano, nunca por dia.
- Nunca relacione a coluna `Data/Hora` (com hora) com a calendário.

## Como usar o índice de dias úteis

Dias úteis entre o atendimento e a liberação de um item (em medida ou coluna na fato):

```dax
VAR _IndiceAtendimento = LOOKUPVALUE ( Calendário[Índice Dia Útil], Calendário[Data], f_atendimento[Data Atendimento] )
VAR _IndiceLiberacao = LOOKUPVALUE ( Calendário[Índice Dia Útil], Calendário[Data], f_atendimento[Data Liberação] )
RETURN _IndiceLiberacao - _IndiceAtendimento
```

Se o atendimento foi num sábado, o índice é o da sexta anterior, então a contagem começa na segunda. Laudo pendente (liberação em branco) não entra no cálculo.

## Gate: como entregar

1. Antes de editar, diga o que vai criar, apagar e mudar, arquivo por arquivo, e espere a aprovação.
2. Depois de editar, peça para a pessoa abrir o PBIP no Desktop e conferir:
   - a Calendário aparece com o ícone de tabela de datas e vai de 01/01/2025 a 31/12/2027 (1.095 linhas);
   - **Carnaval 2026** (16 e 17/02) e **Corpus Christi 2026** (04/06) têm `Dia Útil = Não`;
   - **Carnaval 2027** (08 e 09/02) e **Corpus Christi 2027** (27/05) têm `Dia Útil = Não`;
   - `Recebimento Potencialmente Incompleto` é `Sim` em 01/01 e 30/04/2025 e `Não` em 01/05/2025;
   - um visual por `Ano Mês` mostra os meses em ordem (jan, fev, mar…), não em ordem alfabética;
   - `feriados_rj` não aparece mais na lista de tabelas.
3. Peça para conferir o diff no Git e sugira o commit: `modelo: tabela calendário com feriados RJ e dia útil`.
