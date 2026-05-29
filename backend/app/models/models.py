"""
app/models/models.py — Modelos ORM (Tabelas do Banco de Dados)

Cada classe aqui representa uma tabela no SQLite.
SQLAlchemy converte os objetos Python ↔ registros do banco automaticamente.

Conceitos ensinados:
  - Orientação a Objetos com herança (Base)
  - Relacionamentos 1:N e N:N
  - Enums para tipos fixos
  - Serialização com Pydantic
"""

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, ForeignKey,
    Text, DateTime, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


# ─────────────────────────────────────────────────────────────
# ENUMS — tipos fixos que garantem integridade dos dados
# ─────────────────────────────────────────────────────────────

class CharacterClass(str, enum.Enum):
    WARRIOR = "warrior"
    MAGE    = "mage"
    ARCHER  = "archer"
    ROGUE   = "rogue"

class ItemRarity(str, enum.Enum):
    COMMON    = "common"
    UNCOMMON  = "uncommon"
    RARE      = "rare"
    EPIC      = "epic"
    LEGENDARY = "legendary"

class ItemType(str, enum.Enum):
    WEAPON    = "weapon"
    ARMOR     = "armor"
    HELMET    = "helmet"
    BOOTS     = "boots"
    RING      = "ring"
    POTION    = "potion"
    QUEST     = "quest"
    MATERIAL  = "material"

class QuestStatus(str, enum.Enum):
    AVAILABLE  = "available"
    ACTIVE     = "active"
    COMPLETED  = "completed"
    FAILED     = "failed"

class QuestType(str, enum.Enum):
    COMBAT     = "combat"
    EXPLORE    = "explore"
    DELIVERY   = "delivery"
    CODING     = "coding"   # Missões de programação!


# ─────────────────────────────────────────────────────────────
# CHARACTER — O personagem do jogador
# ─────────────────────────────────────────────────────────────

class Character(Base):
    __tablename__ = "characters"

    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String(50), unique=True, nullable=False)
    char_class      = Column(SAEnum(CharacterClass), nullable=False)
    level           = Column(Integer, default=1)
    xp              = Column(Integer, default=0)
    xp_to_next      = Column(Integer, default=100)

    # Atributos base
    strength        = Column(Integer, default=10)
    intelligence    = Column(Integer, default=10)
    dexterity       = Column(Integer, default=10)
    vitality        = Column(Integer, default=10)
    luck            = Column(Integer, default=5)
    attribute_points = Column(Integer, default=0)

    # Recursos em combate
    hp              = Column(Integer, default=100)
    max_hp          = Column(Integer, default=100)
    mana            = Column(Integer, default=50)
    max_mana        = Column(Integer, default=50)

    # Economia
    gold            = Column(Integer, default=50)

    # Localização atual
    current_location = Column(String(50), default="Vila Initia")

    # Slots de equipamento (armazenam item_id ou null)
    equipped_weapon  = Column(Integer, ForeignKey("items.id"), nullable=True)
    equipped_armor   = Column(Integer, ForeignKey("items.id"), nullable=True)
    equipped_helmet  = Column(Integer, ForeignKey("items.id"), nullable=True)
    equipped_boots   = Column(Integer, ForeignKey("items.id"), nullable=True)
    equipped_ring    = Column(Integer, ForeignKey("items.id"), nullable=True)

    created_at      = Column(DateTime, server_default=func.now())
    updated_at      = Column(DateTime, onupdate=func.now())

    # Relacionamentos ORM — permite acessar character.inventory_items
    inventory_items = relationship("InventoryItem", back_populates="character",
                                   foreign_keys="InventoryItem.character_id")
    character_quests = relationship("CharacterQuest", back_populates="character")
    learned_skills  = relationship("CharacterSkill", back_populates="character")


# ─────────────────────────────────────────────────────────────
# ITEM — Todos os itens do jogo
# ─────────────────────────────────────────────────────────────

