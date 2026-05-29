"""app/routers/shop.py"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Character, Item, InventoryItem

router = APIRouter()

@router.get("/items")
def get_all_shop_items(db: Session = Depends(get_db)):
    items = db.query(Item).filter(Item.buy_price > 0).all()
    return [{"id": i.id, "name": i.name, "description": i.description, "item_type": i.item_type,
             "rarity": i.rarity, "icon": i.icon, "buy_price": i.buy_price, "sell_price": i.sell_price,
             "attack_bonus": i.attack_bonus, "defense_bonus": i.defense_bonus, "hp_bonus": i.hp_bonus,
             "mana_bonus": i.mana_bonus, "heal_amount": i.heal_amount, "mana_restore": i.mana_restore,
             "required_level": i.required_level, "class_restriction": i.class_restriction,
             "strength_bonus": i.strength_bonus, "intelligence_bonus": i.intelligence_bonus,
             "dexterity_bonus": i.dexterity_bonus, "luck_bonus": i.luck_bonus} for i in items]

@router.post("/buy")
def buy_item(character_id: int, item_id: int, quantity: int = 1, db: Session = Depends(get_db)):
    char = db.query(Character).filter(Character.id == character_id).first()
    item = db.query(Item).filter(Item.id == item_id).first()
    if not char or not item:
        raise HTTPException(status_code=404, detail="Não encontrado.")
    total = item.buy_price * quantity
    if char.gold < total:
        raise HTTPException(status_code=400, detail=f"Ouro insuficiente. Necessário: {total}, Disponível: {char.gold}")
    if item.required_level > char.level:
        raise HTTPException(status_code=400, detail=f"Nível {item.required_level} necessário.")

    char.gold -= total
    existing = db.query(InventoryItem).filter(
        InventoryItem.character_id == character_id, InventoryItem.item_id == item_id).first()
    if existing:
        existing.quantity += quantity
    else:
        db.add(InventoryItem(character_id=character_id, item_id=item_id, quantity=quantity))
    db.commit()
    return {"success": True, "message": f"Comprado {quantity}x {item.name}!", "gold_remaining": char.gold}

@router.post("/sell")
def sell_item(character_id: int, item_id: int, quantity: int = 1, db: Session = Depends(get_db)):
    char = db.query(Character).filter(Character.id == character_id).first()
    inv = db.query(InventoryItem).filter(
        InventoryItem.character_id == character_id, InventoryItem.item_id == item_id).first()
    if not inv or inv.quantity < quantity:
        raise HTTPException(status_code=400, detail="Item insuficiente no inventário.")
    if inv.is_equipped:
        raise HTTPException(status_code=400, detail="Desequipe o item antes de vender.")

    item = db.query(Item).filter(Item.id == item_id).first()
    earned = item.sell_price * quantity
    char.gold += earned
    inv.quantity -= quantity
    if inv.quantity <= 0:
        db.delete(inv)
    db.commit()
    return {"success": True, "message": f"Vendido {quantity}x {item.name} por {earned} ouro!", "gold": char.gold}
