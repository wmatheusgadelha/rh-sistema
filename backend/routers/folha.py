from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from backend.core.database import get_db
from backend.models.models import FolhaMes, FolhaEvento, FolhaPagamento, Colaborador
from backend.schemas.schemas import (
    FolhaMesCreate, FolhaMesOut, FolhaEventoCreate, FolhaEventoOut,
    FolhaPagamentoOut, AdiantamentoUpdate
)
from backend.routers.auth import get_current_user, require_gestor
from backend.services.calculo_folha import calcular_pagamento_colaborador
from backend.services.exportacao import gerar_excel_folha

router = APIRouter(prefix="/api/folha", tags=["Folha de Pagamento"])

# ─── FOLHAS (CABEÇALHO) ───────────────────────────────────────────────────────

@router.get("/", response_model=List[FolhaMesOut])
def listar_folhas(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(FolhaMes).order_by(FolhaMes.mes_ref.desc()).all()

@router.post("/", response_model=FolhaMesOut)
def criar_folha(data: FolhaMesCreate, db: Session = Depends(get_db), current_user=Depends(require_gestor)):
    existe = db.query(FolhaMes).filter(FolhaMes.mes_ref == data.mes_ref).first()
    if existe:
        raise HTTPException(status_code=400, detail="Folha para este mês já existe")
    desc = data.descricao or f"Folha {data.mes_ref}"
    folha = FolhaMes(mes_ref=data.mes_ref, descricao=desc, criado_por=current_user.id)
    db.add(folha)
    db.commit()
    db.refresh(folha)
    return folha

@router.get("/{folha_id}", response_model=FolhaMesOut)
def buscar_folha(folha_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    folha = db.query(FolhaMes).filter(FolhaMes.id == folha_id).first()
    if not folha:
        raise HTTPException(status_code=404, detail="Folha não encontrada")
    return folha

@router.delete("/{folha_id}")
def excluir_folha(folha_id: int, db: Session = Depends(get_db), current_user=Depends(require_gestor)):
    folha = db.query(FolhaMes).filter(FolhaMes.id == folha_id).first()
    if not folha:
        raise HTTPException(status_code=404, detail="Folha não encontrada")
    if folha.status == "paga":
        raise HTTPException(status_code=400, detail="Folha já paga não pode ser excluída")
    db.delete(folha)
    db.commit()
    return {"message": "Folha excluída"}

# ─── EVENTOS ──────────────────────────────────────────────────────────────────

@router.get("/{folha_id}/eventos", response_model=List[FolhaEventoOut])
def listar_eventos(folha_id: int, colaborador_id: Optional[int] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(FolhaEvento).filter(FolhaEvento.folha_id == folha_id)
    if colaborador_id:
        q = q.filter(FolhaEvento.colaborador_id == colaborador_id)
    return q.order_by(FolhaEvento.colaborador_id, FolhaEvento.tipo).all()

@router.post("/{folha_id}/eventos", response_model=FolhaEventoOut)
def criar_evento(folha_id: int, data: FolhaEventoCreate, db: Session = Depends(get_db), current_user=Depends(require_gestor)):
    folha = db.query(FolhaMes).filter(FolhaMes.id == folha_id).first()
    if not folha:
        raise HTTPException(status_code=404, detail="Folha não encontrada")
    if folha.status == "fechada" or folha.status == "paga":
        raise HTTPException(status_code=400, detail="Folha fechada, não é possível adicionar eventos")
    data.folha_id = folha_id
    evento = FolhaEvento(**data.model_dump())
    db.add(evento)
    db.commit()
    db.refresh(evento)
    return evento

@router.delete("/{folha_id}/eventos/{evento_id}")
def excluir_evento(folha_id: int, evento_id: int, db: Session = Depends(get_db), current_user=Depends(require_gestor)):
    evento = db.query(FolhaEvento).filter(
        FolhaEvento.id == evento_id,
        FolhaEvento.folha_id == folha_id
    ).first()
    if not evento:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    db.delete(evento)
    db.commit()
    return {"message": "Evento excluído"}

# ─── ADIANTAMENTOS ────────────────────────────────────────────────────────────

@router.post("/{folha_id}/adiantamentos")
def salvar_adiantamentos(
    folha_id: int,
    dados: List[AdiantamentoUpdate],
    db: Session = Depends(get_db),
    current_user=Depends(require_gestor)
):
    folha = db.query(FolhaMes).filter(FolhaMes.id == folha_id).first()
    if not folha:
        raise HTTPException(status_code=404, detail="Folha não encontrada")

    for item in dados:
        pg = db.query(FolhaPagamento).filter(
            FolhaPagamento.folha_id == folha_id,
            FolhaPagamento.colaborador_id == item.colaborador_id
        ).first()
        if pg:
            pg.adiantamento_dia20 = item.adiantamento_dia20
            pg.caju = item.caju
            # Recalcular saldo
            pg.saldo_pagar_dia5 = max(pg.liquido_total - item.adiantamento_dia20 - item.caju, 0.0)
        else:
            # Cria registro básico para armazenar adiantamento
            pg = FolhaPagamento(
                folha_id=folha_id,
                colaborador_id=item.colaborador_id,
                adiantamento_dia20=item.adiantamento_dia20,
                caju=item.caju
            )
            db.add(pg)
    db.commit()
    return {"message": "Adiantamentos salvos"}

# ─── CALCULAR FOLHA ───────────────────────────────────────────────────────────

@router.post("/{folha_id}/calcular")
def calcular_folha(folha_id: int, db: Session = Depends(get_db), current_user=Depends(require_gestor)):
    folha = db.query(FolhaMes).filter(FolhaMes.id == folha_id).first()
    if not folha:
        raise HTTPException(status_code=404, detail="Folha não encontrada")

    # Buscar todos colaboradores ativos
    colaboradores = db.query(Colaborador).filter(Colaborador.status == "ativo").all()
    eventos_folha = db.query(FolhaEvento).filter(FolhaEvento.folha_id == folha_id).all()

    # Agrupar eventos por colaborador
    eventos_por_colab = {}
    for ev in eventos_folha:
        eventos_por_colab.setdefault(ev.colaborador_id, []).append({
            "tipo": ev.tipo,
            "valor": ev.valor,
            "descricao": ev.descricao,
        })

    total_proventos = 0.0
    total_descontos = 0.0
    total_liquido = 0.0
    total_beneficios = 0.0

    for colab in colaboradores:
        variaveis = eventos_por_colab.get(colab.id, [])
        beneficios_fixos = {
            "cesta_basica": colab.cesta_basica or 0,
            "aux_transporte": colab.aux_transporte or 0,
            "plano_saude": colab.plano_saude or 0,
            "convenio_odonto": colab.convenio_odonto or 0,
            "aux_moradia": colab.aux_moradia or 0,
            "caju_extra": colab.caju_extra or 0,
        }

        # Buscar adiantamento já salvo
        pg_existente = db.query(FolhaPagamento).filter(
            FolhaPagamento.folha_id == folha_id,
            FolhaPagamento.colaborador_id == colab.id
        ).first()
        adiantamento = pg_existente.adiantamento_dia20 if pg_existente else 0.0
        caju = pg_existente.caju if pg_existente else (colab.caju_extra or 0.0)

        resultado = calcular_pagamento_colaborador(
            salario_base=colab.salario_base or 0.0,
            variaveis=variaveis,
            beneficios_fixos=beneficios_fixos,
            adiantamento=adiantamento,
            caju=caju,
            is_pj=(colab.vinculo == "PJ"),
        )

        if pg_existente:
            for k, v in resultado.items():
                setattr(pg_existente, k, v)
        else:
            pg = FolhaPagamento(folha_id=folha_id, colaborador_id=colab.id, **resultado)
            db.add(pg)

        total_proventos += resultado["total_proventos"]
        total_descontos += resultado["total_descontos"]
        total_liquido += resultado["liquido_total"]
        total_beneficios += resultado["total_beneficios"]

    # Atualizar totais na folha
    folha.total_proventos = round(total_proventos, 2)
    folha.total_descontos = round(total_descontos, 2)
    folha.total_liquido = round(total_liquido, 2)
    folha.total_beneficios = round(total_beneficios, 2)
    db.commit()

    return {
        "message": "Folha calculada com sucesso",
        "total_colaboradores": len(colaboradores),
        "total_proventos": round(total_proventos, 2),
        "total_descontos": round(total_descontos, 2),
        "total_liquido": round(total_liquido, 2),
    }

# ─── FECHAR FOLHA ─────────────────────────────────────────────────────────────

@router.post("/{folha_id}/fechar")
def fechar_folha(folha_id: int, db: Session = Depends(get_db), current_user=Depends(require_gestor)):
    folha = db.query(FolhaMes).filter(FolhaMes.id == folha_id).first()
    if not folha:
        raise HTTPException(status_code=404, detail="Folha não encontrada")
    folha.status = "fechada"
    folha.fechado_em = datetime.utcnow()
    db.commit()
    return {"message": "Folha fechada"}

@router.post("/{folha_id}/reabrir")
def reabrir_folha(folha_id: int, db: Session = Depends(get_db), current_user=Depends(require_gestor)):
    folha = db.query(FolhaMes).filter(FolhaMes.id == folha_id).first()
    if not folha:
        raise HTTPException(status_code=404, detail="Folha não encontrada")
    if folha.status == "paga":
        raise HTTPException(status_code=400, detail="Folha paga não pode ser reaberta")
    folha.status = "aberta"
    folha.fechado_em = None
    db.commit()
    return {"message": "Folha reaberta"}

# ─── PAGAMENTOS (RESULTADO) ───────────────────────────────────────────────────

@router.get("/{folha_id}/pagamentos", response_model=List[FolhaPagamentoOut])
def listar_pagamentos(folha_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(FolhaPagamento).filter(FolhaPagamento.folha_id == folha_id).all()

# ─── EXPORTAR EXCEL ───────────────────────────────────────────────────────────

@router.get("/{folha_id}/exportar")
def exportar_folha(folha_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    folha = db.query(FolhaMes).filter(FolhaMes.id == folha_id).first()
    if not folha:
        raise HTTPException(status_code=404, detail="Folha não encontrada")

    pagamentos = db.query(FolhaPagamento).filter(FolhaPagamento.folha_id == folha_id).all()
    if not pagamentos:
        raise HTTPException(status_code=400, detail="Folha sem pagamentos calculados. Execute o cálculo primeiro.")

    colaboradores = db.query(Colaborador).all()
    colab_map = {c.id: c for c in colaboradores}

    excel_bytes = gerar_excel_folha(pagamentos, folha.mes_ref, colab_map)

    filename = f"Folha_{folha.mes_ref.replace('-', '_')}.xlsx"
    return Response(
        content=excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
