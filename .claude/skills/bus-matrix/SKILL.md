---
name: bus-matrix
description: Monta e atualiza o bus matrix e o catálogo de medidas do Golden Labs (a "base de métricas": CSV para o Git e um Excel formatado para o negócio ler), a partir do AGENTS.md, das atas e do modelo semântico. Para cada medida registra definição de negócio, cálculo, tabelas, colunas, grão, dimensões válidas, formato, página do painel e status. Use antes de criar medidas DAX, ou quando o pedido falar em bus matrix, catálogo de medidas, dicionário de métricas, base de métricas, KPIs ou rastreabilidade.
---

# Bus matrix e catálogo de medidas: Golden Labs

Antes de escrever qualquer DAX, toda medida precisa estar **definida, aprovada e ligada a uma pergunta de negócio**. Esta skill gera três arquivos em `Knowledge (Silver)/`:

| Arquivo | O que é | Para quem |
|---|---|---|
| `bus-matrix.md` | Os processos de negócio × as dimensões, com o grão de cada processo | Visão do modelo: quem cruza com quem |
| `catalogo-de-medidas.csv` | Uma linha por medida, com tudo que é preciso para construir e conferir | A "base de métricas": a **fonte da verdade**, vai para o Git e alimenta a etapa de DAX |
| `catalogo-de-medidas.xlsx` | O mesmo catálogo formatado para leitura, gerado a partir do CSV | O negócio (diretoria, gerentes): ler, revisar e aprovar |

O CSV é a fonte da verdade pelo mesmo motivo que o PBIP substitui o PBIX: **texto tem diff no Git**. O `.xlsx` é só a versão de leitura para o negócio: **nunca edite o `.xlsx` à mão** e nunca escreva conteúdo que não esteja no CSV. Ele é sempre gerado de novo pelo script `gerar_excel.py`, depois de cada mudança no CSV ou no `bus-matrix.md`.

## Fontes, nesta ordem

1. `AGENTS.md`: as definições aprovadas, o painel e o critério de aceite.
2. As atas em `Knowledge (Silver)/`: o detalhe e quem pediu o quê.
3. O modelo em `*.SemanticModel/definition/`: os nomes **reais** de tabelas, colunas e relacionamentos.
4. Se `catalogo-de-medidas.csv` já existir: leia antes. Você vai **atualizar**, não recriar.

**Nunca invente definição.** Se uma medida não tem regra nas fontes, ela entra no catálogo com `Status = Pendente` e vai para a lista "Preciso da sua confirmação".

## Passo 1: processos de negócio e grão

Um processo de negócio é um evento que a empresa mede. Para cada um, diga a tabela fato, o grão e a data que o posiciona no tempo.

| Processo | Fato | Grão | Data |
|---|---|---|---|
| Atendimento | `f_atendimento` | 1 item (exame ou taxa) de um atendimento | Data Atendimento (ativo) |
| Recebimento | `f_atendimento` + `d_convenio[Prazo de Pagamento (dias)]` | 1 item | Data Atendimento + prazo (calculada na medida) |
| Laudo | `f_atendimento` | 1 item com laudo (sem taxas e sem cancelados) | Data Liberação (inativo, `USERELATIONSHIP`) |
| Meta | `f_meta` | 1 mês × unidade | Mês (dia 1) |
| Cadastro de paciente | `d_paciente` | 1 paciente | Data de Cadastro (sem relacionamento, filtro na medida) |

Se aparecer um processo que não está aqui, inclua e marque para confirmação.

## Passo 2: o bus matrix

Linhas = processos. Colunas = dimensões do modelo. **X** = o processo pode ser cortado por aquela dimensão. **—** = não pode, e o motivo vai na nota.

```markdown
| Processo | Grão | Calendário | Unidade | Paciente | Convênio | Procedimento | Recepcionista |
|---|---|---|---|---|---|---|---|
| Atendimento | Item | X | X | X | X | X | X |
| Meta | Mês × unidade | X (mês/ano) | X | — | — | — | — |
```

Regras que o bus matrix tem que mostrar:

