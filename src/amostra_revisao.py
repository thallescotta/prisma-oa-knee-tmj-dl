"""Monta a planilha de revisão, pelo autor, das decisões de triagem propostas por IA.

A triagem por título e resumo (T2) foi proposta por um sistema de IA (Claude, Anthropic). A Portaria CAPES
nº 494/2026, art. 3º, parágrafo único, proíbe que uma decisão de avaliação seja tomada exclusivamente por IA.
Por isso, o autor revê:

  Bloco A: todos os registros que passaram na T2 (etapa T3). Pergunta: o registro atende de fato a CI1-CI3?
  Bloco B: uma amostra aleatória estratificada dos excluídos na T2, com 20% de cada critério (no mínimo 8),
           ou todos os registros do critério, quando ele tem menos de 10. Pergunta: o critério de exclusão está certo?
  Bloco C: uma amostra de 20 duplicatas (CE6). Pergunta: é mesmo o mesmo trabalho de uma base anterior?

Regra de ampliação: se o autor discordar de mais de 1 em 10 registros de um critério da amostra (Bloco B),
revê todos os registros desse critério.

A amostra é reprodutível: a semente é fixa, e rodar de novo gera a mesma planilha.

Saída:  data/revisao_triagem.csv (versionado) e data/revisao_triagem.xlsx (para preencher, com listas suspensas)
Uso:    python src/amostra_revisao.py
"""
import csv
import math
import os
import random
from urllib.parse import quote_plus

ROOT = os.path.join(os.path.dirname(__file__), "..")
SEED = 20261221
FRACAO = 0.20
MINIMO = 8
TODOS_ABAIXO_DE = 10
N_DUPLICATAS = 20
T2_CODES = ["CE1", "CE2", "CE3", "CE4", "CE7", "CE8", "CE9", "CE11"]
OPCOES_AUTOR = ["ELEGIVEL", "CE1", "CE2", "CE3", "CE4", "CE6", "CE7", "CE8", "CE9", "CE11", "DUPLICATA_OK", "NAO_E_DUPLICATA", "INCERTO"]


def link(r):
    base, i, titulo = r["base"], r["id"], r["titulo"]
    busca = "https://scholar.google.com/scholar?q=" + quote_plus(titulo)
    if base == "PubMed":
        return f"https://pubmed.ncbi.nlm.nih.gov/{i}/"
    if base == "Europe PMC" and i.startswith("PMID:"):
        return f"https://europepmc.org/article/MED/{i[5:]}"
    if base == "Europe PMC":
        return f"https://europepmc.org/search?query={quote_plus(i)}"
    if base == "IEEE Xplore":
        return f"https://ieeexplore.ieee.org/document/{i}"
    if base == "arXiv":
        return f"https://arxiv.org/abs/{i}"
    if base == "ACM Digital Library":
        return f"https://doi.org/{i}"
    if base == "BVS/LILACS":
        return f"https://pesquisa.bvsalud.org/portal/resource/pt/{i}"
    return busca  # Semantic Scholar, Scopus, SciELO, SBC: busca pelo título