class Item(Base):
    __tablename__ = "items"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(100), nullable=False)
    description = Column(Text)
    item_type   = Column(SAEnum(ItemType), nullable=False)
    rarity      = Column(SAEnum(ItemRarity), default=ItemRarity.COMMON)
    icon        = Column(String(50), default="🗡️")

    # Atributos de combate
    attack_bonus    = Column(Integer, default=0)
    defense_bonus   = Column(Integer, default=0)
    hp_bonus        = Column(Integer, default=0)
    mana_bonus      = Column(Integer, default=0)
    strength_bonus  = Column(Integer, default=0)
    intelligence_bonus = Column(Integer, default=0)
    dexterity_bonus = Column(Integer, default=0)
    luck_bonus      = Column(Integer, default=0)

    # Para poções
    heal_amount     = Column(Integer, default=0)
    mana_restore    = Column(Integer, default=0)

    # Economia
    buy_price   = Column(Integer, default=10)
    sell_price  = Column(Integer, default=5)

    # Restrição de classe (null = qualquer classe)
    class_restriction = Column(String(20), nullable=True)

    # Nível mínimo para usar
    required_level = Column(Integer, default=1)


# ─────────────────────────────────────────────────────────────
# INVENTORY ITEM — Relação personagem ↔ item
# ─────────────────────────────────────────────────────────────

class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id           = Column(Integer, primary_key=True, index=True)
    character_id = Column(Integer, ForeignKey("characters.id"), nullable=False)
    item_id      = Column(Integer, ForeignKey("items.id"), nullable=False)
    quantity     = Column(Integer, default=1)
    is_equipped  = Column(Boolean, default=False)

    character    = relationship("Character", back_populates="inventory_items",
                                foreign_keys=[character_id])
    item         = relationship("Item")


# ─────────────────────────────────────────────────────────────
# MONSTER — Monstros do jogo
# ─────────────────────────────────────────────────────────────

class Monster(Base):
    __tablename__ = "monsters"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(100), nullable=False)
    description = Column(Text)
    icon        = Column(String(50), default="👹")
    level       = Column(Integer, default=1)
    location    = Column(String(100))  # Caverna onde aparece

    # Stats de combate
    hp          = Column(Integer, default=50)
    max_hp      = Column(Integer, default=50)
    attack      = Column(Integer, default=10)
    defense     = Column(Integer, default=5)
    speed       = Column(Integer, default=10)
    crit_chance = Column(Float, default=0.05)
    dodge_chance = Column(Float, default=0.03)

    # Recompensas
    xp_reward   = Column(Integer, default=20)
    gold_reward_min = Column(Integer, default=1)
    gold_reward_max = Column(Integer, default=10)

    # Tabela de drops (JSON string)
    drop_table  = Column(Text, default="[]")  # lista de {item_id, chance, quantity}


# ─────────────────────────────────────────────────────────────
# SKILL — Habilidades aprendíveis
# ─────────────────────────────────────────────────────────────

class Skill(Base):
    __tablename__ = "skills"

    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String(100), nullable=False)
    description     = Column(Text)
    icon            = Column(String(50), default="✨")
    char_class      = Column(SAEnum(CharacterClass), nullable=False)

    # Custo e tipo
    mana_cost       = Column(Integer, default=10)
    cooldown_turns  = Column(Integer, default=0)
    required_level  = Column(Integer, default=1)

    # Efeitos
    damage_multiplier    = Column(Float, default=1.0)
    heal_amount          = Column(Integer, default=0)
    buff_type            = Column(String(50), nullable=True)   # "attack","defense","speed"
    buff_value           = Column(Float, default=0.0)
    buff_duration        = Column(Integer, default=0)          # turnos
    debuff_type          = Column(String(50), nullable=True)
    debuff_value         = Column(Float, default=0.0)
    debuff_duration      = Column(Integer, default=0)

    skill_type      = Column(String(20), default="attack")  # attack,heal,buff,debuff

    # Pré-requisito de outra skill
    requires_skill_id = Column(Integer, ForeignKey("skills.id"), nullable=True)


class CharacterSkill(Base):
    __tablename__ = "character_skills"

    id           = Column(Integer, primary_key=True, index=True)
    character_id = Column(Integer, ForeignKey("characters.id"), nullable=False)
    skill_id     = Column(Integer, ForeignKey("skills.id"), nullable=False)
    skill_level  = Column(Integer, default=1)

    character    = relationship("Character", back_populates="learned_skills")
    skill        = relationship("Skill")


