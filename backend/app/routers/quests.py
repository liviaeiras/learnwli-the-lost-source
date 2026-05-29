"""
app/routers/quests.py — Sistema de Missões + Missões de Programação

O sistema de missões de programação é o diferencial do CodeQuest:
- O jogador recebe código Python incompleto
- Deve completar corretamente
- Ganha XP/Ouro se acertar
- Perde HP se errar
"""

import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Character, Quest, CharacterQuest, QuestStatus, QuestType, InventoryItem, Item
from app.models.schemas import AcceptQuestRequest, CodingAnswerSubmit

router = APIRouter()


@router.get("/available/{char_id}")
def get_available_quests(char_id: int, db: Session = Depends(get_db)):
    """Retorna missões disponíveis para o personagem (por nível e localização)."""
    char = db.query(Character).filter(Character.id == char_id).first()
    if not char:
        raise HTTPException(status_code=404, detail="Personagem não encontrado.")

    accepted_ids = {cq.quest_id for cq in db.query(CharacterQuest).filter(
        CharacterQuest.character_id == char_id).all()}

    quests = db.query(Quest).filter(Quest.required_level <= char.level).all()

    result = []
    for q in quests:
        cq = db.query(CharacterQuest).filter(
            CharacterQuest.character_id == char_id,
            CharacterQuest.quest_id == q.id
        ).first()
        status = cq.status if cq else "available"
        result.append({
            "id": q.id, "name": q.name, "description": q.description,
            "quest_type": q.quest_type, "icon": q.icon,
            "npc_giver": q.npc_giver, "location": q.location,
            "required_level": q.required_level, "objectives": q.objectives,
            "xp_reward": q.xp_reward, "gold_reward": q.gold_reward,
            "coding_question": q.coding_question,
            "coding_starter_code": q.coding_starter_code,
            "coding_hint": q.coding_hint,
            "hp_penalty": q.hp_penalty,
            "status": status,
            "character_quest_id": cq.id if cq else None,
            "attempts": cq.attempts if cq else 0
        })

    return result


@router.post("/accept")
def accept_quest(req: AcceptQuestRequest, db: Session = Depends(get_db)):
    """Aceita uma missão."""
    char = db.query(Character).filter(Character.id == req.character_id).first()
    quest = db.query(Quest).filter(Quest.id == req.quest_id).first()
    if not char or not quest:
        raise HTTPException(status_code=404, detail="Não encontrado.")

    existing = db.query(CharacterQuest).filter(
        CharacterQuest.character_id == req.character_id,
        CharacterQuest.quest_id == req.quest_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Missão já aceita.")

    cq = CharacterQuest(
        character_id=req.character_id,
        quest_id=req.quest_id,
        status=QuestStatus.ACTIVE,
        progress="{}"
    )
    db.add(cq)
    db.commit()
    db.refresh(cq)
    return {"success": True, "message": f"Missão '{quest.name}' aceita!", "quest_id": cq.id}


@router.post("/coding/submit")
def submit_coding_answer(req: CodingAnswerSubmit, db: Session = Depends(get_db)):
    """
    Valida a resposta de uma missão de programação.

    A validação verifica se a resposta do jogador contém os elementos-chave
    da resposta esperada. Não é execução de código (por segurança).
    """
    char = db.query(Character).filter(Character.id == req.character_id).first()
    quest = db.query(Quest).filter(Quest.id == req.quest_id).first()
    if not char or not quest:
        raise HTTPException(status_code=404, detail="Não encontrado.")

    if quest.quest_type != "coding":
        raise HTTPException(status_code=400, detail="Esta não é uma missão de programação.")

    cq = db.query(CharacterQuest).filter(
        CharacterQuest.character_id == req.character_id,
        CharacterQuest.quest_id == req.quest_id
    ).first()
    if not cq:
        raise HTTPException(status_code=400, detail="Missão não aceita. Aceite primeiro.")

    if cq.status == QuestStatus.COMPLETED:
        return {"success": True, "already_completed": True, "message": "Missão já completada!"}

    cq.attempts += 1

    # Normaliza para comparação (remove espaços extras, lowercase)
    player_answer = req.answer.strip().lower().replace(" ", "")
    correct_answer = quest.coding_answer.strip().lower().replace(" ", "")

    # Verifica se a resposta contém os elementos-chave
    is_correct = _validate_coding_answer(player_answer, correct_answer, quest)

    if is_correct:
        cq.status = QuestStatus.COMPLETED
        cq.completed_at = datetime.now()
        char.xp += quest.xp_reward
        char.gold += quest.gold_reward

        # Level up check
        from app.services.combat_service import grant_xp
        # Já adicionamos XP diretamente, verificamos level up manualmente
        level_up = None
        while char.xp >= char.xp_to_next:
            char.xp -= char.xp_to_next
            char.level += 1
            char.attribute_points += 3
            char.xp_to_next = int(100 * (char.level ** 1.5))
            char.max_hp += 10
            char.max_mana += 5
            level_up = char.level

        db.commit()
        return {
            "success": True,
            "correct": True,
            "message": f"🎉 Correto! +{quest.xp_reward} XP, +{quest.gold_reward} Ouro!",
            "xp_gained": quest.xp_reward,
            "gold_gained": quest.gold_reward,
            "level_up": level_up,
            "attempts": cq.attempts
        }
    else:
        # Perde HP como penalidade
        penalty = min(quest.hp_penalty, char.hp - 1)  # Nunca mata
        char.hp = max(1, char.hp - penalty)
        db.commit()
        return {
            "success": True,
            "correct": False,
            "message": f"❌ Resposta incorreta! -{penalty} HP. Tente novamente!",
            "hp_lost": penalty,
            "hint": quest.coding_hint if cq.attempts >= 2 else None,
            "attempts": cq.attempts
        }


def _validate_coding_answer(player: str, correct: str, quest: Quest) -> bool:
    """
    Validação inteligente: verifica elementos-chave, não correspondência exata.
    Isso permite pequenas variações na resposta do jogador.
    """
    # Extrai palavras-chave da resposta correta
    # Remove pontuação comum
    import re
    clean = lambda s: re.sub(r'["\'\(\)\[\]{},]', '', s)

    player_clean = clean(player)
    correct_clean = clean(correct)

    # Verifica se todos os tokens importantes estão presentes
    tokens = correct_clean.split()
    for token in tokens:
        if len(token) > 2 and token not in player_clean:
            return False

    return True


@router.get("/character/{char_id}")
def get_character_quests(char_id: int, db: Session = Depends(get_db)):
    """Retorna todas as missões do personagem com seu status."""
    cqs = db.query(CharacterQuest).filter(CharacterQuest.character_id == char_id).all()
    result = []
    for cq in cqs:
        result.append({
            "id": cq.id,
            "quest_id": cq.quest_id,
            "status": cq.status,
            "progress": cq.progress,
            "attempts": cq.attempts,
            "quest": {
                "id": cq.quest.id, "name": cq.quest.name,
                "description": cq.quest.description,
                "quest_type": cq.quest.quest_type,
                "icon": cq.quest.icon, "xp_reward": cq.quest.xp_reward,
                "gold_reward": cq.quest.gold_reward,
                "objectives": cq.quest.objectives
            }
        })
    return result
