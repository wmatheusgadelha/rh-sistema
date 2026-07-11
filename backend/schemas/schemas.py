from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date, datetime
from enum import Enum

# ─── ENUMS ────────────────────────────────────────────────────────────────────

class RoleEnum(str, Enum):
    admin = "admin"
    gestor = "gestor"
    tecnico = "tecnico"

class VinculoEnum(str, Enum):
    clt = "CLT"
    pj = "PJ"

class TipoMOEnum(str, Enum):
    mod = "MOD"
    moi = "MOI"

class StatusColabEnum(str, Enum):
    ativo = "ativo"
    afastado = "afastado"
    desligado = "desligado"

class StatusFolhaEnum(str, Enum):
    aberta = "aberta"
    fechada = "fechada"
    paga = "paga"

class TipoEventoEnum(str, Enum):
    provento = "provento"
    desconto = "desconto"
    beneficio = "beneficio"
    informativo = "informativo"

# ─── AUTH ─────────────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str
    user: dict

class ChangePassword(BaseModel):
    senha_atual: str
    nova_senha: str

# ─── USUÁRIOS ─────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    role: RoleEnum = RoleEnum.tecnico
    cargo: Optional[str] = None
    telefone: Optional[str] = None
    matricula: Optional[str] = None

class UserUpdate(BaseModel):
    nome: Optional[str] = None
    role: Optional[RoleEnum] = None
    cargo: Optional[str] = None
    telefone: Optional[str] = None
    matricula: Optional[str] = None
    is_active: Optional[bool] = None

class UserOut(BaseModel):
    id: int
    nome: str
    email: str
    role: RoleEnum
    cargo: Optional[str]
    telefone: Optional[str]
    matricula: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# ─── COLABORADORES ────────────────────────────────────────────────────────────

class ColaboradorCreate(BaseModel):
    nome: str
    cpf: str
    rg: Optional[str] = None
    data_nascimento: Optional[date] = None
    estado_civil: Optional[str] = None
    escolaridade: Optional[str] = None
    genero: Optional[str] = None
    nacionalidade: Optional[str] = "Brasileiro(a)"
    telefone: Optional[str] = None
    email: Optional[str] = None
    cep: Optional[str] = None
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    matricula: Optional[str] = None
    cargo: Optional[str] = None
    setor: Optional[str] = None
    local: Optional[str] = None
    cbo: Optional[str] = None
    vinculo: VinculoEnum = VinculoEnum.clt
    tipo_mo: TipoMOEnum = TipoMOEnum.mod
    tipo_pj_pf: Optional[str] = "PF"
    cnpj: Optional[str] = None
    data_admissao: Optional[date] = None
    data_demissao: Optional[date] = None
    salario_base: Optional[float] = 0.0
    cesta_basica: Optional[float] = 0.0
    aux_transporte: Optional[float] = 0.0
    plano_saude: Optional[float] = 0.0
    convenio_odonto: Optional[float] = 0.0
    aux_moradia: Optional[float] = 0.0
    caju_extra: Optional[float] = 0.0
    banco: Optional[str] = None
    agencia: Optional[str] = None
    conta: Optional[str] = None
    tipo_conta: Optional[str] = None
    pix: Optional[str] = None
    status: StatusColabEnum = StatusColabEnum.ativo
    observacoes: Optional[str] = None

class ColaboradorUpdate(ColaboradorCreate):
    nome: Optional[str] = None
    cpf: Optional[str] = None

class ColaboradorOut(BaseModel):
    id: int
    nome: str
    cpf: str
    rg: Optional[str]
    data_nascimento: Optional[date]
    estado_civil: Optional[str]
    escolaridade: Optional[str]
    genero: Optional[str]
    nacionalidade: Optional[str]
    telefone: Optional[str]
    email: Optional[str]
    cep: Optional[str]
    logradouro: Optional[str]
    numero: Optional[str]
    complemento: Optional[str]
    bairro: Optional[str]
    cidade: Optional[str]
    estado: Optional[str]
    matricula: Optional[str]
    cargo: Optional[str]
    setor: Optional[str]
    local: Optional[str]
    cbo: Optional[str]
    vinculo: Optional[VinculoEnum]
    tipo_mo: Optional[TipoMOEnum]
    tipo_pj_pf: Optional[str]
    cnpj: Optional[str]
    data_admissao: Optional[date]
    data_demissao: Optional[date]
    salario_base: Optional[float]
    cesta_basica: Optional[float]
    aux_transporte: Optional[float]
    plano_saude: Optional[float]
    convenio_odonto: Optional[float]
    aux_moradia: Optional[float]
    caju_extra: Optional[float]
    banco: Optional[str]
    agencia: Optional[str]
    conta: Optional[str]
    tipo_conta: Optional[str]
    pix: Optional[str]
    status: Optional[StatusColabEnum]
    observacoes: Optional[str]
    foto_url: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ─── PONTO ────────────────────────────────────────────────────────────────────

