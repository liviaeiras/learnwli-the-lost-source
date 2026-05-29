"""
app/database.py — Configuração do Banco de Dados

SQLAlchemy com SQLite local.
O arquivo codequest.db é criado automaticamente na primeira execução.

Conceitos ensinados:
  - ORM (Object Relational Mapping)
  - Session pattern para transações
  - Engine e conexão com banco de dados
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# URL de conexão SQLite — arquivo local simples, perfeito para desenvolvimento
DATABASE_URL = "sqlite:///./codequest.db"

# Engine: o núcleo da conexão com o banco
# check_same_thread=False é necessário porque FastAPI usa múltiplas threads
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# SessionLocal: fábrica de sessões — cada requisição recebe sua própria sessão
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base: classe mãe de todos os modelos ORM
Base = declarative_base()


def get_db():
    """
    Dependency Injection do FastAPI.
    Garante que cada request tenha uma sessão de banco isolada
    e que ela seja fechada ao final, mesmo em caso de erro.

    Uso: def minha_rota(db: Session = Depends(get_db))
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