def main():
    with open(os.path.join(ROOT, "data", "screening_decisions.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rng = random.Random(SEED)

    bloco_a = [r for r in rows if r["etapa"] == "T3"]
    bloco_b = []
    for code in T2_CODES:
        grupo = [r for r in rows if r["etapa"] == "T2" and r["decisao"] == code]
        n = len(grupo) if len(grupo) < TODOS_ABAIXO_DE else max(MINIMO, math.ceil(FRACAO * len(grupo)))
        bloco_b += sorted(rng.sample(grupo, n), key=lambda r: (r["base"], r["id"]))
    dup = [r for r in rows if r["decisao"] == "CE6"]
    bloco_c = sorted(rng.sample(dup, N_DUPLICATAS), key=lambda r: (r["base"], r["id"]))

    saida = []
    for bloco, grupo in (("A", bloco_a), ("B", bloco_b), ("C", bloco_c)):
        for r in grupo:
            saida.append({
                "bloco": bloco, "base": r["base"], "id": r["id"], "string": r["string"], "ano": r["ano"],
                "tipo": r["tipo"], "titulo": r["titulo"], "link": link(r),
                "decisao_proposta_ia": "passou na T2" if bloco == "A" else r["decisao"],
                "decisao_final_atual": r["decisao"],
                "decisao_autor": "", "justificativa_autor": "", "data_revisao": "",
            })

    campos = list(saida[0].keys())
    with open(os.path.join(ROOT, "data", "revisao_triagem.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(saida)

    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.worksheet.datavalidation import DataValidation
    except ImportError:
        print("openpyxl não instalado: só o CSV foi gerado (pip install openpyxl para o .xlsx).")
        return
    wb = Workbook()
    ws = wb.active
    ws.title = "revisao"
    ws.append(campos)
    for r in saida:
        ws.append([r[c] for c in campos])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="00407A")
    larguras = {"A": 6, "B": 14, "C": 16, "D": 6, "E": 6, "F": 12, "G": 70, "H": 30, "I": 14, "J": 12, "K": 16, "L": 40, "M": 12}
    for col, w in larguras.items():
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        row[6].alignment = Alignment(wrap_text=True, vertical="top")
        row[7].hyperlink = row[7].value
        row[7].font = Font(color="0563C1", underline="single")
        for c in row[10:13]:
            c.fill = PatternFill("solid", fgColor="FFF2CC")
    dv = DataValidation(type="list", formula1='"' + ",".join(OPCOES_AUTOR) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"K2:K{len(saida) + 1}")
    ws.freeze_panes = "H2"
    ws.auto_filter.ref = ws.dimensions

    ajuda = wb.create_sheet("como_preencher")
    for linha in [
        ["Coluna decisao_autor (amarela), uma opção da lista:"],
        ["Bloco A", "ELEGIVEL se atende a CI1-CI3; senão, o código do critério de exclusão"],
        ["Bloco B", "o código que você aplicaria (igual ao proposto = concorda); ELEGIVEL se não deveria ter sido excluído"],
        ["Bloco C", "DUPLICATA_OK ou NAO_E_DUPLICATA"],
        ["Qualquer bloco", "INCERTO quando o resumo não basta; anote o motivo em justificativa_autor"],
        [],
        ["Critérios (README do repositório):"],
        ["CI1", "Estudo primário com aprendizado profundo que classifica, gradua ou detecta OA (ou achado degenerativo) do joelho ou da ATM"],
        ["CI2", "Joelho: o resumo indica entrada de RM. ATM: qualquer modalidade de imagem"],
        ["CI3", "Publicado entre 2021 e 2026, em inglês ou português"],
        ["CE1", "Revisão, revisão sistemática, meta-análise, bibliometria, editorial, perspectiva ou retratação"],
        ["CE2", "Apenas segmentação, quantificação, reconstrução ou melhoria de imagem"],
        ["CE3", "Outro desfecho ou articulação (progressão, prótese, lesão ligamentar ou meniscal, outra doença)"],
        ["CE4", "Joelho sem RM (radiografia, TC, sensores ou texto clínico)"],
        ["CE6", "Duplicata de registro já identificado numa base anterior"],
        ["CE7", "Trabalho do próprio autor"],
        ["CE8", "Não usa aprendizado profundo"],
        ["CE9", "Não é artigo completo revisado por pares (preprint, tese, resumo de congresso ou parecer)"],
        ["CE11", "Idioma diferente de inglês ou português"],
        [],
        ["Regra de ampliação: discordância em mais de 1 de cada 10 registros de um critério do Bloco B -> rever todos os registros desse critério."],
    ]:
        ajuda.append(linha)
    ajuda.column_dimensions["A"].width = 16
    ajuda.column_dimensions["B"].width = 110
    wb.save(os.path.join(ROOT, "data", "revisao_triagem.xlsx"))

    from collections import Counter
    print("Bloco A:", len(bloco_a), "| Bloco B:", len(bloco_b), dict(Counter(r["decisao"] for r in bloco_b)), "| Bloco C:", len(bloco_c))
    print("Total:", len(saida))


if __name__ == "__main__":
    main()
