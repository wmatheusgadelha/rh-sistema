from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os

from backend.core.database import engine, Base, SessionLocal
from backend.core.security import get_password_hash
from backend.core.config import settings
from backend.models.models import RhUser, Colaborador, FolhaMes, FolhaEvento, FolhaPagamento, RegistroPonto
from backend.routers import auth, users, colaboradores, pontos, folha, dashboard

# ─── SEED DE DADOS DEMO ───────────────────────────────────────────────────────

def seed_demo(db):
    from datetime import date

    # Usuários
    if not db.query(RhUser).filter(RhUser.email == "admin@rh.com").first():
        users_seed = [
            RhUser(nome="Administrador RH", email="admin@rh.com",
                   hashed_password=get_password_hash("admin123"),
                   role="admin", cargo="Administrador do Sistema"),
            RhUser(nome="Solange Lopes", email="solange@qualimpel.com",
                   hashed_password=get_password_hash("rh2025"),
                   role="gestor", cargo="Analista de Recursos Humanos"),
            RhUser(nome="Gestor RH", email="gestor@rh.com",
                   hashed_password=get_password_hash("gestor123"),
                   role="gestor", cargo="Gestor de RH"),
        ]
        for u in users_seed:
            db.add(u)
        db.flush()

    # Colaboradores da Qualimpel (baseado na folha real)
    if not db.query(Colaborador).first():
        colaboradores_seed = [
            Colaborador(nome="ABEL HEITOR AMADEU LOPES", cpf="465.279.148-81",
                        matricula="45785", cargo="OP DE MAQUINA I", setor="PRODUÇÃO",
                        local="03 - ENVASE", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2195.39, cesta_basica=300.0, aux_transporte=119.0,
                        convenio_odonto=19.99, data_admissao=date(2025, 5, 28), status="ativo"),
            Colaborador(nome="ALYSSON LUIS ORTOLAN", cpf="462.363.568-66",
                        matricula="46125", cargo="AUX DE PRODUÇÃO", setor="PRODUÇÃO",
                        local="03 - ENVASE", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2000.0, cesta_basica=0.0, aux_transporte=119.0,
                        plano_saude=250.0, convenio_odonto=19.99, data_admissao=date(2026, 5, 23), status="ativo"),
            Colaborador(nome="BISMARQUE PEREIRA CARVALHO", cpf="629.031.133-60",
                        matricula="46027", cargo="OP DE EMPILHADEIRA", setor="PRODUÇÃO",
                        local="01 - DRYMIX", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2546.04, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=250.0, convenio_odonto=19.90, data_admissao=date(2026, 1, 29), status="ativo"),
            Colaborador(nome="DARLAN DA SILVA CASTRO", cpf="072.124.045-35",
                        matricula="45190", cargo="OP DE MAQUINA II", setor="PRODUÇÃO",
                        local="03 - ENVASE", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2404.23, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=178.32, convenio_odonto=19.99, data_admissao=date(2023, 9, 19), status="ativo"),
            Colaborador(nome="DAVI DA CUNHA", cpf="321.954.768-00",
                        matricula="45352", cargo="GERENTE ADM", setor="ADM",
                        vinculo="PJ", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=5739.96, aux_moradia=1735.0, cesta_basica=300.0, aux_transporte=119.0,
                        data_admissao=date(2024, 3, 28), status="ativo"),
            Colaborador(nome="DAVIT FERNANDO MOREIRA", cpf="436.419.518-95",
                        matricula="45986", cargo="MANTENTOR INDUSTRIAL", setor="MANUTENÇÃO",
                        vinculo="PJ", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=5000.0, cesta_basica=300.0, aux_transporte=119.0, convenio_odonto=19.99,
                        data_admissao=date(2025, 12, 22), status="ativo"),
            Colaborador(nome="DOUGLAS WILLIAN DA SILVA", cpf="450.076.998-61",
                        matricula="45887", cargo="AUX DE PRODUÇÃO", setor="PRODUÇÃO",
                        local="03 - ENVASE", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2000.0, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=161.82, convenio_odonto=19.99, data_admissao=date(2025, 7, 26), status="ativo"),
            Colaborador(nome="ELINALDO DOS SANTOS MORAES", cpf="703.799.202-04",
                        matricula="45859", cargo="AUX DE PRODUÇÃO", setor="PRODUÇÃO",
                        local="02 - POS-DOSADO", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2000.0, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=363.31, convenio_odonto=19.99, data_admissao=date(2025, 6, 27), status="ativo"),
            Colaborador(nome="EVANDRO JOSE MENEGUINI", cpf="64.047.554/0001-27",
                        matricula="46030", cargo="CONTROLADORIA", setor="ADM",
                        vinculo="PJ", tipo_mo="MOI", tipo_pj_pf="PJ",
                        cnpj="64.047.554/0001-27", salario_base=8000.0,
                        aux_moradia=2000.0, cesta_basica=300.0, aux_transporte=119.0,
                        data_admissao=date(2026, 1, 29), status="ativo"),
            Colaborador(nome="EVELYN CAROLINE DE CARVALHO", cpf="495.867.408-03",
                        matricula="45985", cargo="AUX DE LOGISTICA", setor="LOGISTICA",
                        vinculo="CLT", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=2564.50, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=161.82, convenio_odonto=19.99, data_admissao=date(2025, 12, 22), status="ativo"),
            Colaborador(nome="FRANKLIN RODRIGUES SANTOS JUNIOR", cpf="436.313.818-16",
                        matricula="45785", cargo="AUX DE PRODUÇÃO", setor="PRODUÇÃO",
                        local="03 - ENVASE", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2000.0, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=161.82, convenio_odonto=19.99, data_admissao=date(2025, 5, 28), status="ativo"),
            Colaborador(nome="GUILHERME WILLIAN CORREA PINTO", cpf="449.047.748-17",
                        matricula="45717", cargo="OP DE MAQUINA II", setor="PRODUÇÃO",
                        local="03 - ENVASE", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2404.23, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=138.67, convenio_odonto=19.99, data_admissao=date(2025, 3, 19), status="ativo"),
            Colaborador(nome="JOSE JOAO DOS SANTOS", cpf="633.034.423-04",
                        matricula="45407", cargo="AUX DE PRODUÇÃO I", setor="PRODUÇÃO",
                        local="01 - DRYMIX", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2095.59, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=291.35, convenio_odonto=19.99, data_admissao=date(2024, 8, 15), status="ativo"),
            Colaborador(nome="KATIUSCIA SEVERINO ZOCCAL", cpf="716.704.751-15",
                        matricula="46126", cargo="ASSISTENTE COMERCIAL", setor="ADM",
                        vinculo="CLT", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=2416.70, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=291.35, convenio_odonto=19.99, data_admissao=date(2026, 5, 24), status="ativo"),
            Colaborador(nome="LUCAS HENRIQUE DE CASTRO SANTOS", cpf="472.896.528-78",
                        matricula="45407", cargo="OP DE MAQUINA II", setor="PRODUÇÃO",
                        local="03 - ENVASE", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2404.23, cesta_basica=300.0, aux_transporte=119.0,
                        data_admissao=date(2024, 8, 15), status="afastado"),
            Colaborador(nome="MANOEL BRITO CARDOSO", cpf="024.912.263-40",
                        matricula="43914", cargo="OP DE MAQUINA III", setor="PRODUÇÃO",
                        local="02 - POS-DOSADO", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2665.28, cesta_basica=872.0, aux_transporte=119.0,
                        plano_saude=237.84, convenio_odonto=19.99, data_admissao=date(2020, 4, 7), status="ativo"),
            Colaborador(nome="MARCELA GOMES SANTOS", cpf="468.261.418-50",
                        matricula="46090", cargo="AUX DE QUALIDADE", setor="QUALIDADE",
                        vinculo="CLT", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=2000.0, cesta_basica=300.0, aux_transporte=119.0,
                        data_admissao=date(2026, 3, 13), status="ativo"),
            Colaborador(nome="MATEUS TYRONE CRANCHI", cpf="356.603.428-25",
                        matricula="45170", cargo="GERENTE QUALIDADE", setor="QUALIDADE",
                        vinculo="PJ", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=10000.0, cesta_basica=300.0, aux_transporte=119.0, convenio_odonto=19.99,
                        data_admissao=date(2023, 10, 22), status="ativo"),
            Colaborador(nome="NOELI ROBERTA DA SILVA RIBEIRO", cpf="380.900.848-69",
                        matricula="46139", cargo="AUX DE LIMPEZA", setor="ADM",
                        vinculo="CLT", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=2000.0, aux_transporte=119.0,
                        data_admissao=date(2026, 6, 2), status="ativo"),
            Colaborador(nome="REGINALDO RESENDE DA SILVA", cpf="249.258.138-11",
                        matricula="45748", cargo="AUX DE PRODUÇÃO", setor="PRODUÇÃO",
                        vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2000.0, data_admissao=date(2025, 4, 24), status="ativo"),
            Colaborador(nome="ROSEMEIRE MARIANO GARCIA", cpf="416.284.408-99",
                        matricula="45778", cargo="AUX DE PRODUÇÃO", setor="PRODUÇÃO",
                        local="01 - DRYMIX", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2000.0, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=178.32, convenio_odonto=19.99, data_admissao=date(2025, 5, 15), status="ativo"),
            Colaborador(nome="SIDNEI GREGORIO FERREIRA", cpf="58.054.739/0001-66",
                        cargo="LIDER DE MANUTENÇÃO", setor="MANUTENÇÃO",
                        vinculo="PJ", tipo_mo="MOI", tipo_pj_pf="PJ",
                        cnpj="58.054.739/0001-66", salario_base=10000.0, aux_moradia=2556.52,
                        status="ativo"),
            Colaborador(nome="SIMONE PIRES DINIZ CASTILHO", cpf="346.560.438-50",
                        matricula="45978", cargo="ASSISTENTE DE QUALIDADE", setor="QUALIDADE",
                        vinculo="CLT", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=2374.11, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=237.84, convenio_odonto=19.99, data_admissao=date(2025, 12, 15), status="ativo"),
            Colaborador(nome="SOLANGE DE CASSIA LOPES", cpf="303.551.138-13",
                        matricula="45796", cargo="ANALISTA DE RECURSOS HUMANOS", setor="ADM",
                        vinculo="CLT", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=3132.60, cesta_basica=419.0, aux_transporte=0.0,
                        plano_saude=291.35, convenio_odonto=19.99, data_admissao=date(2025, 5, 5), status="ativo"),
            Colaborador(nome="VANILSON ALVES DE OLIVEIRA", cpf="305.190.768-50",
                        matricula="45748", cargo="OP DE MAQUINA II", setor="PRODUÇÃO",
                        local="03 - ENVASE", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=2404.23, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=291.35, convenio_odonto=19.99, data_admissao=date(2025, 4, 24), status="ativo"),
            Colaborador(nome="WESLEY ANTONIO TEODORO RODRIGUES", cpf="444.043.758-32",
                        matricula="46100", cargo="OP DE EMPILHADEIRA", setor="LOGISTICA",
                        vinculo="CLT", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=2527.75, data_admissao=date(2026, 4, 3), status="ativo"),
            Colaborador(nome="WEVERTON DE PAULO SILVA", cpf="444.778.118-29",
                        matricula="45519", cargo="LIDER DE TURNO III", setor="PRODUÇÃO",
                        local="03 - ENVASE", vinculo="CLT", tipo_mo="MOD", tipo_pj_pf="PF",
                        salario_base=3263.13, cesta_basica=300.0, aux_transporte=119.0,
                        plano_saude=178.32, convenio_odonto=19.99, data_admissao=date(2024, 10, 22), status="ativo"),
            Colaborador(nome="WILLIAN DA SILVA TERRA", cpf="095.481.807-58",
                        matricula="45972", cargo="MANTENTOR INDUSTRIAL", setor="MANUTENÇÃO",
                        vinculo="PJ", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=5000.0, cesta_basica=300.0, aux_transporte=119.0, convenio_odonto=19.99,
                        data_admissao=date(2025, 12, 12), status="ativo"),
            Colaborador(nome="WILLIAN GADELHA DA COSTA", cpf="624.922.172-72",
                        cargo="DIRETOR", setor="DIRETORIA",
                        vinculo="PJ", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=6427.72, aux_moradia=8690.0, caju_extra=2500.0,
                        status="ativo"),
            Colaborador(nome="WILLIAN MATHEUS BORGES GADELHA", cpf="046.589.752-54",
                        cargo="PCP", setor="ADM",
                        vinculo="PJ", tipo_mo="MOI", tipo_pj_pf="PF",
                        salario_base=3000.0, caju_extra=419.0,
                        status="ativo"),
        ]
        for c in colaboradores_seed:
            db.add(c)
        db.flush()

    db.commit()
    print("✅ Seed de dados executado com sucesso")


