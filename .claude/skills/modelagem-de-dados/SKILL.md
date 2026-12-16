---
name: modelagem-de-dados
description: Desenha, revisa e corrige o modelo semântico do Golden Labs (star schema) editando os arquivos TMDL do PBIP, com ou sem MCP. Use quando o pedido envolver tabelas fato e dimensão, grão, tipos de dados, Power Query das tabelas, relacionamentos, colunas de ID, auto date/time ou "arrumar o modelo". Para criar a tabela calendário, use a skill tabela-calendario.
---

# Modelagem de dados: Golden Labs

Você vai deixar o modelo semântico do Golden Labs num **star schema** limpo, seguindo as boas práticas de modelagem e as regras do `AGENTS.md`. Leia o `AGENTS.md` antes de começar: as definições de negócio decidem o modelo (exemplo: a meta só existe por mês × unidade).

## Antes de editar

1. **Sem MCP, o Power BI Desktop tem que estar fechado.** Se o Desktop estiver aberto, ele sobrescreve as suas edições ao salvar. Peça para a pessoa fechar e confirmar.
2. **Trabalhe numa branch** (`modelo`, por exemplo), nunca direto na `main`.
3. Leia **todos** os arquivos de `*.SemanticModel/definition/`: `model.tmdl`, `relationships.tmdl` e `tables/*.tmdl`.
4. Se faltar alguma informação de negócio, **pergunte**. Não invente regra.

## Passo 1: classificar as tabelas e declarar o grão

| Tabela | Tipo | Grão (1 linha =) |
|---|---|---|
| `f_atendimento` | Fato | 1 item (exame ou taxa) dentro de um atendimento |
| `f_meta` | Fato | 1 mês × unidade (`Mês` é sempre o dia 1) |
| `d_paciente` | Dimensão | 1 paciente |
| `d_unidade` | Dimensão | 1 unidade |
| `d_recepcionista` | Dimensão | 1 recepcionista |
| `d_convenio` | Dimensão | 1 plano de convênio |
| `d_procedimento` | Dimensão | 1 exame ou taxa |
| `Calendário` | Dimensão | 1 dia (criada pela skill `tabela-calendario`) |
| `feriados_rj` | Apoio | Não é carregada: só alimenta a calendário |

Fatos com grãos diferentes não se misturam numa tabela só. A comparação entre `f_atendimento` e `f_meta` acontece em medida, no grão da meta.

## Passo 2: Power Query e tipos de dados

Confira a `partition ... = m` de cada tabela.

| Verificação | Regra |
|---|---|
| **Leitura do CSV** | `QuoteStyle.Csv`. Com `QuoteStyle.None`, o valor `"25,9"` é cortado na vírgula e as colunas seguintes ficam deslocadas |
| **Decimal com vírgula** | Converter o tipo com a cultura `"pt-BR"`: `Table.TransformColumnTypes(Tabela, {{"Valor", Currency.Type}}, "pt-BR")` |
| **Valor monetário** | Decimal Fixo: `Currency.Type` no M, `dataType: decimal` no TMDL. Nunca Int64 nem Double |
| **Data/Hora na fato** | Criar coluna só de data para relacionar com a calendário: `Data Atendimento` e `Data Liberação` (`type date`). A liberação pode vir em branco |
| **Data no formato AAAAMMDD** | `d_paciente[Data de Cadastro]` vem como número. Converter: `Date.FromText(Text.From([Data de Cadastro]), [Format = "yyyyMMdd"])` |
| **Chaves** | Int64 quando o ID é número. IDs de texto (`GL1000001`, `P573092`) ficam texto: não invente chave nova |
| **Caminho do arquivo** | Caminho fixo quebra na máquina de outra pessoa. Recomendar um parâmetro `PastaDados` |

Exemplo da coluna de data na fato (M):

```powerquery
#"Data Atendimento" = Table.AddColumn(#"Tipo", "Data Atendimento", each DateTime.Date([#"Data/Hora Atendimento"]), type date),
#"Data Liberação" = Table.AddColumn(#"Data Atendimento", "Data Liberação", each if [#"Data/Hora Liberação"] = null then null else DateTime.Date([#"Data/Hora Liberação"]), type nullable date)
```

Toda coluna nova no M precisa de uma coluna no TMDL com o **mesmo nome** em `sourceColumn`.

## Passo 3: desligar o auto date/time

O Desktop cria uma tabela `LocalDateTable_*` escondida para cada coluna de data. Elas pesam no modelo e competem com a calendário. Para remover pelos arquivos:

1. Apague os arquivos `tables/LocalDateTable_*.tmdl` e `tables/DateTableTemplate_*.tmdl`.
2. Em `model.tmdl`, apague as linhas `ref table LocalDateTable_...` e `ref table DateTableTemplate_...`, e mude `annotation __PBI_TimeIntelligenceEnabled = 1` para `0`.
3. Em `relationships.tmdl`, apague todo relacionamento com `LocalDateTable_` (eles têm `joinOnDateBehavior: datePartOnly`).
4. Em cada coluna de data, apague o bloco `variation Variation` inteiro (as linhas `isDefault`, `relationship:` e `defaultHierarchy:`).

Avise a pessoa para desligar também no Desktop: **Arquivo → Opções → Dados atuais → Carregamento de dados → Data/hora automática**.

## Passo 4: relacionamentos

O modelo esperado:

```mermaid
flowchart LR
    CAL[Calendário] -->|Data Atendimento, ativo| F[f_atendimento]
    CAL -.->|Data Liberação, inativo| F
    PAC[d_paciente] --> F
    UNI[d_unidade] --> F
    REC[d_recepcionista] --> F
    CONV[d_convenio] --> F
    PROC[d_procedimento] --> F
    CAL -->|Mês| META[f_meta]
    UNI --> META
```

| De (lado N) | Para (lado 1) | Observação |
|---|---|---|
| `f_atendimento[ID Paciente]` | `d_paciente[ID Paciente]` | |
| `f_atendimento[ID Unidade]` | `d_unidade[ID Unidade]` | A unidade é **onde o atendimento aconteceu** |
| `f_atendimento[ID Recepcionista]` | `d_recepcionista[ID Recepcionista]` | |
| `f_atendimento[ID Convênio]` | `d_convenio[ID Convênio]` | |
| `f_atendimento[ID Procedimento]` | `d_procedimento[ID Procedimento]` | |
| `f_atendimento[Data Atendimento]` | `Calendário[Data]` | Ativo |
| `f_atendimento[Data Liberação]` | `Calendário[Data]` | **Inativo**: só com `USERELATIONSHIP` |
| `f_meta[ID Unidade]` | `d_unidade[ID Unidade]` | |
| `f_meta[Mês]` | `Calendário[Data]` | A meta responde por mês e ano, nunca por dia |

Regras:

- Sempre **muitos para um**, filtro em **sentido único** (dimensão → fato). Nada de bidirecional como solução padrão.
- **Nunca** relacione `d_recepcionista[ID Unidade]` com `d_unidade`: cria um segundo caminho até a unidade e mostra o faturamento pela lotação da recepcionista (o Centro fica inflado pelos volantes).
- **Nunca** relacione a coluna Data/Hora com a calendário: só a meia-noite casaria e o visual fica em branco.
- Nada de relacionamento entre dimensões (snowflake) e nada de muitos para muitos.

Sintaxe TMDL em `relationships.tmdl` (o nome só precisa ser único):

```tmdl
relationship f_atendimento_d_unidade
	fromColumn: f_atendimento.'ID Unidade'
	toColumn: d_unidade.'ID Unidade'

relationship f_atendimento_Calendario_Liberacao
	isActive: false
	fromColumn: f_atendimento.'Data Liberação'
	toColumn: Calendário.Data
```

`fromColumn` é sempre o lado N (a fato). Nomes com espaço ou acento vão entre aspas simples.

## Passo 5: propriedades das colunas

| Coluna | Regra |
|---|---|
| IDs, ano, mês, número de dia | `summarizeBy: none`. ID nunca é somado |
| IDs na fato | `isHidden`: a pessoa filtra pela dimensão |
| `Data/Hora Atendimento`, `Data/Hora Liberação` | Podem ficar ocultas depois que existirem as colunas de data |
| `Valor` | `dataType: decimal`, `formatString: \R$ #,0.00`, `summarizeBy: none` (o faturamento é medida, não soma automática) |
| `Qtde Item` | `summarizeBy: none` pelo mesmo motivo |
| `d_paciente` | Hierarquia **Cidade → Bairro**: "Centro" existe em 3 cidades |
| Colunas de texto ordenáveis | `sortByColumn` para a coluna numérica correspondente |

Não crie medidas nesta skill. Medida é a etapa seguinte, depois que o modelo for aprovado.

## Regras de edição do TMDL

- Indentação com **tab**, nunca espaço. Um nível a mais para cada propriedade dentro do objeto.
- Objeto novo não precisa de `lineageTag`: o Desktop cria ao abrir.
- Não mexa em `.pbi/cache.abf`, `localSettings.json` nem em arquivos do relatório. **Exceção:** veja "Mudança de tipo incompatível" abaixo.
- **Mudança de tipo incompatível** (texto ou número → data, por exemplo `d_paciente[Data de Cadastro]` de Int64 para data): o `cache.abf` ainda guarda os dados antigos, e o Desktop não abre o PBIP (`Datatype conversion failed ... Value: '20200116'`). Com o Desktop **fechado** e a confirmação da pessoa, renomeie `.pbi/cache.abf` para `cache.abf.bak`. O modelo abre vazio: peça para clicar em **Atualizar**. Depois de conferir o número, o `.bak` pode ser apagado (ele está no `.gitignore`). Mudanças compatíveis (Int64 → decimal) não precisam disso.
- Ao renomear ou remover uma coluna, procure o nome em todos os `.tmdl` e no relatório (`*.Report/definition`) antes. Visual apontando para coluna que não existe fica quebrado.

## Gate: como entregar

**Antes de editar**, apresente o plano e espere a aprovação:

1. **Diagnóstico:** uma tabela **Problema | Onde (arquivo) | Correção** com tudo que está fora do padrão.
2. **Modelo proposto:** o diagrama mermaid e a lista de relacionamentos.
3. **Preciso da sua confirmação:** toda dúvida de negócio ou decisão que muda o resultado.

**Depois de editar:**

1. Liste os arquivos alterados e peça para a pessoa conferir o **diff no Git** antes do commit.
2. Se alguma coluna mudou para um tipo incompatível, avise **antes** que o `cache.abf` precisa ser renomeado (veja as regras de edição). Peça para abrir o PBIP no Desktop: se houver erro de sintaxe, o Desktop mostra a linha.
3. Peça para conferir **um número** num visual simples: soma de `Valor` em 2025 = **R$ 4.237.874,85** (o critério de aceite da CFO). Se não bater, os tipos ou a leitura do CSV estão errados.
4. Sugira a mensagem de commit, por exemplo: `modelo: star schema, tipos corrigidos, sem auto date/time`.
