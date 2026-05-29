"""
app/routers/characters.py — Rotas de Personagem

Gerencia criação, leitura e progressão de personagens.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Character, CharacterClass as CharClassEnum
from app.models.schemas import CharacterCreate, CharacterResponse, AttributeAllocation
from app.game_data.seed import CLASS_STATS

router = APIRouter()


@router.post("/", response_model=CharacterResponse)
def create_character(data: CharacterCreate, db: Session = Depends(get_db)):
    """Cria um novo personagem com stats baseados na classe escolhida."""
    existing = db.query(Character).filter(Character.name == data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Nome já está em uso.")

    stats = CLASS_STATS[data.char_class.value]

    char = Character(
        name=data.name,
        char_class=data.char_class.value,
        strength=stats["strength"],
        intelligence=stats["intelligence"],
        dexterity=stats["dexterity"],
        vitality=stats["vitality"],
        luck=stats["luck"],
        max_hp=stats["max_hp"],
        hp=stats["max_hp"],
        max_mana=stats["max_mana"],
        mana=stats["max_mana"],
        xp_to_next=100
    )
    db.add(char)
    db.commit()
    db.refresh(char)
    return char


@router.get("/", response_model=list[CharacterResponse])
def list_characters(db: Session = Depends(get_db)):
    return db.query(Character).all()


@router.get("/{char_id}", response_model=CharacterResponse)
def get_character(char_id: int, db: Session = Depends(get_db)):
    char = db.query(Character).filter(Character.id == char_id).first()
    if not char:
        raise HTTPException(status_code=404, detail="Personagem não encontrado.")
    return char


@router.post("/{char_id}/allocate-attributes")
def allocate_attributes(char_id: int, alloc: AttributeAllocation, db: Session = Depends(get_db)):
    """Distribui pontos de atributo ganhos ao subir de nível."""
    char = db.query(Character).filter(Character.id == char_id).first()
    if not char:
        raise HTTPException(status_code=404, detail="Personagem não encontrado.")

    total = alloc.strength + alloc.intelligence + alloc.dexterity + alloc.vitality + alloc.luck
    if total > char.attribute_points:
        raise HTTPException(status_code=400, detail="Pontos insuficientes.")

    char.strength += alloc.strength
    char.intelligence += alloc.intelligence
    char.dexterity += alloc.dexterity
    char.vitality += alloc.vitality
    char.luck += alloc.luck
    char.attribute_points -= total

    # Recalcula HP/Mana máximos
    char.max_hp += alloc.vitality * 5
    char.max_mana += alloc.intelligence * 3

    db.commit()
    db.refresh(char)
    return {"success": True, "character": char}


@router.post("/{char_id}/move")
def move_character(char_id: int, location: str, db: Session = Depends(get_db)):
    """Move o personagem para uma nova localização."""
    import json
    from app.models.models import Location
    char = db.query(Character).filter(Character.id == char_id).first()
    if not char:
        raise HTTPException(status_code=404, detail="Personagem não encontrado.")

    loc = db.query(Location).filter(Location.name == location).first()
    if not loc:
        raise HTTPException(status_code=404, detail="Localização não encontrada.")

    if char.level < loc.required_level:
        raise HTTPException(status_code=403,
            detail=f"Nível {loc.required_level} necessário para acessar {location}.")

    char.current_location = location
    db.commit()
    return {"success": True, "location": location}


@router.delete("/{char_id}")
def delete_character(char_id: int, db: Session = Depends(get_db)):
    char = db.query(Character).filter(Character.id == char_id).first()
    if not char:
        raise HTTPException(status_code=404, detail="Personagem não encontrado.")
    db.delete(char)
    db.commit()
    return {"success": True, "message": "Personagem deletado."}