# ─────────────────────────────────────────────────────────────
# QUEST — Sistema de missões (incluindo missões de programação)
# ─────────────────────────────────────────────────────────────

class Quest(Base):
    __tablename__ = "quests"

    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String(150), nullable=False)
    description     = Column(Text)
    quest_type      = Column(SAEnum(QuestType), default=QuestType.COMBAT)
    icon            = Column(String(50), default="📜")
    npc_giver       = Column(String(100))
    location        = Column(String(100))
    required_level  = Column(Integer, default=1)

    # Objetivos (JSON)
    objectives      = Column(Text, default="[]")  # [{type, target, count}]

    # Recompensas
    xp_reward       = Column(Integer, default=50)
    gold_reward     = Column(Integer, default=20)
    item_reward_id  = Column(Integer, ForeignKey("items.id"), nullable=True)

    # Campos especiais para missões de programação (QuestType.CODING)
    coding_question     = Column(Text, nullable=True)   # Enunciado
    coding_starter_code = Column(Text, nullable=True)   # Código inicial
    coding_answer       = Column(Text, nullable=True)   # Resposta esperada
    coding_hint         = Column(Text, nullable=True)   # Dica
    hp_penalty          = Column(Integer, default=20)   # Perde HP se errar

    prerequisite_quest_id = Column(Integer, ForeignKey("quests.id"), nullable=True)


class CharacterQuest(Base):
    __tablename__ = "character_quests"

    id             = Column(Integer, primary_key=True, index=True)
    character_id   = Column(Integer, ForeignKey("characters.id"), nullable=False)
    quest_id       = Column(Integer, ForeignKey("quests.id"), nullable=False)
    status         = Column(SAEnum(QuestStatus), default=QuestStatus.AVAILABLE)
    progress       = Column(Text, default="{}")  # JSON com progresso atual
    completed_at   = Column(DateTime, nullable=True)
    attempts       = Column(Integer, default=0)   # Para missões de programação

    character      = relationship("Character", back_populates="character_quests")
    quest          = relationship("Quest")


# ─────────────────────────────────────────────────────────────
# WORLD — Localizações (vilas e cavernas)
# ─────────────────────────────────────────────────────────────

class Location(Base):
    __tablename__ = "locations"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(100), nullable=False)
    description = Column(Text)
    location_type = Column(String(20), default="town")  # town, cave, dungeon
    icon        = Column(String(50), default="🏘️")
    connected_locations = Column(Text, default="[]")  # JSON lista de location names
    required_level = Column(Integer, default=1)
    background_color = Column(String(20), default="#2d4a1e")


class NPC(Base):
    __tablename__ = "npcs"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(100), nullable=False)
    role        = Column(String(50))   # blacksmith, merchant, quest_giver, etc.
    icon        = Column(String(50), default="🧙")
    location    = Column(String(100))
    dialogue    = Column(Text)         # JSON lista de falas
    shop_items  = Column(Text, default="[]")  # JSON lista de item_ids que vende


# ─────────────────────────────────────────────────────────────
# COMBAT SESSION — Estado temporário de combate
# ─────────────────────────────────────────────────────────────

class CombatSession(Base):
    __tablename__ = "combat_sessions"

    id              = Column(Integer, primary_key=True, index=True)
    character_id    = Column(Integer, ForeignKey("characters.id"), nullable=False)
    monster_id      = Column(Integer, ForeignKey("monsters.id"), nullable=False)

    # Estado atual do combate
    character_hp    = Column(Integer)
    character_mana  = Column(Integer)
    monster_hp      = Column(Integer)
    turn_number     = Column(Integer, default=1)
    is_player_turn  = Column(Boolean, default=True)
    status          = Column(String(20), default="active")  # active, won, lost, fled

    # Buffs/Debuffs ativos (JSON)
    active_buffs    = Column(Text, default="[]")
    combat_log      = Column(Text, default="[]")  # Histórico de ações

    created_at      = Column(DateTime, server_default=func.now())