class PontoCreate(BaseModel):
    colaborador_id: int
    data: date
    mes_ref: str
    entrada: Optional[str] = None
    saida: Optional[str] = None
    intervalo_min: Optional[int] = 60
    horas_normais: Optional[float] = 0.0
    horas_extras_60: Optional[float] = 0.0
    horas_extras_70: Optional[float] = 0.0
    horas_noturnas: Optional[float] = 0.0
    adicional_noturno: Optional[float] = 0.0
    falta: Optional[bool] = False
    atestado: Optional[bool] = False
    afastamento: Optional[bool] = False
    ferias: Optional[bool] = False
    dsr: Optional[bool] = False
    observacoes: Optional[str] = None

class PontoUpdate(BaseModel):
    entrada: Optional[str] = None
    saida: Optional[str] = None
    intervalo_min: Optional[int] = None
    horas_normais: Optional[float] = None
    horas_extras_60: Optional[float] = None
    horas_extras_70: Optional[float] = None
    horas_noturnas: Optional[float] = None
    adicional_noturno: Optional[float] = None
    falta: Optional[bool] = None
    atestado: Optional[bool] = None
    afastamento: Optional[bool] = None
    ferias: Optional[bool] = None
    dsr: Optional[bool] = None
    observacoes: Optional[str] = None

class PontoOut(BaseModel):
    id: int
    colaborador_id: int
    data: date
    mes_ref: str
    entrada: Optional[str]
    saida: Optional[str]
    intervalo_min: Optional[int]
    horas_normais: Optional[float]
    horas_extras_60: Optional[float]
    horas_extras_70: Optional[float]
    horas_noturnas: Optional[float]
    adicional_noturno: Optional[float]
    falta: Optional[bool]
    atestado: Optional[bool]
    afastamento: Optional[bool]
    ferias: Optional[bool]
    dsr: Optional[bool]
    observacoes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# ─── FOLHA ────────────────────────────────────────────────────────────────────

class FolhaMesCreate(BaseModel):
    mes_ref: str
    descricao: Optional[str] = None

class FolhaMesOut(BaseModel):
    id: int
    mes_ref: str
    descricao: Optional[str]
    status: StatusFolhaEnum
    total_proventos: float
    total_descontos: float
    total_liquido: float
    total_beneficios: float
    created_at: datetime
    fechado_em: Optional[datetime]

    class Config:
        from_attributes = True

class FolhaEventoCreate(BaseModel):
    folha_id: int
    colaborador_id: int
    codigo: Optional[str] = None
    descricao: str
    tipo: TipoEventoEnum
    referencia: Optional[float] = 0.0
    valor: float
    observacoes: Optional[str] = None

class FolhaEventoOut(BaseModel):
    id: int
    folha_id: int
    colaborador_id: int
    codigo: Optional[str]
    descricao: str
    tipo: TipoEventoEnum
    referencia: Optional[float]
    valor: float
    observacoes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class FolhaPagamentoOut(BaseModel):
    id: int
    folha_id: int
    colaborador_id: int
    salario_base: float
    total_variaveis: float
    total_beneficios: float
    total_proventos: float
    inss: float
    irrf: float
    desconto_plano_saude: float
    desconto_odonto: float
    outros_descontos: float
    total_descontos: float
    adiantamento_dia20: float
    caju: float
    liquido_total: float
    saldo_pagar_dia5: float
    is_pj: bool
    observacoes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class AdiantamentoUpdate(BaseModel):
    colaborador_id: int
    adiantamento_dia20: float
    caju: float

# ─── DASHBOARD ────────────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_colaboradores: int
    ativos: int
    afastados: int
    desligados: int
    total_clt: int
    total_pj: int
    total_mod: int
    total_moi: int
    por_setor: dict
    folha_mes_atual: Optional[float]
    folhas_historico: list
