from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.core.database import get_db
from backend.models.models import Colaborador
from backend.schemas.schemas import ColaboradorCreate, ColaboradorUpdate, ColaboradorOut
from backend.routers.auth import get_current_user, require_gestor

router = APIRouter(prefix="/api/colaboradores", tags=["Colaboradores"])

@router.get("/", response_model=List[ColaboradorOut])
def listar_colaboradores(
    status: Optional[str] = None,
    setor: Optional[str] = None,
    vinculo: Optional[str] = None,
    busca: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    q = db.query(Colaborador)
    if status:
        q = q.filter(Colaborador.status == status)
    if setor:
        q = q.filter(Colaborador.setor == setor)
    if vinculo:
        q = q.filter(Colaborador.vinculo == vinculo)
    if busca:
        q = q.filter(
            Colaborador.nome.ilike(f"%{busca}%") |
            Colaborador.cpf.ilike(f"%{busca}%") |
            Colaborador.matricula.ilike(f"%{busca}%")
        )
    return q.order_by(Colaborador.nome).all()

@router.get("/{colab_id}", response_model=ColaboradorOut)
def buscar_colaborador(colab_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    c = db.query(Colaborador).filter(Colaborador.id == colab_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Colaborador não encontrado")
    return c

@router.post("/", response_model=ColaboradorOut)
def criar_colaborador(data: ColaboradorCreate, db: Session = Depends(get_db), current_user=Depends(require_gestor)):
    if db.query(Colaborador).filter(Colaborador.cpf == data.cpf).first():
        raise HTTPException(status_code=400, detail="CPF já cadastrado")
    if data.matricula and db.query(Colaborador).filter(Colaborador.matricula == data.matricula).first():
        raise HTTPException(status_code=400, detail="Matrícula já cadastrada")
    c = Colaborador(**data.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

@router.put("/{colab_id}", response_model=ColaboradorOut)
def editar_colaborador(colab_id: int, data: ColaboradorUpdate, db: Session = Depends(get_db), current_user=Depends(require_gestor)):
    c = db.query(Colaborador).filter(Colaborador.id == colab_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Colaborador não encontrado")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(c, k, v)
    db.commit()
    db.refresh(c)
    return c

@router.delete("/{colab_id}")
def excluir_colaborador(colab_id: int, db: Session = Depends(get_db), current_user=Depends(require_gestor)):
    c = db.query(Colaborador).filter(Colaborador.id == colab_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Colaborador não encontrado")
    c.status = "desligado"
    db.commit()
    return {"message": "Colaborador marcado como desligado"}

@router.get("/setores/lista")
def listar_setores(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    rows = db.query(Colaborador.setor).filter(Colaborador.setor != None).distinct().all()
    return sorted([r[0] for r in rows if r[0]])
