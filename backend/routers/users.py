from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.core.database import get_db
from backend.core.security import get_password_hash
from backend.models.models import RhUser
from backend.schemas.schemas import UserCreate, UserUpdate, UserOut
from backend.routers.auth import get_current_user, require_admin

router = APIRouter(prefix="/api/users", tags=["Usuários"])

@router.get("/", response_model=List[UserOut])
def listar_users(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(RhUser).order_by(RhUser.nome).all()

@router.post("/", response_model=UserOut)
def criar_user(data: UserCreate, db: Session = Depends(get_db), current_user=Depends(require_admin)):
    if db.query(RhUser).filter(RhUser.email == data.email).first():
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")
    user = RhUser(
        nome=data.nome,
        email=data.email,
        hashed_password=get_password_hash(data.senha),
        role=data.role,
        cargo=data.cargo,
        telefone=data.telefone,
        matricula=data.matricula,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.put("/{user_id}", response_model=UserOut)
def editar_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db), current_user=Depends(require_admin)):
    user = db.query(RhUser).filter(RhUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(user, k, v)
    db.commit()
    db.refresh(user)
    return user

@router.delete("/{user_id}")
def desativar_user(user_id: int, db: Session = Depends(get_db), current_user=Depends(require_admin)):
    user = db.query(RhUser).filter(RhUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    user.is_active = False
    db.commit()
    return {"message": "Usuário desativado"}
