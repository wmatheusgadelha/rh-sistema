"""
Serviço de exportação da folha em Excel — formato compatível com OMIE.
Gera arquivo com 3 abas: Caju, Adiantamento Dia 20, Saldo Dia 05.
"""
import io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import date


def _estilo_cabecalho(ws, row, cols, cor="1F4E79"):
    fill = PatternFill("solid", fgColor=cor)
    font = Font(color="FFFFFF", bold=True, size=10)
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    for col in range(1, cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border


def _estilo_linha(ws, row, cols, zebra=False):
    fill = PatternFill("solid", fgColor="EBF3FB" if zebra else "FFFFFF")
    border = Border(
        left=Side(style="thin", color="CCCCCC"),
        right=Side(style="thin", color="CCCCCC"),
        top=Side(style="thin", color="CCCCCC"),
        bottom=Side(style="thin", color="CCCCCC"),
    )
    for col in range(1, cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = fill
        cell.border = border
        cell.alignment = Alignment(vertical="center")


def gerar_excel_folha(pagamentos: list, mes_ref: str, colaboradores_map: dict) -> bytes:
    """
    pagamentos: lista de FolhaPagamento ORM objects
    colaboradores_map: {colab_id: Colaborador ORM object}
    Retorna bytes do arquivo .xlsx
    """
    wb = Workbook()

    # Remove aba padrão
    wb.remove(wb.active)

    # ─── ABA CAJU ─────────────────────────────────────────────────────────────
    ws_caju = wb.create_sheet("Cartão Caju")
    _aba_caju(ws_caju, pagamentos, colaboradores_map, mes_ref)

    # ─── ABA ADIANTAMENTO DIA 20 ──────────────────────────────────────────────
    ws_adt = wb.create_sheet("Adiantamento Dia 20")
    _aba_adiantamento(ws_adt, pagamentos, colaboradores_map, mes_ref)

    # ─── ABA SALDO DIA 05 ─────────────────────────────────────────────────────
    ws_sal = wb.create_sheet("Saldo Dia 05")
    _aba_saldo(ws_sal, pagamentos, colaboradores_map, mes_ref)

    # ─── ABA RESUMO ───────────────────────────────────────────────────────────
    ws_res = wb.create_sheet("Resumo Folha")
    _aba_resumo(ws_res, pagamentos, colaboradores_map, mes_ref)

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()


def _aba_caju(ws, pagamentos, colab_map, mes_ref):
    ws.column_dimensions["A"].width = 40
    ws.column_dimensions["B"].width = 25
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 15

    # Título
    ws.merge_cells("A1:D1")
    ws["A1"] = f"CARTÃO CAJU — {mes_ref}"
    ws["A1"].font = Font(bold=True, size=12, color="1F4E79")
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[1].height = 25

    # Cabeçalho
    headers = ["Colaborador", "Categoria", "Conta Corrente", "Valor (R$)"]
    for i, h in enumerate(headers, 1):
        ws.cell(row=2, column=i, value=h)
    _estilo_cabecalho(ws, 2, len(headers))
    ws.row_dimensions[2].height = 20

    row = 3
    total = 0.0
    for i, pg in enumerate(pagamentos):
        colab = colab_map.get(pg.colaborador_id)
        if not colab or pg.caju == 0:
            continue
        nome = colab.nome if colab else f"ID {pg.colaborador_id}"
        categoria = "2.327 - Bonus produtividade (C)" if colab.tipo_mo == "MOD" else "3.227 - Bonus produtividade (C)"
        ws.cell(row=row, column=1, value=nome)
        ws.cell(row=row, column=2, value=categoria)
        ws.cell(row=row, column=3, value="01 - BMP Vortx")
        ws.cell(row=row, column=4, value=round(pg.caju, 2))
        ws.cell(row=row, column=4).number_format = '#,##0.00'
        _estilo_linha(ws, row, 4, zebra=(i % 2 == 0))
        total += pg.caju
        row += 1

    # Total
    ws.cell(row=row, column=3, value="TOTAL")
    ws.cell(row=row, column=3).font = Font(bold=True)
    ws.cell(row=row, column=4, value=round(total, 2))
    ws.cell(row=row, column=4).font = Font(bold=True)
    ws.cell(row=row, column=4).number_format = '#,##0.00'


def _aba_adiantamento(ws, pagamentos, colab_map, mes_ref):
    ws.column_dimensions["A"].width = 40
    ws.column_dimensions["B"].width = 35
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 15
    ws.column_dimensions["E"].width = 30

    ws.merge_cells("A1:E1")
    ws["A1"] = f"ADIANTAMENTO SALARIAL — {mes_ref} — Pagamento Dia 20"
    ws["A1"].font = Font(bold=True, size=12, color="1F4E79")
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[1].height = 25

    headers = ["Colaborador", "Categoria", "Conta Corrente", "Valor (R$)", "Observações"]
    for i, h in enumerate(headers, 1):
        ws.cell(row=2, column=i, value=h)
    _estilo_cabecalho(ws, 2, len(headers))
    ws.row_dimensions[2].height = 20

    row = 3
    total = 0.0
    for i, pg in enumerate(pagamentos):
        colab = colab_map.get(pg.colaborador_id)
        if not colab or pg.adiantamento_dia20 == 0:
            continue
        nome = colab.nome if colab else f"ID {pg.colaborador_id}"
        if colab.vinculo == "PJ" or pg.is_pj:
            categoria = "3.202 - Adiantamento Salarial (D)"
        else:
            categoria = "2.302 - Adiantamento Salarial (C)"
        mes_parts = mes_ref.split("-")
        obs = f"Adiantamento 20/{mes_parts[1]}/{mes_parts[0]}" if len(mes_parts) == 2 else f"Adiantamento {mes_ref}"

        ws.cell(row=row, column=1, value=nome)
        ws.cell(row=row, column=2, value=categoria)
        ws.cell(row=row, column=3, value="01 - BMP Vortx")
        ws.cell(row=row, column=4, value=round(pg.adiantamento_dia20, 2))
        ws.cell(row=row, column=4).number_format = '#,##0.00'
        ws.cell(row=row, column=5, value=obs)
        _estilo_linha(ws, row, 5, zebra=(i % 2 == 0))
        total += pg.adiantamento_dia20
        row += 1

    ws.cell(row=row, column=3, value="TOTAL")
    ws.cell(row=row, column=3).font = Font(bold=True)
    ws.cell(row=row, column=4, value=round(total, 2))
    ws.cell(row=row, column=4).font = Font(bold=True)
    ws.cell(row=row, column=4).number_format = '#,##0.00'


def _aba_saldo(ws, pagamentos, colab_map, mes_ref):
    ws.column_dimensions["A"].width = 40
    ws.column_dimensions["B"].width = 30
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 15
    ws.column_dimensions["E"].width = 30

    mes_parts = mes_ref.split("-")
    mes_seguinte = str(int(mes_parts[1]) % 12 + 1).zfill(2)
    ano_seguinte = mes_parts[0] if int(mes_parts[1]) < 12 else str(int(mes_parts[0]) + 1)

    ws.merge_cells("A1:E1")
    ws["A1"] = f"SALDO FOLHA — {mes_ref} — Pagamento Dia 05/{mes_seguinte}/{ano_seguinte}"
    ws["A1"].font = Font(bold=True, size=12, color="1F4E79")
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[1].height = 25

    headers = ["Colaborador", "Categoria", "Conta Corrente", "Valor (R$)", "Observações"]
    for i, h in enumerate(headers, 1):
        ws.cell(row=2, column=i, value=h)
    _estilo_cabecalho(ws, 2, len(headers))
    ws.row_dimensions[2].height = 20

    row = 3
    total = 0.0
    for i, pg in enumerate(pagamentos):
        colab = colab_map.get(pg.colaborador_id)
        if not colab or pg.saldo_pagar_dia5 == 0:
            continue
        nome = colab.nome if colab else f"ID {pg.colaborador_id}"
        if colab.vinculo == "PJ" or pg.is_pj:
            categoria = "3.201 - Salarios (D)"
        else:
            categoria = "2.301 - Salarios (C)"
        obs = f"(Salarios {mes_seguinte}/07/{ano_seguinte})"

        ws.cell(row=row, column=1, value=nome)
        ws.cell(row=row, column=2, value=categoria)
        ws.cell(row=row, column=3, value="01 - BMP Vortx")
        ws.cell(row=row, column=4, value=round(pg.saldo_pagar_dia5, 2))
        ws.cell(row=row, column=4).number_format = '#,##0.00'
        ws.cell(row=row, column=5, value=obs)
        _estilo_linha(ws, row, 5, zebra=(i % 2 == 0))
        total += pg.saldo_pagar_dia5
        row += 1

    ws.cell(row=row, column=3, value="TOTAL")
    ws.cell(row=row, column=3).font = Font(bold=True)
    ws.cell(row=row, column=4, value=round(total, 2))
    ws.cell(row=row, column=4).font = Font(bold=True)
    ws.cell(row=row, column=4).number_format = '#,##0.00'


def _aba_resumo(ws, pagamentos, colab_map, mes_ref):
    ws.column_dimensions["A"].width = 5
    ws.column_dimensions["B"].width = 40
    ws.column_dimensions["C"].width = 15
    ws.column_dimensions["D"].width = 15
    ws.column_dimensions["E"].width = 15
    ws.column_dimensions["F"].width = 15
    ws.column_dimensions["G"].width = 15
    ws.column_dimensions["H"].width = 15
    ws.column_dimensions["I"].width = 15
    ws.column_dimensions["J"].width = 15
    ws.column_dimensions["K"].width = 15

    ws.merge_cells("A1:K1")
    ws["A1"] = f"FOLHA DE PAGAMENTO — {mes_ref}"
    ws["A1"].font = Font(bold=True, size=14, color="1F4E79")
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[1].height = 30

    headers = ["#", "Colaborador", "Salário Base", "Variáveis", "Benefícios",
               "Total Proventos", "INSS", "IRRF", "Total Descontos",
               "Adiantamento", "Saldo Dia 05"]
    for i, h in enumerate(headers, 1):
        ws.cell(row=2, column=i, value=h)
    _estilo_cabecalho(ws, 2, len(headers))
    ws.row_dimensions[2].height = 22

    row = 3
    totais = {k: 0.0 for k in ["salario_base", "total_variaveis", "total_beneficios",
                                 "total_proventos", "inss", "irrf", "total_descontos",
                                 "adiantamento_dia20", "saldo_pagar_dia5"]}
    for i, pg in enumerate(pagamentos):
        colab = colab_map.get(pg.colaborador_id)
        nome = colab.nome if colab else f"ID {pg.colaborador_id}"
        vals = [
            i + 1, nome,
            pg.salario_base, pg.total_variaveis, pg.total_beneficios,
            pg.total_proventos, pg.inss, pg.irrf, pg.total_descontos,
            pg.adiantamento_dia20, pg.saldo_pagar_dia5
        ]
        for j, v in enumerate(vals, 1):
            cell = ws.cell(row=row, column=j, value=v)
            if j > 2:
                cell.number_format = '#,##0.00'
        _estilo_linha(ws, row, len(headers), zebra=(i % 2 == 0))

        for k in totais:
            totais[k] += getattr(pg, k, 0.0)
        row += 1

    # Linha de totais
    ws.cell(row=row, column=2, value="TOTAL GERAL")
    ws.cell(row=row, column=2).font = Font(bold=True)
    _estilo_cabecalho(ws, row, len(headers), cor="2E75B6")
    for j, k in enumerate(["salario_base", "total_variaveis", "total_beneficios",
                             "total_proventos", "inss", "irrf", "total_descontos",
                             "adiantamento_dia20", "saldo_pagar_dia5"], 3):
        cell = ws.cell(row=row, column=j, value=round(totais[k], 2))
        cell.number_format = '#,##0.00'
        cell.font = Font(bold=True, color="FFFFFF")
