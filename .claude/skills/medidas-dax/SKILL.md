---
name: medidas-dax
description: Cria as colunas calculadas, as medidas DAX e o grupo de cálculo do Golden Labs pelo MCP do Power BI (powerbi-modeling), a partir do catálogo de medidas (`Knowledge (Silver)/catalogo-de-medidas.csv`). Todas as medidas ficam na tabela `_Medidas`. Valida cada expressão antes de criar, cria em ondas na ordem das dependências e confere os números contra a referência. Use quando o pedido envolver criar, atualizar ou conferir medidas DAX, colunas calculadas, Ticket Médio, % da meta, crescimento, mês anterior, ano anterior ou grupo de cálculo. Nunca escreva DAX que não esteja no catálogo.
---

# Medidas DAX pelo MCP: Golden Labs

O catálogo de medidas é a **fonte da verdade**. Esta skill não inventa medida, não muda regra de negócio e não "melhora" o cálculo por conta própria: ela pega cada linha aprovada do catálogo, valida o DAX no modelo e cria o objeto pelo MCP, com nome, pasta, formato e descrição vindos do catálogo.

Leia o `AGENTS.md` antes de começar. Se o catálogo e o `AGENTS.md` discordarem, **pare e pergunte**.

## Antes de criar

1. **Com MCP, o Power BI Desktop tem que estar aberto**, com o `Golden_labs_gabarito.pbip` carregado e atualizado. O MCP escreve no modelo do Desktop; os arquivos TMDL só mudam quando a pessoa **salva** (Ctrl+S). Não edite os `.tmdl` à mão enquanto o Desktop estiver aberto.
2. **Trabalhe numa branch** (`medidas`, por exemplo), nunca direto na `main`.
3. **Conecte no modelo certo.** `connection_operations` → `ListLocalInstances` e depois `Connect` na instância do `Golden_labs_gabarito`. Se houver mais de um Desktop aberto (o `Gold_labs` dos alunos, por exemplo), confirme com a pessoa qual é o certo. Nunca crie medida no modelo errado.
4. **Leia o catálogo inteiro:** `Knowledge (Silver)/catalogo-de-medidas.csv` (separador `;`, UTF-8 com BOM, aspas duplas dobradas dentro dos campos: `""Atendimento""` é `"Atendimento"`). Nunca leia o `.xlsx`: ele é só a versão de leitura.
5. **Confira o modelo contra o catálogo** pelo MCP (`table_operations`, `column_operations` e `measure_operations` com `List`):
   - toda tabela e coluna de `Colunas usadas` existe com o nome exato (`Calendário` com acento, `'Índice Dia Útil'`, `'Prazo de Pagamento (dias)'`, `'Data de Inauguração'`);
   - o relacionamento `f_atendimento[Data Liberação]` → `Calendário[Data]` existe e está **inativo**;
   - a `Calendário` vai de **01/01/2025 a 31/12/2027** (1.095 linhas). Esse período cobre os recebimentos previstos, que vão até ~09/04/2027, então M04 e M23 funcionam sem estender nada. Confira com uma consulta (`MIN` e `MAX` de `'Calendário'[Data]`). Se não bater, pare: a correção é na skill `tabela-calendario`. As observações de M04 e M23 no catálogo ainda dizem "a Calendário vai até 31/12/2026": estão desatualizadas. Avise a pessoa para corrigir pela skill `bus-matrix`, sem bloquear a criação;
   - quais medidas e colunas do catálogo **já existem**. Você vai **atualizar**, não duplicar.

   Faltou tabela, coluna ou relacionamento: **pare**. A correção é na skill `modelagem-de-dados` ou `tabela-calendario`, não aqui.

## Passo 1: separar o que entra

