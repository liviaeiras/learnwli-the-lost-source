"""app/routers/npcs.py"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import NPC

router = APIRouter()

@router.get("/location/{location_name}")
def get_npcs_by_location(location_name: str, db: Session = Depends(get_db)):
    npcs = db.query(NPC).filter(NPC.location == location_name).all()
    return [{"id": n.id, "name": n.name, "role": n.role, "icon": n.icon,
             "location": n.location, "dialogue": n.dialogue, "shop_items": n.shop_items} for n in npcs]

@router.get("/{npc_id}")
def get_npc(npc_id: int, db: Session = Depends(get_db)):
    npc = db.query(NPC).filter(NPC.id == npc_id).first()
    if not npc:
        raise HTTPException(status_code=404, detail="NPC não encontrado.")
    return {"id": npc.id, "name": npc.name, "role": npc.role, "icon": npc.icon,
            "location": npc.location, "dialogue": npc.dialogue, "shop_items": npc.shop_items}
