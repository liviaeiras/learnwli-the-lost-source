"""
app/routers/combat.py — Rotas de Combate por Turnos

BUGS CORRIGIDOS:
  1. _build_state(): 'character_max_hp' era definido como session.character_mana
     (valor de MANA!) em vez do HP máximo do personagem.
     Impacto: barra de HP no combate mostrava valores errados desde o início.
     Correção: _build_state agora recebe char_max_hp como parâmetro explícito.

  2. start_combat(): não passava char.max_hp para _build_state, então o estado
     inicial do combate tinha character_max_hp = mana (errado).
     Correção: passa char_max_hp=char.max_hp na chamada de _build_state.
"""

import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import (
    Character, Monster, CombatSession, CharacterQuest, QuestStatus
)
from app.models.schemas import StartCombatRequest, CombatAction
from app.services import combat_service as cs

router = APIRouter()


def _build_state(
    session: CombatSession,
    monster: Monster,
    loot=None,
    char_max_hp: int = None,       # FIX: parâmetro explícito para HP máximo
    char_hp: int = None,            # FIX: hp atual sincronizado do personagem
    char_mana: int = None           # FIX: mana atual sincronizado do personagem
) -> dict:
    """
    Monta o dict de estado de combate retornado ao frontend.

    ANTES (BUGADO):
        "character_max_hp": session.character_mana  ← ERRADO! Era o valor de MANA

    DEPOIS (CORRETO):
        "character_max_hp": char_max_hp  ← HP máximo real do personagem
    """
    return {
        "session_id": session.id,
        "character_hp":     char_hp   if char_hp   is not None else session.character_hp,
        "character_max_hp": char_max_hp if char_max_hp is not None else session.character_hp,
        "character_mana":   char_mana if char_mana  is not None else session.character_mana,
        "monster_hp":       session.monster_hp,
        "monster_max_hp":   monster.max_hp,
        "monster": {
            "id":             monster.id,
            "name":           monster.name,
            "icon":           monster.icon,
            "level":          monster.level,
            "hp":             monster.hp,
            "max_hp":         monster.max_hp,
            "attack":         monster.attack,
            "defense":        monster.defense,
            "speed":          monster.speed,
            "xp_reward":      monster.xp_reward,
            "description":    monster.description,
            "gold_reward_min": monster.gold_reward_min,
            "gold_reward_max": monster.gold_reward_max,
        },
        "turn_number":    session.turn_number,
        "is_player_turn": session.is_player_turn,
        "status":         session.status,
        "active_buffs":   json.loads(session.active_buffs)  if session.active_buffs  else [],
        "combat_log":     json.loads(session.combat_log)    if session.combat_log    else [],
        "loot":           loot,
    }


@router.post("/start")
def start_combat(req: StartCombatRequest, db: Session = Depends(get_db)):
    """Inicia uma nova sessão de combate entre personagem e monstro."""
    char = db.query(Character).filter(Character.id == req.character_id).first()
    if not char:
        raise HTTPException(status_code=404, detail="Personagem não encontrado.")

    if char.hp <= 0:
        raise HTTPException(status_code=400, detail="Personagem está sem HP! Use uma poção.")

    monster_db = db.query(Monster).filter(Monster.id == req.monster_id).first()
    if not monster_db:
        raise HTTPException(status_code=404, detail="Monstro não encontrado.")

    session = CombatSession(
        character_id=char.id,
        monster_id=monster_db.id,
        character_hp=char.hp,
        character_mana=char.mana,
        monster_hp=monster_db.max_hp,
        active_buffs="[]",
        combat_log=json.dumps([{
            "turn": 0,
            "actor": "Sistema",
            "action": "start",
            "value": 0,
            "is_crit": False,
            "is_dodge": False,
            "message": f"⚔️ Combate iniciado! {char.name} vs {monster_db.name}!"
        }])
    )
    db.add(session)
    monster_db.hp = monster_db.max_hp
    db.commit()
    db.refresh(session)

    # FIX: passa char.max_hp e char.mana para _build_state
    # Antes, start_combat não fazia override e character_max_hp ficava = mana
    return _build_state(
        session, monster_db,
        char_max_hp=char.max_hp,
        char_hp=char.hp,
        char_mana=char.mana,
    )