| Situação no catálogo | O que fazer |
|---|---|
| `Status = Aprovada` | Entra no plano |
| `Status = Pendente` | **Não cria.** Vai para "Preciso da sua confirmação", com a dúvida da coluna `Observações` |
| Medida aprovada que depende de uma pendente | Também espera, e diga por quê |
| Item que não está no catálogo (um "Atual" no grupo de cálculo, uma medida "que seria útil") | Não cria. Sugira incluir no catálogo pela skill `bus-matrix` |

Hoje estão pendentes: **M06** Pacientes Cadastrados, **M17** % Meta Faturamento, **M18** % Meta Atendimentos, **M21** % Taxas no Faturamento Faturado e **M22** % SUS no Faturamento Faturado. Confira no CSV: o status pode ter mudado.

## Passo 2: a tabela de medidas `_Medidas`

Toda medida do Golden Labs fica numa **tabela separada, só de medidas**, chamada `_Medidas`. Não crie medida nas tabelas fato nem nas dimensões. O sublinhado põe a tabela no topo do painel de campos, e a pessoa encontra todas as medidas num lugar só, organizadas pelas pastas do catálogo.

Se `_Medidas` ainda não existir, crie antes da onda 2:

1. `table_operations` → `Create` com uma tabela calculada vazia: nome `_Medidas`, `daxExpression` = `ROW ( "Medidas", BLANK () )`, descrição "Tabela só de medidas. As medidas ficam nas pastas do catálogo de medidas".
2. `column_operations` → `Update` na coluna `Medidas`: `isHidden: true`. Com a única coluna oculta e pelo menos uma medida, o Desktop mostra o ícone de calculadora de tabela de medidas.
3. **Não relacione** `_Medidas` com nenhuma tabela. Ela não filtra nada e não é filtrada.

Se já existir uma tabela de medidas com outro nome, ou medidas do catálogo em outras tabelas, mostre no plano e proponha mover com `measure_operations` → `Move` (mantém o `lineageTag` e não quebra os visuais).

**Exceção:** as colunas calculadas (C01 a C04) **não** vão para `_Medidas`. Coluna é atributo da linha: ficam em `f_atendimento`.

## Passo 3: mapear cada linha para o objeto

| Coluna do catálogo | Vira | Regra |
|---|---|---|
| `ID` | Anotação `CatalogoID` | Rastreabilidade: o `ID` liga a medida no modelo à linha do catálogo |
| `Medida` | Nome do objeto | Exatamente igual, com acento, `%` e maiúsculas. Outras medidas referenciam pelo nome |
| `Tipo` | Onde criar | `Coluna calculada` → `column_operations` em `f_atendimento`. `Medida base` e `Medida derivada` → `measure_operations` em `_Medidas`. `Inteligência de tempo` com `SELECTEDMEASURE()` → item do grupo de cálculo (Passo 6). `Inteligência de tempo` sem `SELECTEDMEASURE()` (M25, M28, M31) → medida normal em `_Medidas` |
| `Tabela fato` | Não decide o destino | Toda medida vai para `_Medidas`. A coluna só diz de onde vêm os dados: use para conferir as colunas usadas |
| `Pasta` | `displayFolder` | Exatamente como está: `Volume`, `Faturamento`, `Pacientes`, `Metas`, `Laudos`, `Crescimento`, `Auxiliar` |
| `Definição de negócio` | `description` | Texto do catálogo, sem reescrever. Aparece no tooltip do painel de campos |
| `Formato` | `formatString` | Copie sem mexer: `#,0`, `\R$ #,0.00`, `0.0%`, `dd/mm/yyyy`. `Herda da medida` ou vazio → sem formato |
| `DAX (rascunho)` | `expression` | Veja o Passo 4 |
| `Filtros e exceções` = "Oculta" | `isHidden: true` | Hoje só a C01 (Idade no Atendimento) |

