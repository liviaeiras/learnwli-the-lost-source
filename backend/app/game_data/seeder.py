"""
app/game_data/seeder.py — Popula o banco de dados com os dados iniciais do jogo.

Execute: python -m app.game_data.seeder
(a partir da pasta backend/)
"""

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.models import (
    Item, Monster, Quest, Skill, Location, NPC, CharacterClass as CharClassEnum
)
from app.game_data.seed import ITEMS, MONSTERS, QUESTS, SKILLS, LOCATIONS, NPCS

def seed_database():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    # Limpa dados existentes (para re-seeding)
    for model in [NPC, Quest, Monster, Skill, Item, Location]:
        db.query(model).delete()
    db.commit()

    print("🌱 Iniciando seed do banco de dados...")

    # ── Items
    for data in ITEMS:
        item = Item(**data)
        db.add(item)
    db.commit()
    print(f"  ✅ {len(ITEMS)} itens criados")

    # ── Monsters (resolve drop_table para usar IDs reais)
    import json
    item_map = {i.name: i.id for i in db.query(Item).all()}

    for data in MONSTERS:
        drop_raw = json.loads(data["drop_table"])
        resolved = []
        for drop in drop_raw:
            item_id = item_map.get(drop["item_name"])
            if item_id:
                resolved.append({
                    "item_id": item_id,
                    "chance": drop["chance"],
                    "qty_min": drop.get("qty_min", 1),
                    "qty_max": drop.get("qty_max", 1)
                })
        monster_data = dict(data)
        monster_data["drop_table"] = json.dumps(resolved)
        db.add(Monster(**monster_data))
    db.commit()
    print(f"  ✅ {len(MONSTERS)} monstros criados")

    # ── Skills
    for data in SKILLS:
        db.add(Skill(**data))
    db.commit()
    print(f"  ✅ {len(SKILLS)} habilidades criadas")

    # ── Quests (resolve item_reward_id)
    for data in QUESTS:
        quest_data = dict(data)
        db.add(Quest(**quest_data))
    db.commit()
    print(f"  ✅ {len(QUESTS)} missões criadas")

    # ── Locations
    for data in LOCATIONS:
        db.add(Location(**data))
    db.commit()
    print(f"  ✅ {len(LOCATIONS)} localizações criadas")

    # ── NPCs
    for data in NPCS:
        db.add(NPC(**data))
    db.commit()
    print(f"  ✅ {len(NPCS)} NPCs criados")

    db.close()
    print("\n🎮 Banco de dados populado com sucesso! Que a aventura comece!")

if __name__ == "__main__":
    seed_database()