@router.post("/{session_id}/action")
def player_action(session_id: int, action: CombatAction, db: Session = Depends(get_db)):
    """Processa ação do jogador e depois turno do monstro."""
    session = db.query(CombatSession).filter(CombatSession.id == session_id).first()
    if not session or session.status != "active":
        raise HTTPException(status_code=404, detail="Sessão de combate não encontrada ou encerrada.")

    char = db.query(Character).filter(Character.id == session.character_id).first()
    monster_db = db.query(Monster).filter(Monster.id == session.monster_id).first()

    monster_db.hp = session.monster_hp
    log = json.loads(session.combat_log)

    # ── TURNO DO JOGADOR ──────────────────────────────────────
    player_result = cs.resolve_player_action(
        session, char, monster_db,
        action.action, action.skill_id, action.item_id, db
    )
    active_buffs = cs.apply_buffs(session, player_result.get("new_buffs", []))

    log.append({
        "turn":     session.turn_number,
        "actor":    player_result["actor"],
        "action":   action.action,
        "value":    player_result["value"],
        "is_crit":  player_result["is_crit"],
        "is_dodge": player_result["is_dodge"],
        "message":  player_result["message"],
    })

    loot = None
    level_up = None

    # ── VERIFICA VITÓRIA / FUGA ────────────────────────────────
    if monster_db.hp <= 0 or session.status == "fled":
        if monster_db.hp <= 0:
            session.status = "won"
            gold_earned = __import__('random').randint(
                monster_db.gold_reward_min, monster_db.gold_reward_max
            )
            char.gold += gold_earned
            level_up = cs.grant_xp(char, monster_db.xp_reward)
            loot = cs.calculate_loot(monster_db, char, db)
            loot.append({
                "item_name": f"{gold_earned} Ouro",
                "quantity": 1,
                "rarity": "common",
                "icon": "🪙",
            })
            log.append({
                "turn": session.turn_number, "actor": "Sistema", "action": "victory",
                "value": monster_db.xp_reward, "is_crit": False, "is_dodge": False,
                "message": f"🏆 Vitória! +{monster_db.xp_reward} XP, +{gold_earned} Ouro!",
            })
            if level_up:
                log.append({
                    "turn": session.turn_number, "actor": "Sistema", "action": "level_up",
                    "value": level_up["new_level"], "is_crit": False, "is_dodge": False,
                    "message": f"🌟 LEVEL UP! Nível {level_up['new_level']}! +3 pontos de atributo!",
                })
            _update_kill_quests(char.id, monster_db.name, db)

        session.combat_log = json.dumps(log)
        db.commit()
        state = _build_state(
            session, monster_db, loot,
            char_max_hp=char.max_hp,
            char_hp=char.hp,
            char_mana=char.mana,
        )
        if level_up:
            state["level_up"] = level_up
        return state

    # ── TURNO DO MONSTRO ──────────────────────────────────────
    session.turn_number += 1
    monster_result = cs.resolve_monster_turn(session, char, monster_db, active_buffs)

    for b in active_buffs:
        if b.get("type") == "poison" and b.get("target") == "monster":
            monster_db.hp = max(0, monster_db.hp - int(b["value"]))
            session.monster_hp = monster_db.hp
            log.append({
                "turn": session.turn_number, "actor": "Veneno", "action": "poison",
                "value": int(b["value"]), "is_crit": False, "is_dodge": False,
                "message": f"☠️ Veneno causa {int(b['value'])} de dano no monstro!",
            })

    log.append({
        "turn":     session.turn_number,
        "actor":    monster_result["actor"],
        "action":   "attack",
        "value":    monster_result["damage"],
        "is_crit":  monster_result["is_crit"],
        "is_dodge": monster_result["is_dodge"],
        "message":  monster_result["message"],
    })

    # ── VERIFICA DERROTA ──────────────────────────────────────
    if char.hp <= 0:
        session.status = "lost"
        char.hp = 1
        session.character_hp = 1
        log.append({
            "turn": session.turn_number, "actor": "Sistema", "action": "defeat",
            "value": 0, "is_crit": False, "is_dodge": False,
            "message": f"💀 {char.name} foi derrotado! Retornou à vila com 1 HP.",
        })

    session.combat_log = json.dumps(log)
    db.commit()

    return _build_state(
        session, monster_db, loot,
        char_max_hp=char.max_hp,
        char_hp=char.hp,
        char_mana=char.mana,
    )


@router.get("/{session_id}/state")
def get_combat_state(session_id: int, db: Session = Depends(get_db)):
    session = db.query(CombatSession).filter(CombatSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Sessão não encontrada.")
    monster_db = db.query(Monster).filter(Monster.id == session.monster_id).first()
    char = db.query(Character).filter(Character.id == session.character_id).first()
    return _build_state(
        session, monster_db,
        char_max_hp=char.max_hp,
        char_hp=char.hp,
        char_mana=char.mana,
    )


@router.get("/monsters/location/{location_name}")
def get_monsters_by_location(location_name: str, db: Session = Depends(get_db)):
    """Retorna os monstros disponíveis em uma localização."""
    monsters = db.query(Monster).filter(Monster.location == location_name).all()
    return [{
        "id": m.id, "name": m.name, "icon": m.icon, "level": m.level,
        "hp": m.max_hp, "max_hp": m.max_hp, "attack": m.attack,
        "defense": m.defense, "xp_reward": m.xp_reward,
        "gold_reward_min": m.gold_reward_min, "gold_reward_max": m.gold_reward_max,
        "description": m.description,
    } for m in monsters]


def _update_kill_quests(char_id: int, monster_name: str, db: Session):
    """Atualiza progresso de missões de matar monstros."""
    quests = db.query(CharacterQuest).filter(
        CharacterQuest.character_id == char_id,
        CharacterQuest.status == "active"
    ).all()
    for cq in quests:
        try:
            progress = json.loads(cq.progress)
            objectives = json.loads(cq.quest.objectives)
            changed = False
            for obj in objectives:
                if obj["type"] == "kill" and obj["target"] == monster_name:
                    current = progress.get(obj["target"], 0) + 1
                    progress[obj["target"]] = current
                    obj["current"] = current
                    changed = True
            if changed:
                cq.progress = json.dumps(progress)
                all_done = all(
                    progress.get(o["target"], 0) >= o["count"]
                    for o in objectives if o["type"] == "kill"
                )
                if all_done:
                    cq.status = QuestStatus.COMPLETED
                    char = db.query(Character).filter(Character.id == char_id).first()
                    char.xp += cq.quest.xp_reward
                    char.gold += cq.quest.gold_reward
                db.commit()
        except Exception:
            pass