Colunas calculadas: tipo de dado pelo resultado. C01 e C03 → `int64` com `summarizeBy: none`. C02 → `string`. C04 → `int64` (1 = no prazo, 0 = fora, vazio = sem laudo) com `summarizeBy: none` e o formato `"Sim";"Sim";"Não"`. **Nunca `boolean`:** coluna booleana calculada transforma `BLANK()` em Falso, e taxas, cancelados e pendentes passariam a contar como laudo fora do prazo (o % no prazo cai uns 3 pontos).

## Passo 4: do rascunho ao DAX final

O `DAX (rascunho)` vem numa linha só. Antes de criar:

1. **Desfaça o escape do CSV:** `""0-17""` vira `"0-17"`.
2. **Formate** em várias linhas, um `VAR` por linha, indentação de 4 espaços, funções em maiúsculas. Ninguém confere DAX numa linha só.
3. **Não mude a lógica.** Mesmas funções, mesmos filtros, mesmas variáveis. Se o rascunho estiver errado (erro de sintaxe, coluna com nome diferente, resultado que não bate), **pare e mostre**: a correção vai primeiro para o catálogo, pela skill `bus-matrix`, e só depois para o modelo. O catálogo e o modelo nunca ficam diferentes.
4. **Valide** cada expressão com `dax_query_operations` → `Validate`, antes de criar:

```dax
DEFINE
    MEASURE _Medidas[Ticket Médio] =
        DIVIDE ( [Faturamento Faturado], [Atendimentos] )
EVALUATE
ROW ( "Teste", [Ticket Médio] )
```

Medida que depende de outra ainda não criada: inclua a dependência no mesmo `DEFINE`. Coluna calculada não valida assim: crie, e confira pelo erro que o MCP devolve.

Algumas armadilhas que o catálogo já resolve, e que você **não** deve "corrigir":

- **C01** usa a conta de aniversários, não `DATEDIFF(..., YEAR)` (que conta viradas de ano).
- **M01** é `DISTINCTCOUNT` do ID de atendimento, nunca `COUNTROWS`: cada linha é um item.
- **M03** soma `f_atendimento[Valor]`, nunca preço particular × quantidade, e não filtra `d_convenio[Status]`.
- **M05, M06, M07** devolvem vazio com menos de 10 pacientes (LGPD). Não tire o corte.
- **M10, M11** usam `USERELATIONSHIP` com a data de liberação. M12 fica na data do atendimento.

## Passo 5: criar em ondas, na ordem das dependências

Crie uma fase por vez, com `options.useTransaction: true` (se uma falhar, nada da fase entra). Ao fim de cada fase, rode a conferência dela. Só siga para a próxima se bater.

| Fase | Objetos | Conferência da fase |
|---|---|---|
| 0. Tabela de medidas | `_Medidas` (Passo 2), se ainda não existir | Aparece no topo da lista de campos, com a coluna `Medidas` oculta e sem relacionamento |
| 1. Colunas calculadas | C01 → C02 e C03 → C04 (a ordem importa) | Distribuição de `Faixa Etária` com contagem de atendimentos (4 faixas, sem vazio fora de pacientes sem nascimento). Quantidade de itens com `Laudo no Prazo` verdadeiro, falso e vazio |
| 2. Medidas base | M01, M02, M03, M04, M05, M07, M08, M09, M10, M11, M12, M13 | **M03 de 2025 = R$ 4.237.874,85** (critério de aceite: se não bater, pare). M13 = 10/12/2026. M01 por ano na casa de ~60 mil. M02 maior que M01 |
| 3. Derivadas simples | M14, M19, M20, M23 | M14 na casa de ~R$ 80. M19 entre 0% e 100%. M23 só tem valor depois de 10/12/2026 |
| 4. Metas proporcionais | M15, M16 | Mês fechado: igual à meta cheia (M08, M09). Dezembro/2026: menor que a meta cheia. Por dia: vazio |
| 5. Mesmas unidades | M24, M25, M26, M27, M28, M29, M30, M31, M32, M33 | Em 2026 a Recreio fica fora de M24 e M26 aparece vazio para ela (não infinito). M33 = "Unidade nova" só para a Recreio |
| 6. Grupo de cálculo | T01 a T04 (Passo 6) | Dezembro/2026 compara 1 a 10/12 com 1 a 10/11, não com novembro inteiro |

