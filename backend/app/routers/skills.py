"""app/routers/skills.py"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Character, Skill, CharacterSkill

router = APIRouter()

@router.get("/class/{char_class}")
def get_skills_by_class(char_class: str, db: Session = Depends(get_db)):
    skills = db.query(Skill).filter(Skill.char_class == char_class).all()
    return [{"id": s.id, "name": s.name, "description": s.description, "icon": s.icon,
             "char_class": s.char_class, "mana_cost": s.mana_cost, "required_level": s.required_level,
             "damage_multiplier": s.damage_multiplier, "heal_amount": s.heal_amount,
             "buff_type": s.buff_type, "buff_value": s.buff_value, "buff_duration": s.buff_duration,
             "debuff_type": s.debuff_type, "debuff_value": s.debuff_value, "debuff_duration": s.debuff_duration,
             "skill_type": s.skill_type, "requires_skill_id": s.requires_skill_id} for s in skills]

@router.get("/character/{char_id}")
def get_character_skills(char_id: int, db: Session = Depends(get_db)):
    cs_list = db.query(CharacterSkill).filter(CharacterSkill.character_id == char_id).all()
    return [{"id": cs.id, "skill_id": cs.skill_id, "skill_level": cs.skill_level,
             "skill": {"id": cs.skill.id, "name": cs.skill.name, "description": cs.skill.description,
                       "icon": cs.skill.icon, "mana_cost": cs.skill.mana_cost,
                       "skill_type": cs.skill.skill_type, "damage_multiplier": cs.skill.damage_multiplier,
                       "heal_amount": cs.skill.heal_amount, "buff_type": cs.skill.buff_type,
                       "buff_value": cs.skill.buff_value, "buff_duration": cs.skill.buff_duration,
                       "debuff_type": cs.skill.debuff_type, "debuff_value": cs.skill.debuff_value,
                       "debuff_duration": cs.skill.debuff_duration,
                       "required_level": cs.skill.required_level}} for cs in cs_list]

@router.post("/learn")
def learn_skill(character_id: int, skill_id: int, db: Session = Depends(get_db)):
    char = db.query(Character).filter(Character.id == character_id).first()
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not char or not skill:
        raise HTTPException(status_code=404, detail="Não encontrado.")
    if skill.char_class != char.char_class:
        raise HTTPException(status_code=400, detail="Sua classe não pode aprender esta skill.")
    if char.level < skill.required_level:
        raise HTTPException(status_code=400, detail=f"Nível {skill.required_level} necessário.")
    existing = db.query(CharacterSkill).filter(
        CharacterSkill.character_id == character_id, CharacterSkill.skill_id == skill_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Skill já aprendida.")
    cost = skill.required_level * 50
    if char.gold < cost:
        raise HTTPException(status_code=400, detail=f"Ouro insuficiente. Custo: {cost} ouro.")
    char.gold -= cost
    db.add(CharacterSkill(character_id=character_id, skill_id=skill_id))
    db.commit()
    return {"success": True, "message": f"Skill '{skill.name}' aprendida! -{cost} ouro."}
