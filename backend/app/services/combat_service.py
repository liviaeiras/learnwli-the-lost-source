"""
app/services/combat_service.py — Motor de Combate por Turnos

Este é o coração do sistema de combate. Aqui fica toda a lógica de:
  - Cálculo de dano (ataque, crítico, esquiva)
  - Resolução de habilidades (buffs, debuffs, curas, ataques)
  - IA do monstro (por enquanto: simples)
  - Sistema de loot após vitória
  - Progressão de XP e nível

Conceitos ensinados:
  - Serviços (camada de negócios separada do HTTP)
  - Aleatoriedade controlada
  - State machine (estados do combate)
  - Cálculo com multiplicadores e modificadores
"""

import json
import random
import math
from sqlalchemy.orm import Session
from app.models.models import (
    Character, Monster, CombatSession, Item, InventoryItem,
    CharacterClass, CharacterSkill, Skill
)
from app.game_data.seed import CLASS_STATS


def get_character_attack(character: Character, db: Session) -> int:
    """Calcula o ataque total do personagem considerando stats e equipamentos."""
    base = character.strength * 2 + character.dexterity

    weapon = None
    if character.equipped_weapon:
        weapon = db.query(Item).filter(Item.id == character.equipped_weapon).first()
    weapon_bonus = weapon.attack_bonus if weapon else 0

    return base + weapon_bonus


def get_character_defense(character: Character, db: Session) -> int:
    """Calcula a defesa total do personagem considerando equipamentos."""
    base = character.vitality + character.strength // 2

    total_bonus = 0
    for slot_id in [character.equipped_armor, character.equipped_helmet,
                    character.equipped_boots, character.equipped_ring]:
        if slot_id:
            item = db.query(Item).filter(Item.id == slot_id).first()
            if item:
                total_bonus += item.defense_bonus

    return base + total_bonus


def calculate_damage(attacker_atk: int, defender_def: int,
                     multiplier: float = 1.0,
                     crit_chance: float = 0.05,
                     dodge_chance: float = 0.03) -> dict:
    """
    Fórmula de dano:
      dano_base = max(1, ataque - defesa * 0.5)
      dano_final = dano_base * multiplier * (0.85 a 1.15 aleatório)

    Retorna dict com dano, is_crit, is_dodge
    """
    is_dodge = random.random() < dodge_chance
    if is_dodge:
        return {"damage": 0, "is_crit": False, "is_dodge": True}

    is_crit = random.random() < crit_chance
    crit_multiplier = 2.0 if is_crit else 1.0

    base = max(1, attacker_atk - int(defender_def * 0.5))
    variance = random.uniform(0.85, 1.15)
    final = int(base * multiplier * crit_multiplier * variance)

    return {"damage": max(1, final), "is_crit": is_crit, "is_dodge": False}


def apply_buffs(session: CombatSession, buffs_list: list) -> list:
    """Aplica novos buffs e tick dos buffs existentes."""
    active = json.loads(session.active_buffs) if session.active_buffs else []

    # Tick: reduz duração
    still_active = []
    for b in active:
        b["duration"] -= 1
        if b["duration"] > 0:
            still_active.append(b)

    still_active.extend(buffs_list)
    session.active_buffs = json.dumps(still_active)
    return still_active


def get_buff_modifier(active_buffs: list, buff_type: str) -> float:
    """Soma todos os modificadores de um tipo (ex: 'attack' → +0.5 +0.3 = +0.8)."""
    total = 0.0
    for b in active_buffs:
        if b.get("type") == buff_type:
            total += b.get("value", 0.0)
    return total


