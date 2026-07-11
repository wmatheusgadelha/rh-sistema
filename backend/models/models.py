from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, Float, Text, Enum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.core.database import Base
import enum

# ─── ENUM TYPES ───────────────────────────────────────────────────────────────

class RoleEnum(str, enum.Enum):
    admin = "admin"
    gestor = "gestor"
    tecnico = "tecnico"

class VinculoEnum(str, enum.Enum):
    clt = "CLT"
    pj = "PJ"

class TipoMOEnum(str, enum.Enum):
    mod = "MOD"
    moi = "MOI"

class StatusColabEnum(str, enum.Enum):
    ativo = "ativo"
    afastado = "afastado"
    desligado = "desligado"

class StatusFolhaEnum(str, enum.Enum):
    aberta = "aberta"
    fechada = "fechada"
    paga = "paga"

class TipoEventoEnum(str, enum.Enum):
    provento = "provento"
    desconto = "desconto"
    beneficio = "beneficio"
    informativo = "informativo"

# ─── USUÁRIOS DO MÓDULO RH ────────────────────────────────────────────────────

class RhUser(Base):
    __tablename__ = "rh_users"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(RoleEnum), default=RoleEnum.tecnico)
    cargo = Column(String(100))
    telefone = Column(String(20))
    matricula = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

# ─── COLABORADORES ────────────────────────────────────────────────────────────

class Colaborador(Base):
    __tablename__ = "rh_colaboradores"

    id = Column(Integer, primary_key=True, index=True)

    # Dados pessoais
    nome = Column(String(150), nullable=False)
    cpf = Column(String(14), unique=True, nullable=False)
    rg = Column(String(20))
    data_nascimento = Column(Date)
    estado_civil = Column(String(20))
    escolaridade = Column(String(50))
    genero = Column(String(20))
    nacionalidade = Column(String(50), default="Brasileiro(a)")

    # Contato
    telefone = Column(String(20))
    email = Column(String(100))

    # Endereço
    cep = Column(String(10))
    logradouro = Column(String(150))
    numero = Column(String(10))
    complemento = Column(String(100))
    bairro = Column(String(100))
    cidade = Column(String(100))
    estado = Column(String(2))

    # Dados profissionais
    matricula = Column(String(20), unique=True)
    cargo = Column(String(100))
    setor = Column(String(100))
    local = Column(String(100))
    cbo = Column(String(20))
    vinculo = Column(Enum(VinculoEnum), default=VinculoEnum.clt)
    tipo_mo = Column(Enum(TipoMOEnum), default=TipoMOEnum.mod)
    tipo_pj_pf = Column(String(2), default="PF")  # PF ou PJ (CNPJ)
    cnpj = Column(String(18))  # só para PJ

    # Dados contratuais
    data_admissao = Column(Date)
    data_demissao = Column(Date)
    salario_base = Column(Float, default=0.0)

    # Benefícios fixos mensais
    cesta_basica = Column(Float, default=0.0)
    aux_transporte = Column(Float, default=0.0)
    plano_saude = Column(Float, default=0.0)
    convenio_odonto = Column(Float, default=0.0)
    aux_moradia = Column(Float, default=0.0)
    caju_extra = Column(Float, default=0.0)

    # Dados bancários / pagamento
    banco = Column(String(100))
    agencia = Column(String(20))
    conta = Column(String(30))
    tipo_conta = Column(String(20))
    pix = Column(String(150))

    # Status
    status = Column(Enum(StatusColabEnum), default=StatusColabEnum.ativo)
    observacoes = Column(Text)
    foto_url = Column(String(500))  # preparado para upload futuro

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relacionamentos
    pontos = relationship("RegistroPonto", back_populates="colaborador", cascade="all, delete-orphan")
    eventos_folha = relationship("FolhaEvento", back_populates="colaborador")
    pagamentos = relationship("FolhaPagamento", back_populates="colaborador")

# ─── REGISTRO DE PONTO ────────────────────────────────────────────────────────

