from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.core.database import get_db
from backend.models.models import RegistroPonto, Colaborador
from backend.schemas.schemas import PontoCreate, PontoUpdate, PontoOut
from backend.routers.auth import get_current_user

router = APIRouter(prefix="/api/pontos", tags=["Registro de Ponto"])

@router.get("/", response_model=List[PontoOut])
def listar_pontos(
    colaborador_id: Optional[int] = None,
    mes_ref: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    q = db.query(RegistroPonto)
    if colaborador_id:
        q = q.filter(RegistroPonto.colaborador_id == colaborador_id)
    if mes_ref:
        q = q.filter(RegistroPonto.mes_ref == mes_ref)
    return q.order_by(RegistroPonto.data.desc()).all()

@router.post("/", response_model=PontoOut)
def criar_ponto(data: PontoCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    # Evita duplicata: mesmo colaborador no mesmo dia
    existe = db.query(RegistroPonto).filter(
        RegistroPonto.colaborador_id == data.colaborador_id,
        RegistroPonto.data == data.data
    ).first()
    if existe:
        raise HTTPException(status_code=400, detail="Ponto já lançado para este colaborador nesta data")
    p = RegistroPonto(**data.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p

@router.put("/{ponto_id}", response_model=PontoOut)
def editar_ponto(ponto_id: int, data: PontoUpdate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    p = db.query(RegistroPonto).filter(RegistroPonto.id == ponto_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    db.commit()
    db.refresh(p)
    return p

@router.delete("/{ponto_id}")
def excluir_ponto(ponto_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    p = db.query(RegistroPonto).filter(RegistroPonto.id == ponto_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    db.delete(p)
    db.commit()
    return {"message": "Registro excluído"}

@router.get("/resumo/{colaborador_id}/{mes_ref}")
def resumo_ponto_mes(colaborador_id: int, mes_ref: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    pontos = db.query(RegistroPonto).filter(
        RegistroPonto.colaborador_id == colaborador_id,
        RegistroPonto.mes_ref == mes_ref
    ).all()
    return {
        "total_dias": len(pontos),
        "total_horas_normais": sum(p.horas_normais or 0 for p in pontos),
        "total_horas_extras_70": sum(p.horas_extras_70 or 0 for p in pontos),
        "total_horas_noturnas": sum(p.horas_noturnas or 0 for p in pontos),
        "total_faltas": sum(1 for p in pontos if p.falta),
        "total_atestados": sum(1 for p in pontos if p.atestado),
        "total_afastamentos": sum(1 for p in pontos if p.afastamento),
        "total_ferias": sum(1 for p in pontos if p.ferias),
    }
