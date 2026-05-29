"""
app/models/schemas.py — Schemas Pydantic (Validação e Serialização)

Pydantic valida os dados de entrada/saída da API automaticamente.
Separar Schemas dos Models ORM é uma boa prática: evita expor dados sensíveis
e permite versionar a API independentemente do banco.

Conceitos ensinados:
  - Data Transfer Objects (DTOs)
  - Validação declarativa
  - Serialização automática
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict
from enum import Enum


# ─────────────────────────────────────────────────────────────
# ENUMS (espelhos dos enums do ORM)
# ─────────────────────────────────────────────────────────────

class CharacterClass(str, Enum):
    WARRIOR = "warrior"
    MAGE    = "mage"
    ARCHER  = "archer"
    ROGUE   = "rogue"

class ItemRarity(str, Enum):
    COMMON    = "common"
    UNCOMMON  = "uncommon"
    RARE      = "rare"
    EPIC      = "epic"
    LEGENDARY = "legendary"

class ItemType(str, Enum):
    WEAPON   = "weapon"
    ARMOR    = "armor"
    HELMET   = "helmet"
    BOOTS    = "boots"
    RING     = "ring"
    POTION   = "potion"
    QUEST    = "quest"
    MATERIAL = "material"

class QuestType(str, Enum):
    COMBAT   = "combat"
    EXPLORE  = "explore"
    DELIVERY = "delivery"
    CODING   = "coding"

class QuestStatus(str, Enum):
    AVAILABLE = "available"
    ACTIVE    = "active"
    COMPLETED = "completed"
    FAILED    = "failed"


# ─────────────────────────────────────────────────────────────
# CHARACTER SCHEMAS
# ─────────────────────────────────────────────────────────────

class CharacterCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    char_class: CharacterClass

class AttributeAllocation(BaseModel):
    strength: int = 0
    intelligence: int = 0
    dexterity: int = 0
    vitality: int = 0
    luck: int = 0

class CharacterResponse(BaseModel):
    id: int
    name: str
    char_class: CharacterClass
    level: int
    xp: int
    xp_to_next: int
    strength: int
    intelligence: int
    dexterity: int
    vitality: int
    luck: int
    attribute_points: int
    hp: int
    max_hp: int
    mana: int
    max_mana: int
    gold: int
    current_location: str
    equipped_weapon: Optional[int]
    equipped_armor: Optional[int]
    equipped_helmet: Optional[int]
    equipped_boots: Optional[int]
    equipped_ring: Optional[int]

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────────────────────
# ITEM SCHEMAS
# ─────────────────────────────────────────────────────────────

class ItemResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    item_type: ItemType
    rarity: ItemRarity
    icon: str
    attack_bonus: int
    defense_bonus: int
    hp_bonus: int
    mana_bonus: int
    strength_bonus: int
    intelligence_bonus: int
    dexterity_bonus: int
    luck_bonus: int
    heal_amount: int
    mana_restore: int
    buy_price: int
    sell_price: int
    required_level: int
    class_restriction: Optional[str]

    class Config:
        from_attributes = True

class InventoryItemResponse(BaseModel):
    id: int
    item_id: int
    quantity: int
    is_equipped: bool
    item: ItemResponse

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────────────────────
# COMBAT SCHEMAS
# ─────────────────────────────────────────────────────────────

class MonsterResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    icon: str
    level: int
    hp: int
    max_hp: int
    attack: int
    defense: int
    speed: int
    xp_reward: int
    gold_reward_min: int
    gold_reward_max: int

    class Config:
        from_attributes = True

class CombatAction(BaseModel):
    action: str  # "attack", "skill", "item", "flee"
    skill_id: Optional[int] = None
    item_id: Optional[int] = None

class CombatLogEntry(BaseModel):
    turn: int
    actor: str
    action: str
    value: int
    is_crit: bool = False
    is_dodge: bool = False
    message: str

class CombatStateResponse(BaseModel):
    session_id: int
    character_hp: int
    character_max_hp: int
    character_mana: int
    character_max_mana: int
    monster_hp: int
    monster_max_hp: int
    monster: MonsterResponse
    turn_number: int
    is_player_turn: bool
    status: str
    active_buffs: List[Dict]
    combat_log: List[Dict]
    loot: Optional[List[Dict]] = None

class StartCombatRequest(BaseModel):
    character_id: int
    monster_id: int


# ─────────────────────────────────────────────────────────────
# SKILL SCHEMAS
# ─────────────────────────────────────────────────────────────

class SkillResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    icon: str
    char_class: CharacterClass
    mana_cost: int
    cooldown_turns: int
    required_level: int
    damage_multiplier: float
    heal_amount: int
    buff_type: Optional[str]
    buff_value: float
    buff_duration: int
    debuff_type: Optional[str]
    debuff_value: float
    debuff_duration: int
    skill_type: str
    requires_skill_id: Optional[int]

    class Config:
        from_attributes = True

class LearnSkillRequest(BaseModel):
    character_id: int
    skill_id: int


# ─────────────────────────────────────────────────────────────
# QUEST SCHEMAS
# ─────────────────────────────────────────────────────────────

class QuestResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    quest_type: QuestType
    icon: str
    npc_giver: Optional[str]
    location: Optional[str]
    required_level: int
    objectives: str
    xp_reward: int
    gold_reward: int
    item_reward_id: Optional[int]
    coding_question: Optional[str]
    coding_starter_code: Optional[str]
    coding_hint: Optional[str]
    hp_penalty: int

    class Config:
        from_attributes = True

class CharacterQuestResponse(BaseModel):
    id: int
    quest_id: int
    status: QuestStatus
    progress: str
    attempts: int
    quest: QuestResponse

    class Config:
        from_attributes = True

class CodingAnswerSubmit(BaseModel):
    character_id: int
    quest_id: int
    answer: str

class AcceptQuestRequest(BaseModel):
    character_id: int
    quest_id: int


# ─────────────────────────────────────────────────────────────
# WORLD / NPC SCHEMAS
# ─────────────────────────────────────────────────────────────

class LocationResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    location_type: str
    icon: str
    connected_locations: str
    required_level: int
    background_color: str

    class Config:
        from_attributes = True

class NPCResponse(BaseModel):
    id: int
    name: str
    role: Optional[str]
    icon: str
    location: Optional[str]
    dialogue: Optional[str]
    shop_items: str

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────────────────────
# SHOP SCHEMAS
# ─────────────────────────────────────────────────────────────

class ShopTransactionRequest(BaseModel):
    character_id: int
    item_id: int
    quantity: int = 1

class ShopTransactionResponse(BaseModel):
    success: bool
    message: str
    gold_remaining: Optional[int]
    item: Optional[ItemResponse]


# ─────────────────────────────────────────────────────────────
# GENERIC RESPONSES
# ─────────────────────────────────────────────────────────────

class SuccessResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
