---
name: tema-relatorio
description: Cria e aplica o tema JSON do relatório Golden Labs (cores, fontes, fundo, bordas e o padrão "rótulo ou eixo, nunca os dois"), registrando-o no PBIR. Use sempre que o pedido envolver tema, identidade visual, cores do relatório, paleta, fontes ou "deixar o relatório com a cara da empresa". Nunca formate visual por visual: a formatação vem do tema.
---

# Tema do relatório: Golden Labs

O relatório do Golden Labs tem uma identidade visual só, e ela mora num arquivo: o tema JSON. Os `visual.json` guardam campos e posição. Cor, fonte, fundo e borda vêm do tema.

- **Nunca formate visual por visual.** Se um visual precisa de cor ou fonte diferente, primeiro pergunte se a mudança não deveria valer para todos (e então vai para o tema).
- **Rótulo ou eixo, nunca os dois.** Linha: eixo e grade, sem rótulo. Coluna e barra: rótulo de dados, sem eixo de valor.
- **Cor tem significado.** Verde (`good`), âmbar (`neutral`) e vermelho (`bad`) são só para bom, atenção e ruim (ex.: % da meta). Nunca como cor de série.
- **Não use logo nem nome de terceiros.** A identidade partiu do site de um laboratório real como referência. No relatório entra só o que é do Golden Labs.

## A identidade (tokens)

Ponto de partida: o site do Laboratório Granato (`laboratoriogranato.com.br`), extraído do CSS (`:root` e `style.css`) e do logo.

| Token | Cor | Origem | Uso no tema |
|---|---|---|---|
| Principal | `#0A7692` | Logo e cor mais usada no CSS | 1ª cor de dados, destaque de tabela, links |
| Escura | `#004D56` | `--cor-escura` | Valores dos cartões, máximo do gradiente |
| Clara | `#E0F7FA` | `--cor-clara` | Mínimo do gradiente, fundo neutro |
| Destaque | `#0EA5E9` → `#0284C7` | `--cor-terciaria` | 3ª cor de dados (escurecida para ter contraste ≥ 3:1 no branco) |
| Texto | `#111827` / `#1F2937` / `#374151` | `--cor-texto`, `--cor-principal`, `--cor-secundaria` | Texto, títulos, rótulos |
| Fundo da página | `#F3F8FA` | Derivado da Principal | Fundo da página; visuais em branco por cima |

**Fontes:** O tema usa **Segoe UI Semibold** (títulos e valores) e **Segoe UI** (texto). Não use outras fontes no tema.

**Paleta de dados (nesta ordem):** `#0A7692` petróleo · `#E07A2E` laranja · `#0284C7` azul · `#004D56` petróleo escuro · `#7A6FBE` violeta · `#6B7280` cinza · `#3FA38C` verde-água · `#A8801A` mostarda. As duas primeiras são opostas de propósito: num gráfico com duas séries (Faturado x Recebido), elas nunca se confundem.

**Cores de sentimento:** `good` `#1A9E6B` · `neutral` `#BF830F` · `bad` `#D64545`. O âmbar era `#C98A12` (2,95:1 no branco) e foi escurecido para passar de 3:1. Toda cor de dados e de sentimento tem contraste ≥ 3:1 no branco; a mais justa é a laranja `#E07A2E` (3,00:1).

O tema pronto está em `golden-labs-tema.json`, nesta pasta.

## Passo 1: mudou a identidade? Extraia de novo

Só faça este passo se pedirem outra identidade (outro site, manual de marca, outra empresa).

1. Baixe o HTML e procure `:root { --cor... }`, `<link rel="stylesheet">` e Google Fonts. Baixe o CSS principal.
2. Conte as cores do CSS (`#hex` e `rgb`) e ache a cor dominante do logo. A cor da marca é a que aparece nos dois.
3. Monte a tabela de tokens acima (Principal, Escura, Clara, Destaque, Texto, Fundo) e **mostre antes de gerar**.
4. Confira o contraste de cada cor de dados contra o fundo branco: **mínimo 3:1**. Se não passar, escureça o tom e diga qual mudou.
5. Fontes: troque fontes da web por Segoe UI (ou outra fonte de sistema) e diga isso.

## Passo 2: gerar o tema

Parta de `golden-labs-tema.json`. Troque só os valores dos tokens. Mantenha a estrutura:

- `dataColors`: 8 cores, a principal primeiro.
- `good` / `neutral` / `bad`: só sentimento.
- `textClasses`: `callout` (valor do cartão), `title`, `header`, `label`.
- `visualStyles`: `*` (título, fundo branco, borda cinza com raio 10, sem sombra), `page` (fundo), e o padrão rótulo **ou** eixo por tipo de gráfico.

## Passo 3: registrar o tema no PBIR

**O Power BI Desktop tem que estar fechado.**

1. Copie o tema para `<Relatório>.Report/StaticResources/RegisteredResources/GoldenLabs.json` (crie a pasta se não existir).
2. Em `definition/report.json`, dentro de `themeCollection`, adicione (mantendo o `baseTheme` como está):

```json
"customTheme": {
  "name": "GoldenLabs.json",
  "reportVersionAtImport": { "visual": "2.15.0", "report": "3.4.0", "page": "2.3.1" },
  "type": "RegisteredResources"
}
```

   Copie o `reportVersionAtImport` do `baseTheme` do próprio arquivo.

3. Em `resourcePackages`, adicione um segundo pacote (sem mexer no `SharedResources`):

```json
{
  "name": "RegisteredResources",
  "type": "RegisteredResources",
  "items": [
    { "name": "GoldenLabs.json", "path": "GoldenLabs.json", "type": "CustomTheme" }
  ]
}
```

   Se já existir um `customTheme`, substitua o antigo e apague o arquivo antigo de `RegisteredResources`.

4. Confira se `report.json` continua um JSON válido. JSON quebrado = relatório em branco.

**Atalho sem editar arquivo:** no Desktop, **Exibir → Temas → Procurar temas** e escolha `golden-labs-tema.json`. Ao salvar, o Desktop grava os mesmos dois trechos acima.

## Passo 4: o gate

1. Mostre o diff: o arquivo novo em `RegisteredResources/` e as mudanças em `report.json`. **Nenhum `visual.json` pode aparecer no diff.**
2. Abra o PBIP no Desktop e confira:
   - [ ] Fundo da página `#F3F8FA`, visuais brancos com borda arredondada
   - [ ] 1ª série dos gráficos em petróleo `#0A7692`
   - [ ] Gráfico de linha com eixo e sem rótulo; coluna/barra com rótulo e sem eixo
   - [ ] Valores dos cartões em petróleo escuro, Segoe UI Semibold
   - [ ] Em **Exibir → Temas**, o tema aparece como "Golden Labs"
3. Commit: `relatorio: tema Golden Labs`.

## Cuidados

- **Formatação no visual vence o tema.** Se um visual não mudou com o tema, procure `objects` ou `visualContainerObjects` no `visual.json` dele e tire a formatação local (fica só o que é conteúdo, como o texto do título).
- **Não edite o tema com o Desktop aberto.** Ao salvar, o Desktop sobrescreve.
- **Uma cor nova é decisão de marca, não do gráfico.** Mude no tema e na tabela de tokens desta skill, nunca só num visual.
