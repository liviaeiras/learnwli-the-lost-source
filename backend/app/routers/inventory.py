"""
app/routers/inventory.py — Gerenciamento de Inventário e Equipamentos
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Character, Item, InventoryItem

router = APIRouter()

@router.get("/{char_id}")
def get_inventory(char_id: int, db: Session = Depends(get_db)):
    items = db.query(InventoryItem).filter(InventoryItem.character_id == char_id).all()
    return [{
        "id": inv.id, "item_id": inv.item_id, "quantity": inv.quantity,
        "is_equipped": inv.is_equipped,
        "item": {
            "id": inv.item.id, "name": inv.item.name, "description": inv.item.description,
            "item_type": inv.item.item_type, "rarity": inv.item.rarity, "icon": inv.item.icon,
            "attack_bonus": inv.item.attack_bonus, "defense_bonus": inv.item.defense_bonus,
            "hp_bonus": inv.item.hp_bonus, "mana_bonus": inv.item.mana_bonus,
            "strength_bonus": inv.item.strength_bonus, "intelligence_bonus": inv.item.intelligence_bonus,
            "dexterity_bonus": inv.item.dexterity_bonus, "luck_bonus": inv.item.luck_bonus,
            "heal_amount": inv.item.heal_amount, "mana_restore": inv.item.mana_restore,
            "buy_price": inv.item.buy_price, "sell_price": inv.item.sell_price,
            "required_level": inv.item.required_level, "class_restriction": inv.item.class_restriction
        }
    } for inv in items]

@router.post("/{char_id}/equip/{item_id}")
def equip_item(char_id: int, item_id: int, db: Session = Depends(get_db)):
    char = db.query(Character).filter(Character.id == char_id).first()
    if not char:
        raise HTTPException(status_code=404, detail="Personagem não encontrado.")

    inv = db.query(InventoryItem).filter(
        InventoryItem.character_id == char_id,
        InventoryItem.item_id == item_id
    ).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Item não encontrado no inventário.")

    item = db.query(Item).filter(Item.id == item_id).first()

    if item.required_level > char.level:
        raise HTTPException(status_code=400, detail=f"Nível {item.required_level} necessário.")
    if item.class_restriction and item.class_restriction != char.char_class:
        raise HTTPException(status_code=400, detail=f"Apenas {item.class_restriction} pode equipar este item.")

    # Desequipa item anterior do mesmo slot
    slot_map = {"weapon": "equipped_weapon", "armor": "equipped_armor",
                "helmet": "equipped_helmet", "boots": "equipped_boots", "ring": "equipped_ring"}
    slot_attr = slot_map.get(item.item_type)
    if not slot_attr:
        raise HTTPException(status_code=400, detail="Este item não pode ser equipado.")

    old_id = getattr(char, slot_attr)
    if old_id:
        old_inv = db.query(InventoryItem).filter(
            InventoryItem.character_id == char_id,
            InventoryItem.item_id == old_id
        ).first()
        if old_inv:
            old_inv.is_equipped = False

    setattr(char, slot_attr, item_id)
    inv.is_equipped = True
    db.commit()
    return {"success": True, "message": f"{item.name} equipado!"}

@router.post("/{char_id}/unequip/{item_id}")
def unequip_item(char_id: int, item_id: int, db: Session = Depends(get_db)):
    char = db.query(Character).filter(Character.id == char_id).first()
    item = db.query(Item).filter(Item.id == item_id).first()
    if not char or not item:
        raise HTTPException(status_code=404, detail="Não encontrado.")

    slot_map = {"weapon": "equipped_weapon", "armor": "equipped_armor",
                "helmet": "equipped_helmet", "boots": "equipped_boots", "ring": "equipped_ring"}
    slot_attr = slot_map.get(item.item_type)
    if slot_attr:
        setattr(char, slot_attr, None)

    inv = db.query(InventoryItem).filter(
        InventoryItem.character_id == char_id, InventoryItem.item_id == item_id).first()
    if inv:
        inv.is_equipped = False

    db.commit()
    return {"success": True}
