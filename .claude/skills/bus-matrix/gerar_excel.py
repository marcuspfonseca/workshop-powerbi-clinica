"""Gera Knowledge (Silver)/catalogo-de-medidas.xlsx a partir do CSV e do bus-matrix.md.

O CSV é a fonte da verdade (tem diff no Git). O Excel é a versão de leitura para o
negócio: nunca edite o .xlsx à mão, rode este script de novo depois de cada mudança.

Uso, na raiz do repositório:
    python .claude/skills/bus-matrix/gerar_excel.py
"""
import csv
import re
import sys
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

RAIZ = Path(__file__).resolve().parents[3]
PASTA = RAIZ / "Knowledge (Silver)"
CSV = PASTA / "catalogo-de-medidas.csv"
BUS = PASTA / "bus-matrix.md"
SAIDA = PASTA / "catalogo-de-medidas.xlsx"

FONTE = "Arial"
AZUL = "1F3864"
COR_STATUS = {
    "Pendente": "FFE699",
    "Aprovada": "C6EFCE",
    "Criada": "BDD7EE",
    "Validada": "A9D08E",
}
BORDA = Border(*(Side(style="thin", color="BFBFBF"),) * 4)

# Aba "Medidas": a visão do negócio, sem DAX nem nomes de coluna
COLUNAS_NEGOCIO = [
    ("ID", 7), ("Medida", 30), ("Página", 24), ("Definição de negócio", 50),
    ("Pergunta de negócio", 38), ("Cálculo", 50), ("Filtros e exceções", 42),
    ("Dono", 9), ("Status", 11), ("Valor de referência", 22), ("Observações", 60),
]
COLUNAS_PENDENCIAS = [
    ("ID", 7), ("Medida", 30), ("Página", 24), ("Dono", 9), ("Status", 11),
    ("Motivo", 22), ("Observações", 80),
]


def ler_catalogo():
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    if not linhas:
        sys.exit(f"{CSV} está vazio")
    return list(linhas[0].keys()), linhas


def ler_bus_matrix():
    """Lê a tabela da seção '## 2. A matriz' do bus-matrix.md."""
    if not BUS.exists():
        return []
    texto = BUS.read_text(encoding="utf-8")
    secao = re.search(r"^## 2\..*?$(.*?)^## ", texto, re.S | re.M)
    if not secao:
        return []
    tabela = []
    for linha in secao.group(1).splitlines():
        linha = linha.strip()
        if not linha.startswith("|") or re.fullmatch(r"\|[-| :]+\|", linha):
            continue
        tabela.append([c.strip() for c in linha.strip("|").split("|")])
    return tabela


def cabecalho(ws, nomes_larguras, linha=1):
    for i, (nome, largura) in enumerate(nomes_larguras, start=1):
        c = ws.cell(row=linha, column=i, value=nome)
        c.font = Font(name=FONTE, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=AZUL)
        c.alignment = Alignment(vertical="center", wrap_text=True)
        c.border = BORDA
        ws.column_dimensions[get_column_letter(i)].width = largura
    ws.row_dimensions[linha].height = 30


def tabela(ws, colunas, linhas, linha_inicial=2):
    nomes = [n for n, _ in colunas]
    cabecalho(ws, colunas, linha_inicial - 1)
    for r, item in enumerate(linhas, start=linha_inicial):
        for c, nome in enumerate(nomes, start=1):
            cel = ws.cell(row=r, column=c, value=item.get(nome, ""))
            cel.font = Font(name=FONTE, size=10, bold=(nome == "Medida"))
            cel.alignment = Alignment(vertical="top", wrap_text=True)
            cel.border = BORDA
            if nome == "Status" and item.get(nome) in COR_STATUS:
                cel.fill = PatternFill("solid", fgColor=COR_STATUS[item[nome]])
    ultima = linha_inicial + len(linhas) - 1
    ws.auto_filter.ref = f"A{linha_inicial - 1}:{get_column_letter(len(nomes))}{max(ultima, linha_inicial)}"
    ws.freeze_panes = ws.cell(row=linha_inicial, column=3)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f"{linha_inicial - 1}:{linha_inicial - 1}"


