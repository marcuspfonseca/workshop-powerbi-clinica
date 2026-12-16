# Bus matrix: Golden Labs

Quais processos de negócio o painel mede, em que grão, e por quais dimensões cada um pode ser cortado. É a base do `catalogo-de-medidas.csv`.

## 1. Processos de negócio e grão

| Processo | Fato | Grão (1 linha =) | Data que posiciona no tempo |
|---|---|---|---|
| Atendimento | `f_atendimento` | 1 item (exame ou taxa) de um atendimento | `Data Atendimento` (relacionamento ativo) |
| Recebimento | `f_atendimento` + `d_convenio[Prazo de Pagamento (dias)]` | 1 item | `Data Atendimento` + prazo do convênio (calculada na medida) |
| Laudo | `f_atendimento` | 1 item com laudo (sem taxas e sem cancelados) | `Data Liberação` (relacionamento inativo, `USERELATIONSHIP`) |
| Meta | `f_meta` | 1 mês × unidade | `Mês` (sempre o dia 1) |
| Cadastro de paciente | `d_paciente` | 1 paciente | `Data de Cadastro` (sem relacionamento, filtro na medida) |

## 2. A matriz

| Processo | Grão | Calendário | Unidade | Paciente | Convênio | Procedimento | Recepcionista |
|---|---|---|---|---|---|---|---|
| Atendimento | Item | X | X ¹ | X | X | X | X ² |
| Recebimento | Item | X (data prevista) ³ | X ¹ | X | X | X | X ² |
| Laudo | Item com laudo | X (data da liberação) ⁴ | X ¹ | X | X | X | X ² |
| Meta | Mês × unidade | X (mês/ano) ⁵ | X | — ⁵ | — ⁵ | — ⁵ | — ⁵ |
| Cadastro de paciente | Paciente | X (data de cadastro) ⁶ | — ⁶ | X ⁷ | — ⁶ | — ⁶ | — ⁶ |

## 3. Notas

1. **Unidade** é onde o atendimento aconteceu: `f_atendimento[ID Unidade]`. Nunca a lotação da recepcionista.
2. **Recepcionista** filtra a fato pelo `ID Recepcionista`. `d_recepcionista[ID Unidade]` é lotação e não leva à unidade: não existe relacionamento entre as duas dimensões (os volantes inflariam o Centro).
3. **Recebimento** não usa o relacionamento de data direto: a medida soma o valor na data do atendimento + prazo do convênio. É previsão pelo contrato, não baixa real. De 01/01 a 30/04/2025 pode estar incompleto (faltam os atendimentos de 2024).
4. **Laudo** usa a data da liberação, pelo relacionamento inativo com `USERELATIONSHIP`. Laudos pendentes (liberação em branco) ficam na data do atendimento, à parte do %.
5. **Meta** só existe por mês × unidade. Não responde a dia, paciente, convênio, procedimento nem recepcionista. No mês aberto, a meta é proporcional aos dias úteis decorridos.
6. **Cadastro de paciente** não tem unidade nem convênio, e a `Data de Cadastro` não tem relacionamento com a `Calendário`: a medida filtra pelo período selecionado.
7. **Faixa etária** é a idade na data do atendimento, uma coluna da fato. Ela corta Atendimento, mas não Cadastro de paciente. Localização é sempre Cidade → Bairro ("Centro" existe em 3 cidades).

**Dimensões conformadas:** `Calendário` e `Unidade` ligam processos diferentes. É por elas que o realizado (Atendimento) se compara com a Meta, sempre no grão da meta.

**LGPD:** toda medida de pacientes devolve vazio com menos de 10 pacientes no grupo.

## 4. Fontes

- `AGENTS.md`, seção "Definições aprovadas" (reunião de 14/12/2026).
- As atas e transcrições citadas no `AGENTS.md` (`Knowledge (Silver)/` e `Transcripts (Raw)/`) **não estão no repositório**. O catálogo foi montado só com o `AGENTS.md` e o modelo semântico.
- Modelo semântico: `Workshop pbi.SemanticModel/definition/`, com os nomes reais de tabelas e colunas.