def resolve_player_action(session: CombatSession, character: Character,
                           monster: Monster, action: str,
                           skill_id: int = None, item_id: int = None,
                           db: Session = None) -> dict:
    """
    Processa a ação do jogador e retorna o resultado como dict.
    action: "attack" | "skill" | "item" | "flee"
    """
    log = json.loads(session.combat_log)
    active_buffs = json.loads(session.active_buffs) if session.active_buffs else []

    result = {
        "actor": character.name,
        "action": action,
        "value": 0,
        "is_crit": False,
        "is_dodge": False,
        "message": "",
        "new_buffs": []
    }

    if action == "flee":
        chance = 0.4 + (character.dexterity - monster.speed) * 0.02
        if random.random() < max(0.1, min(0.9, chance)):
            session.status = "fled"
            result["message"] = f"{character.name} fugiu do combate!"
        else:
            result["message"] = f"{character.name} tentou fugir mas falhou!"
        return result

    if action == "item" and item_id:
        inv = db.query(InventoryItem).filter(
            InventoryItem.character_id == character.id,
            InventoryItem.item_id == item_id
        ).first()
        if inv and inv.quantity > 0:
            item = db.query(Item).filter(Item.id == item_id).first()
            if item.heal_amount > 0:
                healed = min(item.heal_amount, character.max_hp - character.hp)
                character.hp += healed
                session.character_hp = character.hp
                result["value"] = healed
                result["message"] = f"{character.name} usou {item.name} e recuperou {healed} HP!"
            if item.mana_restore > 0:
                restored = min(item.mana_restore, character.max_mana - character.mana)
                character.mana += restored
                session.character_mana = character.mana
                result["message"] += f" Mana +{restored}!"
            # Consome item
            inv.quantity -= 1
            if inv.quantity <= 0:
                db.delete(inv)
        return result

    if action == "skill" and skill_id:
        skill = db.query(Skill).filter(Skill.id == skill_id).first()
        if not skill or character.mana < skill.mana_cost:
            result["message"] = "Mana insuficiente!"
            return result

        character.mana -= skill.mana_cost
        session.character_mana = character.mana

        if skill.skill_type == "heal":
            healed = min(skill.heal_amount, character.max_hp - character.hp)
            character.hp += healed
            session.character_hp = character.hp
            result["value"] = healed
            result["message"] = f"✨ {character.name} usa {skill.name} e cura {healed} HP!"
            return result

        if skill.skill_type == "buff":
            new_buff = {"type": skill.buff_type, "value": skill.buff_value, "duration": skill.buff_duration}
            result["new_buffs"].append(new_buff)
            if skill.debuff_type:
                result["new_buffs"].append({
                    "type": skill.debuff_type, "value": -skill.debuff_value,
                    "duration": skill.debuff_duration, "target": "self"
                })
            result["message"] = f"✨ {character.name} usa {skill.name}! {skill.buff_type} +{int(skill.buff_value*100)}% por {skill.buff_duration} turnos."
            return result

        if skill.skill_type == "debuff":
            new_debuff = {
                "type": skill.debuff_type, "value": skill.debuff_value,
                "duration": skill.debuff_duration, "target": "monster"
            }
            result["new_buffs"].append(new_debuff)
            result["message"] = f"☠️ {character.name} usa {skill.name}! Monstro sofrerá efeitos por {skill.debuff_duration} turnos."
            if skill.damage_multiplier > 1.0:
                pass  # Continua para calcular dano
            else:
                return result

        # Ataque com skill
        atk = get_character_attack(character, db)
        atk_mod = 1.0 + get_buff_modifier(active_buffs, "attack")
        calc = calculate_damage(
            int(atk * atk_mod), monster.defense,
            multiplier=skill.damage_multiplier,
            crit_chance=character.luck * 0.005 + 0.05,
            dodge_chance=monster.dodge_chance
        )
        monster.hp = max(0, monster.hp - calc["damage"])
        session.monster_hp = monster.hp
        result.update(calc)
        result["message"] = f"⚔️ {character.name} usa {skill.name}!"
        if calc["is_crit"]:
            result["message"] += " CRÍTICO!"
        result["message"] += f" -{calc['damage']} HP do monstro."
        return result

    # Ataque básico
    atk = get_character_attack(character, db)
    atk_mod = 1.0 + get_buff_modifier(active_buffs, "attack")
    calc = calculate_damage(
        int(atk * atk_mod), monster.defense,
        crit_chance=character.luck * 0.005 + 0.05,
        dodge_chance=monster.dodge_chance
    )
    monster.hp = max(0, monster.hp - calc["damage"])
    session.monster_hp = monster.hp
    result.update(calc)
    result["message"] = f"⚔️ {character.name} ataca!"
    if calc["is_crit"]:
        result["message"] += " CRÍTICO!"
    if calc["is_dodge"]:
        result["message"] = f"💨 Monstro desviou do ataque!"
    else:
        result["message"] += f" -{calc['damage']} HP do monstro."
    return result


def resolve_monster_turn(session: CombatSession, character: Character,
                          monster: Monster, active_buffs: list) -> dict:
    """IA simples do monstro: ataque básico com variação."""
    def_mod = 1.0 + get_buff_modifier(active_buffs, "defense")
    player_def = max(1, int(character.vitality * def_mod))

    calc = calculate_damage(
        monster.attack, player_def,
        crit_chance=monster.crit_chance,
        dodge_chance=character.dexterity * 0.003 + get_buff_modifier(active_buffs, "dodge")
    )

    character.hp = max(0, character.hp - calc["damage"])
    session.character_hp = character.hp

    result = dict(calc)
    result["actor"] = monster.name
    result["action"] = "attack"

    if calc["is_dodge"]:
        result["message"] = f"💨 {character.name} desviou do ataque de {monster.name}!"
    elif calc["is_crit"]:
        result["message"] = f"💥 {monster.name} ataca com CRÍTICO! -{calc['damage']} HP!"
    else:
        result["message"] = f"🔴 {monster.name} ataca! -{calc['damage']} HP."

    return result


def calculate_loot(monster: Monster, character: Character, db: Session) -> list:
    """Gera o loot baseado na drop table do monstro."""
    drops = []
    drop_table = json.loads(monster.drop_table) if monster.drop_table else []

    for drop in drop_table:
        if random.random() < drop["chance"]:
            qty = random.randint(drop.get("qty_min", 1), drop.get("qty_max", 1))
            item = db.query(Item).filter(Item.id == drop["item_id"]).first()
            if item:
                # Adiciona ao inventário
                existing = db.query(InventoryItem).filter(
                    InventoryItem.character_id == character.id,
                    InventoryItem.item_id == item.id
                ).first()
                if existing:
                    existing.quantity += qty
                else:
                    db.add(InventoryItem(
                        character_id=character.id,
                        item_id=item.id,
                        quantity=qty
                    ))
                drops.append({"item_name": item.name, "quantity": qty, "rarity": item.rarity, "icon": item.icon})

    return drops


def grant_xp(character: Character, xp_amount: int) -> dict:
    """Concede XP e verifica level up. Retorna info do level up se ocorreu."""
    character.xp += xp_amount
    level_up_info = None

    while character.xp >= character.xp_to_next:
        character.xp -= character.xp_to_next
        character.level += 1
        character.attribute_points += 3

        # Fórmula de XP progressiva
        character.xp_to_next = int(100 * (character.level ** 1.5))

        # Aumenta HP/Mana máximos no level up
        hp_gain = 10 + character.vitality // 2
        mana_gain = 5 + character.intelligence // 3
        character.max_hp += hp_gain
        character.max_mana += mana_gain
        character.hp = min(character.hp + hp_gain, character.max_hp)
        character.mana = min(character.mana + mana_gain, character.max_mana)

        level_up_info = {
            "new_level": character.level,
            "attribute_points": 3,
            "hp_gain": hp_gain,
            "mana_gain": mana_gain
        }

    return level_up_info
