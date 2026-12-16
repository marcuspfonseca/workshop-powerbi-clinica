# Golden Labs: contexto do projeto

Leia este arquivo inteiro antes de qualquer tarefa neste repositório. Ele vale para toda conversa, toda etapa e toda ferramenta (Claude Code, GitHub Copilot ou outra).

## O negócio

O **Golden Labs** é um laboratório de análises clínicas do Rio de Janeiro: 9 unidades (Centro, Copacabana, Botafogo, Tijuca, Barra da Tijuca, Méier, Campo Grande, Niterói - Icaraí e **Recreio**, inaugurada em 02/03/2026) mais a **Coleta Domiciliar**, cerca de 60 mil atendimentos por ano, pacientes particulares e de 16 convênios, incluindo o SUS.

**O projeto:** um painel de gestão único em Power BI, para que a diretoria pare de discutir qual planilha está certa.
**Quem pediu:** Henrique Vasconcelos (CEO) e Patrícia Lemos (CFO). **Quem constrói:** Mariana Rocha (BI), com você.
**Fonte das regras:** a reunião de 14/12/2026 (`Transcripts (Raw)/` e `Knowledge (Silver)/`). A ata é a versão aprovada. Se este arquivo e um pedido entrarem em conflito, **pare e pergunte**.

## Regras de ouro

1. **A regra de negócio manda, não o nome da coluna.** Antes de criar qualquer medida, encontre a definição abaixo.
2. **Termo sem definição ou sem qualificador: pergunte.** "Faturamento" sozinho não existe neste projeto. Nunca escolha um conceito por conta própria.
3. **LGPD:** só dado agregado, com no mínimo 10 pacientes por grupo. Nunca liste paciente por linha, nem no relatório, nem nas consultas DAX que você rodar pelo MCP. Para conferir número, use totais.
4. **Nada é "pronto" sem conferência.** Toda etapa termina com um humano conferindo (diff no Git ou número contra a referência).

## Definições aprovadas

| Termo | Regra | Nos dados |
|---|---|---|
| **Atendimento** | Uma visita | `DISTINCTCOUNT(f_atendimento[ID Atendimento])`. Nunca `COUNTROWS`: cada linha é um item |
| **Exames Realizados** | Soma da quantidade, sem as taxas. Quantidade 0 = cancelado | `SUM([Qtde Item])` excluindo `d_procedimento[Setor] = "Atendimento"` |
| **Faturamento Faturado** | Valor cobrado, pela data do atendimento | `SUM(f_atendimento[Valor])` pela data do atendimento. As taxas entram |
| **Faturamento Recebido** | Valor cobrado, pela data do atendimento + prazo de pagamento do convênio | `d_convenio[Prazo de Pagamento (dias)]`. É previsão pelo contrato, não baixa real |
| **Valor** | Sempre o valor cobrado no atendimento | **Nunca** `d_procedimento[Preço Particular (R$)]` × quantidade (+40%) |
| **Ticket Médio** | Faturamento Faturado ÷ Atendimentos | Por visita, não por exame |
| **Crescimento** | Mesmas unidades: só unidades com os dois períodos completos | Recreio fora do comparativo, mostrado como unidade nova. Faturamento ao lado de volume (reajuste de 6% em jan/2026) |
| **Mês aberto** | Comparado até o mesmo dia do mês anterior (e do ano anterior) | Os dados vão até 10/12/2026 |
| **Meta** | Grão mês × unidade. Meta de atendimentos = visitas. Meta de faturamento = faturado | `f_meta` não responde a dia, convênio ou exame. Mês aberto: meta proporcional aos dias úteis decorridos |
| **Unidade** | Onde o atendimento aconteceu | `f_atendimento[ID Unidade]`. A unidade da recepcionista é lotação (volantes no Centro) |
| **Pacientes** | Três conceitos: cadastrados, atendidos, novos | Se o pedido disser só "pacientes", pergunte qual |
| **Paciente Novo** | Data de cadastro no período **e** pelo menos um atendimento no período | Nunca "primeiro atendimento": a base começa em jan/2025 |
| **Faixa Etária** | Idade na data do atendimento: 0-17, 18-39, 40-59, 60+ | Nunca a idade de hoje |
| **Localização** | Sempre Cidade → Bairro | "Centro" existe em 3 cidades |
| **Laudo no Prazo** | Dias úteis entre atendimento e liberação ≤ prazo do exame | Dia útil = seg a sex, fora de `feriados_rj.csv`. Sábado não conta. Pendentes (liberação em branco) fora do %, mas mostrados à parte. Taxas e cancelados não têm laudo. Separar Interno x Apoio |
| **Status do convênio** | Serve para a lista de contratos vigentes | Nunca filtre o histórico por `Status = "Ativo"` (Sol Nascente teve faturamento em 2025) |

## O painel

| Página | Para quem | Conteúdo |
|---|---|---|
| Visão Geral | CEO | Faturado, Atendimentos, Ticket Médio, Pacientes Atendidos e Novos, % da meta; vs mês e ano anterior |
| Financeiro | CFO (só diretoria) | Faturado x Recebido, por convênio e prazo, SUS, taxas, recebíveis futuros |
| Unidades e Metas | Diretoria e gerentes | Realizado x meta, crescimento mesmas unidades |
| Pacientes | Diretoria e marketing | Cadastrados, atendidos, novos, faixa etária, Cidade → Bairro |
| Laudos | Diretoria e operação | % no prazo por setor, Interno x Apoio, pendentes |

Filtros em todas as páginas: período, unidade e convênio. Em todo título, o faturamento aparece com o qualificador (Faturado ou Recebido).

**Fora do escopo:** bot de WhatsApp (fase 2) e acesso por unidade para os gerentes. Se alguém pedir, registre e não construa.

## Critério de aceite

- Faturamento Faturado de 2025 = **R$ 4.237.874,85** (fechamento contábil da CFO). Se não bater, o modelo está errado.
- % de laudos no prazo conferido à mão numa amostra.

## Onde está cada coisa

| Pasta | O que tem |
|---|---|
| `*.csv` | Dados extraídos em 11/12/2026, período 02/01/2025 a 10/12/2026 |
| `Transcripts (Raw)/` | Transcrições cruas das reuniões (bronze) |
| `Knowledge (Silver)/` | Atas e regras aprovadas (silver) |
| `.claude/skills/` | Como fazer: `modelagem-de-dados`, `tabela-calendario`, `bus-matrix`, `medidas-dax` |