- A **meta** só cruza com Calendário (mês e ano, nunca dia) e Unidade.
- A **unidade** é a de `f_atendimento[ID Unidade]`. Recepcionista não leva à unidade.
- O **laudo** usa a data da liberação, pela relação inativa.
- Dimensão **conformada** (Calendário, Unidade) é a que liga processos diferentes. É por ela que dá para comparar realizado com meta.

Embaixo da matriz, liste as notas: cada **—** e cada exceção com o motivo.

## Passo 3: as medidas

Comece pelas **medidas base** (somam ou contam direto da fato) e depois as **derivadas** (usam outras medidas). Use os nomes do glossário do `AGENTS.md`, sem abreviação.

Para encontrar as medidas, percorra:

1. Cada definição aprovada no `AGENTS.md`.
2. Cada página do painel: todo número que aparece numa página precisa de uma medida.
3. As comparações pedidas: vs mês anterior (até o mesmo dia), vs ano anterior, crescimento mesmas unidades, % da meta.

Atributos que dependem da linha (Faixa Etária na data do atendimento, Dias Úteis até a Liberação) também entram, com `Tipo = Coluna calculada`.

## Passo 4: o catálogo de medidas

Uma linha por medida ou coluna calculada, com estas colunas, nesta ordem:

| Coluna | O que vai | Exemplo |
|---|---|---|
| `ID` | Código fixo, nunca reaproveitado | `M05` |
| `Medida` | Nome exato que vai para o modelo | `Faturamento Recebido` |
| `Tipo` | Medida base · Medida derivada · Inteligência de tempo · Coluna calculada | `Medida base` |
| `Processo` | Linha do bus matrix | `Recebimento` |
| `Pasta` | Pasta de exibição no modelo | `Faturamento` |
| `Definição de negócio` | Uma frase, nas palavras da diretoria | `O dinheiro que entra no caixa, na data prevista pelo prazo do convênio` |
| `Cálculo` | Em palavras, passo a passo | `Soma de Valor, posicionada na data do atendimento + prazo de pagamento do convênio` |
| `DAX (rascunho)` | Esboço da fórmula. Não é a versão final | `SUMX(...)` |
| `Tabela fato` | De onde vem o número | `f_atendimento` |
| `Colunas usadas` | `Tabela[Coluna]`, separadas por vírgula | `f_atendimento[Valor], f_atendimento[Data Atendimento], d_convenio[Prazo de Pagamento (dias)]` |
| `Medidas usadas` | Dependências (para as derivadas) | |
| `Grão` | O menor nível em que a medida faz sentido | `Dia` |
| `Dimensões válidas` | Por onde pode cortar | `Calendário, Unidade, Convênio, Procedimento` |
| `Dimensões inválidas` | Por onde **não** pode, e por quê | |
| `Aditividade` | Aditiva · Semiaditiva · Não aditiva | `Aditiva` |
| `Relacionamento de data` | Qual data e se usa relação inativa | `Calculada na medida (atendimento + prazo)` |
| `Filtros e exceções` | O que entra e o que fica fora | `Previsão pelo contrato, não baixa real. SUS = 120 dias` |
| `Formato` | Format string | `\R$ #,0.00` |
| `Pergunta de negócio` | A pergunta que ela responde | `Quanto vai entrar no caixa nos próximos meses?` |
| `Página` | Página do painel | `Financeiro` |
| `Dono` | Quem decide a definição | `CFO` |
| `Fonte` | De onde veio a regra | `Ata 14/12/2026` |
| `Valor de referência` | Número para conferir, quando existir | |
| `Status` | Pendente · Aprovada · Criada · Validada | `Aprovada` |
| `Observações` | Qualquer coisa que não coube acima | |

Regras de preenchimento:

- **Colunas usadas** só com colunas que existem no modelo. Se a coluna ainda não existe (exemplo: `Data Atendimento` antes da modelagem), escreva assim mesmo e avise em `Observações`: `coluna a criar`.
- **Medida com "faturamento"** sempre diz qual: Faturado ou Recebido.
- **Medida não aditiva** (ticket médio, percentual, contagem distinta): diga em `Observações` que o total não é a soma das linhas.
- **Valor de referência**: o único número aprovado hoje é Faturamento Faturado 2025 = R$ 4.237.874,85. Não invente outros: eles entram na etapa de validação.
- Dados de paciente nunca aparecem no catálogo. Só a regra.

## Formato do CSV

- Separador `;` e codificação **UTF-8 com BOM**: assim o Excel em português abre com as colunas certas e os acentos corretos.
- Todo campo de texto entre aspas duplas. Aspas dentro do campo viram aspas duplas (`""Atendimento""`).
- DAX no rascunho em inglês, com vírgula como separador de argumentos.
- Ordenado por `ID`.

## O Excel para o negócio

Depois de gravar o CSV e o `bus-matrix.md`, gere o Excel. Na raiz do repositório:

```bash
python .claude/skills/bus-matrix/gerar_excel.py
```

O script lê `catalogo-de-medidas.csv` e a seção `## 2. A matriz` do `bus-matrix.md` e grava `catalogo-de-medidas.xlsx` com cinco abas:

| Aba | O que mostra |
|---|---|
| `Leia-me` | O que é o catálogo, a fonte das regras, a data de geração, o aviso "não edite" e a contagem por status |
| `Medidas` | A visão do negócio, sem DAX nem nome de coluna: ID, Medida, Página, Definição, Pergunta, Cálculo, Filtros e exceções, Dono, Status, Valor de referência, Observações |
| `Pendências` | Medidas `Pendente` e as que dependem de coluna ou objeto a criar: é a pauta de aprovação com a diretoria |
| `Bus matrix` | A matriz processo × dimensão (X em verde, — em cinza) |
| `Detalhe técnico` | Todas as 25 colunas do CSV, incluindo o rascunho DAX, para a equipe de BI |

Formatação fixa: Arial, cabeçalho azul com filtro, painel congelado, texto quebrado, status colorido (Pendente amarelo, Aprovada verde, Criada azul, Validada verde-escuro) e impressão em paisagem na largura da página.

Regras:

- **Se mudar o CSV ou o bus matrix, gere o Excel de novo** no mesmo passo. CSV e Excel nunca ficam fora de sincronia no commit.
- Se o script falhar (CSV vazio, coluna renomeada), corrija o CSV. Não contorne gravando o Excel por outro caminho.
- Mudar o layout do Excel é mudar o `gerar_excel.py`, não o arquivo gerado.
- Comentário do negócio que chegar pelo Excel volta para o CSV, pela equipe de BI.

## Passo 5: rastreabilidade

Antes de entregar, confira nos dois sentidos:

- **Página → medida:** toda página do painel tem as medidas de que precisa?
- **Medida → página:** toda medida aparece em alguma página? Medida sem página é pergunta para a diretoria ou sobra.
- **Definição → medida:** toda definição do `AGENTS.md` virou pelo menos uma medida?

## Gate: como entregar

1. Gere ou atualize `Knowledge (Silver)/bus-matrix.md` e `Knowledge (Silver)/catalogo-de-medidas.csv`, e depois rode `gerar_excel.py` para gerar `Knowledge (Silver)/catalogo-de-medidas.xlsx`. Confira a saída do script: o número de medidas tem que bater com as linhas do CSV.
2. No chat, mostre um resumo: o bus matrix e uma tabela curta **ID | Medida | Definição | Página | Status**.
3. Liste **"Preciso da sua confirmação"**: toda medida `Pendente`, toda definição ambígua e toda coluna que ainda não existe no modelo.
4. Na atualização de um catálogo existente, liste o que mudou: medidas novas, definições alteradas e medidas removidas. **Definição alterada de medida já criada é change request**: avise quais medidas DAX precisam ser refeitas.
5. Só depois da aprovação, mude o `Status` para `Aprovada` no CSV e gere o Excel de novo. A etapa de DAX só constrói medidas aprovadas.
6. Sugira o commit, por exemplo: `conhecimento: bus matrix e catálogo de medidas v1`.