# ─── LIFESPAN ─────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if os.environ.get("RESET_SEED") == "true":
            print("⚠️  RESET_SEED ativado — recriando tabelas RH...")
            with engine.connect() as conn:
                from sqlalchemy import text
                conn.execute(text("DROP TABLE IF EXISTS rh_folha_pagamentos CASCADE"))
                conn.execute(text("DROP TABLE IF EXISTS rh_folha_eventos CASCADE"))
                conn.execute(text("DROP TABLE IF EXISTS rh_folha_mes CASCADE"))
                conn.execute(text("DROP TABLE IF EXISTS rh_pontos CASCADE"))
                conn.execute(text("DROP TABLE IF EXISTS rh_colaboradores CASCADE"))
                conn.execute(text("DROP TABLE IF EXISTS rh_users CASCADE"))
                conn.commit()
            Base.metadata.create_all(bind=engine)
            print("✅ Tabelas RH recriadas com estrutura atualizada")
        seed_demo(db)
    finally:
        db.close()
    yield


# ─── APP ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="RH — Qualimpel",
    description="Sistema de Recursos Humanos — Qualimpel Indústria Química",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(colaboradores.router)
app.include_router(pontos.router)
app.include_router(folha.router)
app.include_router(dashboard.router)

# Frontend
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
def serve_frontend():
    return FileResponse("frontend/index.html")

@app.get("/health")
def health():
    return {"status": "ok", "sistema": "RH Qualimpel"}