As faixas "~60 mil" e "~R$ 80" são ordens de grandeza citadas pelo CEO, **não** valores de aceite. Só o M03 de 2025 é aceite.

## Passo 6: o grupo de cálculo Comparação de Período

T01 a T04 usam `SELECTEDMEASURE()`: são itens de um grupo de cálculo, não medidas. Use `calculation_group_operations`:

1. `CreateGroup` com o nome `Comparação de Período`, a coluna `Comparação` e os quatro itens, na ordem T01, T02, T03, T04 (`ordinal` 0 a 3).
2. **Formato:** T02 e T04 levam `formatStringExpression` = `"0.0%"`. T01 e T03 ficam sem formato: herdam o da medida.
3. A descrição de cada item é a `Definição de negócio`; registre o `ID` na anotação `CatalogoID`.
4. Grupo de cálculo liga `discourageImplicitMeasures` no modelo: o painel deixa de somar colunas sozinho. É o comportamento certo para este projeto (o faturamento é medida, não soma automática); avise a pessoa.
5. O catálogo diz que o grupo se aplica a M01, M03, M05, M07, M14, M17 e M18. O grupo não restringe sozinho: aplicado a outra medida, ele calcula do mesmo jeito. Registre a restrição na descrição do grupo e avise que M17 e M18 ainda estão pendentes.

## Regras de conferência (LGPD)

- Toda consulta DAX que você rodar pelo MCP é **agregada**: por ano, mês, unidade, convênio, setor ou faixa. **Nunca** agrupe por `ID Paciente`, nome ou qualquer coluna que identifique uma pessoa, nem com `TOPN` "só para conferir".
- Para conferir colunas calculadas, conte linhas por valor da coluna (`SUMMARIZECOLUMNS` com `COUNTROWS`), nunca liste linhas da fato.
- Mostre os números da conferência numa tabela: **Medida | Filtro | Esperado | Obtido | Bate?**

Exemplo da conferência da onda 2:

```dax
EVALUATE
SUMMARIZECOLUMNS (
    'Calendário'[Ano],
    "Faturamento Faturado", [Faturamento Faturado],
    "Atendimentos", [Atendimentos],
    "Exames Realizados", [Exames Realizados],
    "Laudos Pendentes", [Laudos Pendentes]
)
```

## Gate: como entregar

**Antes de criar**, apresente o plano e espere a aprovação:

1. **Plano:** uma tabela **ID | Nome | Tipo | Tabela | Pasta | Formato | Fase | Já existe?** com tudo que vai ser criado ou atualizado.
2. **Fica de fora:** as pendentes e as que dependem delas, cada uma com o motivo.
3. **Preciso da sua confirmação:** as dúvidas da coluna `Observações` das pendentes, qualquer rascunho com erro e qualquer diferença entre o catálogo e o modelo.

**Durante:** uma fase por vez. Ao fim de cada uma, mostre a tabela de conferência. Se algo não bater, pare e mostre; não siga para a próxima fase.

**Depois de criar:**

1. Peça para a pessoa **salvar no Desktop** (Ctrl+S): é isso que grava os TMDL do PBIP.
2. Peça para conferir o **diff no Git**: as medidas aparecem num arquivo novo, `tables/_Medidas.tmdl`; as colunas calculadas em `tables/f_atendimento.tmdl`; o grupo de cálculo num arquivo novo em `tables/`. Confira se nenhuma medida apareceu fora do catálogo nem em outra tabela além de `_Medidas`.
3. Peça para conferir **um número num visual**: cartão com Faturamento Faturado, filtro Ano = 2025, **R$ 4.237.874,85**.
4. Sugira o commit: `medidas: colunas calculadas, medidas aprovadas e grupo Comparação de Período`.
