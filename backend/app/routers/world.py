"""app/routers/world.py"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Location

router = APIRouter()

@router.get("/locations")
def get_locations(db: Session = Depends(get_db)):
    locs = db.query(Location).all()
    return [{"id": l.id, "name": l.name, "description": l.description,
             "location_type": l.location_type, "icon": l.icon,
             "connected_locations": l.connected_locations,
             "required_level": l.required_level,
             "background_color": l.background_color} for l in locs]

@router.get("/locations/{name}")
def get_location(name: str, db: Session = Depends(get_db)):
    loc = db.query(Location).filter(Location.name == name).first()
    if not loc:
        raise HTTPException(status_code=404, detail="Localização não encontrada.")
    return {"id": loc.id, "name": loc.name, "description": loc.description,
            "location_type": loc.location_type, "icon": loc.icon,
            "connected_locations": loc.connected_locations,
            "required_level": loc.required_level,
            "background_color": loc.background_color}
