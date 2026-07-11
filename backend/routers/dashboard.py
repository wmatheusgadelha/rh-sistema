from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.core.database import get_db
from backend.models.models import Colaborador, FolhaMes, FolhaPagamento
from backend.routers.auth import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/stats")
def get_stats(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    total = db.query(Colaborador).count()
    ativos = db.query(Colaborador).filter(Colaborador.status == "ativo").count()
    afastados = db.query(Colaborador).filter(Colaborador.status == "afastado").count()
    desligados = db.query(Colaborador).filter(Colaborador.status == "desligado").count()
    total_clt = db.query(Colaborador).filter(Colaborador.vinculo == "CLT", Colaborador.status == "ativo").count()
    total_pj = db.query(Colaborador).filter(Colaborador.vinculo == "PJ", Colaborador.status == "ativo").count()
    total_mod = db.query(Colaborador).filter(Colaborador.tipo_mo == "MOD", Colaborador.status == "ativo").count()
    total_moi = db.query(Colaborador).filter(Colaborador.tipo_mo == "MOI", Colaborador.status == "ativo").count()

    # Por setor
    setores = db.query(Colaborador.setor, func.count(Colaborador.id)).filter(
        Colaborador.status == "ativo", Colaborador.setor != None
    ).group_by(Colaborador.setor).all()
    por_setor = {s: c for s, c in setores if s}

    # Folhas históricas (últimas 6)
    folhas = db.query(FolhaMes).order_by(FolhaMes.mes_ref.desc()).limit(6).all()
    folhas_historico = [
        {"mes_ref": f.mes_ref, "descricao": f.descricao, "status": f.status,
         "total_liquido": f.total_liquido, "total_proventos": f.total_proventos}
        for f in reversed(folhas)
    ]

    folha_mes_atual = folhas[0].total_liquido if folhas else None

    # Por cargo (top 5)
    cargos = db.query(Colaborador.cargo, func.count(Colaborador.id)).filter(
        Colaborador.status == "ativo", Colaborador.cargo != None
    ).group_by(Colaborador.cargo).order_by(func.count(Colaborador.id).desc()).limit(5).all()
    por_cargo = {c: n for c, n in cargos if c}

    return {
        "total_colaboradores": total,
        "ativos": ativos,
        "afastados": afastados,
        "desligados": desligados,
        "total_clt": total_clt,
        "total_pj": total_pj,
        "total_mod": total_mod,
        "total_moi": total_moi,
        "por_setor": por_setor,
        "por_cargo": por_cargo,
        "folha_mes_atual": folha_mes_atual,
        "folhas_historico": folhas_historico,
    }
