"""
Serviço de cálculo da folha de pagamento.
Tabelas INSS e IRRF — ano base 2025.
"""

# ─── TABELA INSS 2025 (alíquotas progressivas) ────────────────────────────────
# Faixas: (limite_superior, aliquota)
FAIXAS_INSS = [
    (1518.00,  0.075),
    (2793.88,  0.09),
    (4190.83,  0.12),
    (8157.41,  0.14),
]
TETO_INSS = 8157.41
ALIQ_MAX_INSS = 0.14

# ─── TABELA IRRF 2025 (tabela progressiva mensal) ─────────────────────────────
# Faixas: (limite_superior, aliquota, deducao)
FAIXAS_IRRF = [
    (2259.20,  0.0,   0.00),
    (2826.65,  0.075, 169.44),
    (3751.05,  0.15,  381.44),
    (4664.68,  0.225, 662.77),
    (float('inf'), 0.275, 896.00),
]

# Dedução por dependente IRRF 2025
DEDUCAO_DEPENDENTE = 189.59

# ─── CÁLCULO INSS (progressivo) ───────────────────────────────────────────────

def calcular_inss(salario_bruto: float) -> float:
    """Calcula INSS com alíquotas progressivas."""
    if salario_bruto <= 0:
        return 0.0

    inss = 0.0
    limite_anterior = 0.0

    for limite, aliquota in FAIXAS_INSS:
        if salario_bruto <= limite_anterior:
            break
        base = min(salario_bruto, limite) - limite_anterior
        inss += base * aliquota
        limite_anterior = limite
        if salario_bruto <= limite:
            break

    return round(inss, 2)


# ─── CÁLCULO IRRF ─────────────────────────────────────────────────────────────

def calcular_irrf(salario_bruto: float, inss: float, num_dependentes: int = 0) -> float:
    """Calcula IRRF sobre base de cálculo (bruto - INSS - dependentes)."""
    base_irrf = salario_bruto - inss - (num_dependentes * DEDUCAO_DEPENDENTE)

    if base_irrf <= 0:
        return 0.0

    for limite, aliquota, deducao in FAIXAS_IRRF:
        if base_irrf <= limite:
            irrf = (base_irrf * aliquota) - deducao
            return round(max(irrf, 0.0), 2)

    return 0.0


# ─── CÁLCULO COMPLETO DO COLABORADOR ─────────────────────────────────────────

def calcular_pagamento_colaborador(
    salario_base: float,
    variaveis: list,       # lista de dicts {tipo, valor}
    beneficios_fixos: dict,
    adiantamento: float = 0.0,
    caju: float = 0.0,
    is_pj: bool = False,
    num_dependentes: int = 0,
) -> dict:
    """
    Retorna dicionário com todos os valores calculados para um colaborador.
    """

    # Separar eventos por tipo
    total_proventos_var = sum(e["valor"] for e in variaveis if e["tipo"] == "provento")
    total_descontos_var = sum(e["valor"] for e in variaveis if e["tipo"] == "desconto")

    # Benefícios fixos
    total_beneficios = (
        beneficios_fixos.get("cesta_basica", 0.0) +
        beneficios_fixos.get("aux_transporte", 0.0) +
        beneficios_fixos.get("aux_moradia", 0.0) +
        beneficios_fixos.get("caju_extra", 0.0)
    )

    # Descontos de benefícios (deduzidos do líquido, não são proventos)
    desconto_plano_saude = beneficios_fixos.get("plano_saude", 0.0)
    desconto_odonto = beneficios_fixos.get("convenio_odonto", 0.0)

    # Bruto para cálculo INSS/IRRF (salário + variáveis de provento)
    salario_bruto = salario_base + total_proventos_var

    if is_pj:
        inss = 0.0
        irrf = 0.0
    else:
        inss = calcular_inss(salario_bruto)
        irrf = calcular_irrf(salario_bruto, inss, num_dependentes)

    # Total proventos (o que entra)
    total_proventos = salario_base + total_proventos_var + total_beneficios

    # Total descontos
    total_descontos = (
        inss +
        irrf +
        desconto_plano_saude +
        desconto_odonto +
        total_descontos_var
    )

    # Líquido
    liquido_total = total_proventos - total_descontos
    saldo_pagar_dia5 = max(liquido_total - adiantamento - caju, 0.0)

    return {
        "salario_base": round(salario_base, 2),
        "total_variaveis": round(total_proventos_var, 2),
        "total_beneficios": round(total_beneficios, 2),
        "total_proventos": round(total_proventos, 2),
        "inss": round(inss, 2),
        "irrf": round(irrf, 2),
        "desconto_plano_saude": round(desconto_plano_saude, 2),
        "desconto_odonto": round(desconto_odonto, 2),
        "outros_descontos": round(total_descontos_var, 2),
        "total_descontos": round(total_descontos, 2),
        "adiantamento_dia20": round(adiantamento, 2),
        "caju": round(caju, 2),
        "liquido_total": round(liquido_total, 2),
        "saldo_pagar_dia5": round(saldo_pagar_dia5, 2),
        "is_pj": is_pj,
    }