def aba_leia_me(ws, linhas):
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 90
    ws["A1"] = "Golden Labs: catálogo de medidas"
    ws["A1"].font = Font(name=FONTE, size=16, bold=True, color=AZUL)
    contagem = {}
    for l in linhas:
        contagem[l["Status"]] = contagem.get(l["Status"], 0) + 1
    info = [
        ("O que é", "A lista de todos os números do painel de gestão: o que cada um significa, "
                    "a pergunta que responde, em que página aparece e quem decide a definição."),
        ("Fonte das regras", "Ata da reunião de diretoria de 14/12/2026 (CEO e CFO)."),
        ("Gerado em", date.today().strftime("%d/%m/%Y")),
        ("Não edite este arquivo", "Ele é gerado a partir de catalogo-de-medidas.csv. Pedidos de mudança "
                                   "vão para a equipe de BI, que atualiza o CSV e gera o Excel de novo."),
        ("", ""),
        ("Abas", ""),
        ("Medidas", "A visão do negócio: definição, pergunta, página, dono e status."),
        ("Pendências", "O que precisa de decisão da diretoria antes de construir."),
        ("Bus matrix", "Quais números podem ser cortados por quais filtros (X = pode, — = não pode)."),
        ("Detalhe técnico", "Todas as colunas do catálogo, incluindo o rascunho DAX. Para a equipe de BI."),
        ("", ""),
        ("Status", "Quantidade"),
    ] + [(s, contagem.get(s, 0)) for s in COR_STATUS] + [("Total", len(linhas))]
    for i, (a, b) in enumerate(info, start=3):
        ws.cell(row=i, column=1, value=a).font = Font(name=FONTE, bold=True)
        cel = ws.cell(row=i, column=2, value=b)
        cel.font = Font(name=FONTE)
        cel.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")
        if a in COR_STATUS:
            ws.cell(row=i, column=1).fill = PatternFill("solid", fgColor=COR_STATUS[a])
    ws.sheet_view.showGridLines = False


def aba_bus_matrix(ws, matriz):
    if not matriz:
        ws["A1"] = "bus-matrix.md não encontrado ou sem a seção '## 2. A matriz'"
        return
    larguras = [24, 16] + [16] * (len(matriz[0]) - 2)
    cabecalho(ws, list(zip(matriz[0], larguras)))
    for r, linha in enumerate(matriz[1:], start=2):
        for c, valor in enumerate(linha, start=1):
            valor = re.sub(r"\s*[¹²³⁴⁵⁶⁷⁸⁹⁰]+", "", valor.replace("**", ""))
            cel = ws.cell(row=r, column=c, value=valor)
            cel.font = Font(name=FONTE, bold=(c == 1))
            cel.border = BORDA
            cel.alignment = Alignment(horizontal="left" if c <= 2 else "center", vertical="center", wrap_text=True)
            if c > 2:
                cel.fill = PatternFill("solid", fgColor="C6EFCE" if valor.startswith("X") else "F2F2F2")
    nota = len(matriz) + 2
    ws.cell(row=nota, column=1, value="X = o número pode ser cortado por esse filtro. — = não pode. "
                                       "Os motivos de cada exceção estão no bus-matrix.md.").font = Font(name=FONTE, italic=True)
    ws.freeze_panes = "B2"


def main():
    colunas, linhas = ler_catalogo()
    wb = Workbook()
    aba_leia_me(wb.active, linhas)
    wb.active.title = "Leia-me"

    tabela(wb.create_sheet("Medidas"), COLUNAS_NEGOCIO, linhas)

    pendencias = []
    for l in linhas:
        motivos = []
        if l["Status"] == "Pendente":
            motivos.append("Definição pendente")
        if "a criar" in l["Observações"].lower():
            motivos.append("Coluna a criar no modelo" if l["Tipo"] == "Coluna calculada"
                           else "Depende de objeto a criar no modelo")
        if motivos:
            pendencias.append({**l, "Motivo": "; ".join(motivos)})
    tabela(wb.create_sheet("Pendências"), COLUNAS_PENDENCIAS, pendencias)

    aba_bus_matrix(wb.create_sheet("Bus matrix"), ler_bus_matrix())

    tabela(wb.create_sheet("Detalhe técnico"), [(c, 45 if c.startswith("DAX") else 22) for c in colunas], linhas)

    wb.save(SAIDA)
    print(f"{SAIDA.relative_to(RAIZ)}: {len(linhas)} medidas, {len(pendencias)} pendências")


if __name__ == "__main__":
    main()