class RegistroPonto(Base):
    __tablename__ = "rh_pontos"

    id = Column(Integer, primary_key=True, index=True)
    colaborador_id = Column(Integer, ForeignKey("rh_colaboradores.id"), nullable=False)
    data = Column(Date, nullable=False)
    mes_ref = Column(String(7))  # ex: "2026-06"

    # Horas do dia
    entrada = Column(String(10))   # ex: "07:00"
    saida = Column(String(10))     # ex: "17:00"
    intervalo_min = Column(Integer, default=60)  # minutos de intervalo

    # Totais calculados/informados
    horas_normais = Column(Float, default=0.0)
    horas_extras_60 = Column(Float, default=0.0)
    horas_extras_70 = Column(Float, default=0.0)
    horas_noturnas = Column(Float, default=0.0)
    adicional_noturno = Column(Float, default=0.0)

    # Ocorrências
    falta = Column(Boolean, default=False)
    atestado = Column(Boolean, default=False)
    afastamento = Column(Boolean, default=False)
    ferias = Column(Boolean, default=False)
    dsr = Column(Boolean, default=False)

    observacoes = Column(String(300))
    arquivo_url = Column(String(500))  # espelho de ponto — habilitado após upgrade Render
    created_at = Column(DateTime, default=datetime.utcnow)

    colaborador = relationship("Colaborador", back_populates="pontos")

# ─── FOLHA DE PAGAMENTO — CABEÇALHO ──────────────────────────────────────────

class FolhaMes(Base):
    __tablename__ = "rh_folha_mes"

    id = Column(Integer, primary_key=True, index=True)
    mes_ref = Column(String(7), nullable=False)  # ex: "2026-06"
    descricao = Column(String(100))              # ex: "Folha Junho 2026"
    status = Column(Enum(StatusFolhaEnum), default=StatusFolhaEnum.aberta)

    # Totais consolidados
    total_proventos = Column(Float, default=0.0)
    total_descontos = Column(Float, default=0.0)
    total_liquido = Column(Float, default=0.0)
    total_beneficios = Column(Float, default=0.0)

    criado_por = Column(Integer)  # rh_users.id
    created_at = Column(DateTime, default=datetime.utcnow)
    fechado_em = Column(DateTime)

    eventos = relationship("FolhaEvento", back_populates="folha", cascade="all, delete-orphan")
    pagamentos = relationship("FolhaPagamento", back_populates="folha", cascade="all, delete-orphan")

# ─── EVENTOS DA FOLHA (lançamentos por colaborador) ───────────────────────────

class FolhaEvento(Base):
    __tablename__ = "rh_folha_eventos"

    id = Column(Integer, primary_key=True, index=True)
    folha_id = Column(Integer, ForeignKey("rh_folha_mes.id"), nullable=False)
    colaborador_id = Column(Integer, ForeignKey("rh_colaboradores.id"), nullable=False)

    # Identificação do evento
    codigo = Column(String(10))       # ex: "203"
    descricao = Column(String(150))   # ex: "HORAS EXTRAS 70%"
    tipo = Column(Enum(TipoEventoEnum), default=TipoEventoEnum.provento)

    # Valores
    referencia = Column(Float, default=0.0)   # horas ou dias
    valor = Column(Float, default=0.0)

    observacoes = Column(String(300))
    created_at = Column(DateTime, default=datetime.utcnow)

    folha = relationship("FolhaMes", back_populates="eventos")
    colaborador = relationship("Colaborador", back_populates="eventos_folha")

# ─── RESULTADO DO CÁLCULO POR COLABORADOR ────────────────────────────────────

class FolhaPagamento(Base):
    __tablename__ = "rh_folha_pagamentos"

    id = Column(Integer, primary_key=True, index=True)
    folha_id = Column(Integer, ForeignKey("rh_folha_mes.id"), nullable=False)
    colaborador_id = Column(Integer, ForeignKey("rh_colaboradores.id"), nullable=False)

    # Proventos
    salario_base = Column(Float, default=0.0)
    total_variaveis = Column(Float, default=0.0)
    total_beneficios = Column(Float, default=0.0)
    total_proventos = Column(Float, default=0.0)

    # Descontos
    inss = Column(Float, default=0.0)
    irrf = Column(Float, default=0.0)
    desconto_plano_saude = Column(Float, default=0.0)
    desconto_odonto = Column(Float, default=0.0)
    outros_descontos = Column(Float, default=0.0)
    total_descontos = Column(Float, default=0.0)

    # Pagamentos
    adiantamento_dia20 = Column(Float, default=0.0)
    caju = Column(Float, default=0.0)
    liquido_total = Column(Float, default=0.0)
    saldo_pagar_dia5 = Column(Float, default=0.0)  # líquido - adiantamento - caju

    # Campos extras (PJ não tem INSS/IRRF)
    is_pj = Column(Boolean, default=False)
    observacoes = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    folha = relationship("FolhaMes", back_populates="pagamentos")
    colaborador = relationship("Colaborador", back_populates="pagamentos")
