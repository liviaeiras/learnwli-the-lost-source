"""
CodeQuest RPG — Backend Entry Point
FastAPI + SQLAlchemy + SQLite

BUG CORRIGIDO:
  - Auto-seed adicionado: se o banco estiver vazio (sem localizações),
    popula automaticamente com todos os dados do jogo.
    Antes, o banco ficava completamente vazio e todas as telas quebravam.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base, SessionLocal
from app.routers import characters, combat, inventory, quests, shop, world, skills, npcs

# ── 1. Cria todas as tabelas (seguro para rodar múltiplas vezes) ──
Base.metadata.create_all(bind=engine)

# ── 2. Auto-seed: popula o banco se estiver vazio ─────────────────
def _auto_seed_if_empty():
    """
    Verifica se o banco está vazio (sem localizações).
    Se estiver, executa o seed inicial automaticamente.
    Isso evita que o jogador veja telas vazias na primeira execução.
    """
    from app.models.models import Location
    db = SessionLocal()
    try:
        count = db.query(Location).count()
        if count == 0:
            print("🌱 Banco de dados vazio detectado. Executando seed inicial...")
            from app.game_data.seeder import seed_database
            seed_database()
            print("✅ Seed concluído! O jogo está pronto para jogar.")
    except Exception as e:
        print(f"⚠️  Erro no seed automático: {e}")
    finally:
        db.close()

_auto_seed_if_empty()

# ── 3. Inicializa a aplicação FastAPI ─────────────────────────────
app = FastAPI(
    title="CodeQuest RPG API",
    description="Backend do RPG educacional CodeQuest",
    version="1.0.0"
)

# ── 4. CORS — permite que o frontend React acesse a API ───────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 5. Registro dos roteadores ────────────────────────────────────
app.include_router(characters.router, prefix="/api/characters", tags=["Characters"])
app.include_router(combat.router,     prefix="/api/combat",     tags=["Combat"])
app.include_router(inventory.router,  prefix="/api/inventory",  tags=["Inventory"])
app.include_router(quests.router,     prefix="/api/quests",     tags=["Quests"])
app.include_router(shop.router,       prefix="/api/shop",       tags=["Shop"])
app.include_router(world.router,      prefix="/api/world",      tags=["World"])
app.include_router(skills.router,     prefix="/api/skills",     tags=["Skills"])
app.include_router(npcs.router,       prefix="/api/npcs",       tags=["NPCs"])


@app.get("/")
def root():
    return {"message": "CodeQuest API is running!", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "ok"}
