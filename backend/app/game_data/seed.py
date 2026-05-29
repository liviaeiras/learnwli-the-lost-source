"""
app/game_data/seed.py — Dados Iniciais do Jogo

Este arquivo contém toda a definição do conteúdo do jogo:
  - 4 Classes com stats únicos
  - 3 Vilas + 5 Cavernas
  - 10 Monstros com tabelas de drop
  - 20 Itens com raridades
  - 10 Missões (incluindo missões de programação)
  - NPCs, Lojas, Habilidades

Para ADICIONAR CONTEÚDO: simplesmente adicione dicionários nestas listas!
"""

import json

# ─────────────────────────────────────────────────────────────
# CLASSES — Stats iniciais por classe
# ─────────────────────────────────────────────────────────────

CLASS_STATS = {
    "warrior": {
        "strength": 15, "intelligence": 6, "dexterity": 8,
        "vitality": 14, "luck": 7, "max_hp": 140, "max_mana": 30,
        "description": "Combatente corpo a corpo resistente, mestre em espadas e escudos."
    },
    "mage": {
        "strength": 5, "intelligence": 16, "dexterity": 8,
        "vitality": 7, "luck": 9, "max_hp": 75, "max_mana": 140,
        "description": "Conjurador arcano que destrói inimigos com magia poderosa."
    },
    "archer": {
        "strength": 9, "intelligence": 10, "dexterity": 16,
        "vitality": 9, "luck": 11, "max_hp": 95, "max_mana": 60,
        "description": "Atirador preciso que ataca à distância com críticos devastadores."
    },
    "rogue": {
        "strength": 11, "intelligence": 9, "dexterity": 15,
        "vitality": 8, "luck": 14, "max_hp": 85, "max_mana": 50,
        "description": "Assassino furtivo que usa veneno e ataques surpresa."
    }
}

# ─────────────────────────────────────────────────────────────
# LOCALIZAÇÕES — 3 vilas + 5 cavernas
# ─────────────────────────────────────────────────────────────

LOCATIONS = [
    # VILAS
    {
        "name": "Vila Initia",
        "description": "A vila inicial. Lar dos novos aventureiros. Possui ferreiro, comerciante e uma taverna acolhedora.",
        "location_type": "town",
        "icon": "🏘️",
        "connected_locations": json.dumps(["Vila Thornwood", "Caverna Sombria"]),
        "required_level": 1,
        "background_color": "#2d4a1e"
    },
    {
        "name": "Vila Thornwood",
        "description": "Vila no meio da floresta. Famosa pelos seus arqueiros e caçadores de monstros.",
        "location_type": "town",
        "icon": "🌲",
        "connected_locations": json.dumps(["Vila Initia", "Vila Pyrefell", "Floresta Sombria", "Caverna Cristalina"]),
        "required_level": 5,
        "background_color": "#1a3a1a"
    },
    {
        "name": "Vila Pyrefell",
        "description": "Cidade próxima a um vulcão. Magos e ferreiros de elite a chamam de lar.",
        "location_type": "town",
        "icon": "🌋",
        "connected_locations": json.dumps(["Vila Thornwood", "Minas de Ferro", "Vulcão Ignis", "Caverna do Chefe"]),
        "required_level": 12,
        "background_color": "#3a1a00"
    },
    # CAVERNAS
    {
        "name": "Caverna Sombria",
        "description": "Uma caverna próxima à Vila Initia. Habitada por ratos e goblins. Perfeita para iniciantes.",
        "location_type": "cave",
        "icon": "🕳️",
        "connected_locations": json.dumps(["Vila Initia"]),
        "required_level": 1,
        "background_color": "#1a1a2e"
    },
    {
        "name": "Floresta Sombria",
        "description": "Uma floresta antiga e perigosa. Lobos e bandidos espreitam entre as árvores.",
        "location_type": "cave",
        "icon": "🌑",
        "connected_locations": json.dumps(["Vila Thornwood"]),
        "required_level": 5,
        "background_color": "#0d1b0d"
    },
    {
        "name": "Caverna Cristalina",
        "description": "Bela caverna com cristais luminosos. Habitada por morcegos gigantes e elementais de gelo.",
        "location_type": "cave",
        "icon": "💎",
        "connected_locations": json.dumps(["Vila Thornwood"]),
        "required_level": 8,
        "background_color": "#0d1a2e"
    },
    {
        "name": "Minas de Ferro",
        "description": "Antigas minas infestadas por golem e trolls. Ricas em metais preciosos.",
        "location_type": "cave",
        "icon": "⛏️",
        "connected_locations": json.dumps(["Vila Pyrefell"]),
        "required_level": 13,
        "background_color": "#1a1208"
    },
    {
        "name": "Vulcão Ignis",
        "description": "O coração de fogo. Dragões jovens e demônios habitam as profundezas.",
        "location_type": "dungeon",
        "icon": "🔥",
        "connected_locations": json.dumps(["Vila Pyrefell", "Caverna do Chefe"]),
        "required_level": 18,
        "background_color": "#2e0a00"
    },
    {
        "name": "Caverna do Chefe",
        "description": "Lendária caverna do Dragão Ancião. Apenas os mais poderosos aventureiros ousam entrar.",
        "location_type": "dungeon",
        "icon": "🐲",
        "connected_locations": json.dumps(["Vulcão Ignis"]),
        "required_level": 25,
        "background_color": "#1a0a1a"
    }
]

# ─────────────────────────────────────────────────────────────
# ITEMS — 20 itens com raridades variadas
# ─────────────────────────────────────────────────────────────

ITEMS = [
    # ── ARMAS ──────────────────────────────────────────────────
    {
        "name": "Espada Enferrujada", "description": "Uma velha espada, mas ainda corta.",
        "item_type": "weapon", "rarity": "common", "icon": "🗡️",
        "attack_bonus": 5, "buy_price": 20, "sell_price": 5,
        "required_level": 1, "class_restriction": "warrior"
    },
    {
        "name": "Espada Longa de Aço", "description": "Espada forjada por ferreiros da Vila Thornwood.",
        "item_type": "weapon", "rarity": "uncommon", "icon": "⚔️",
        "attack_bonus": 15, "strength_bonus": 3, "buy_price": 120, "sell_price": 40,
        "required_level": 5, "class_restriction": "warrior"
    },
    {
        "name": "Bastão Arcano", "description": "Canal perfeito para energias mágicas.",
        "item_type": "weapon", "rarity": "uncommon", "icon": "🪄",
        "attack_bonus": 8, "intelligence_bonus": 5, "mana_bonus": 20,
        "buy_price": 100, "sell_price": 35,
        "required_level": 3, "class_restriction": "mage"
    },
    {
        "name": "Arco Élfico", "description": "Arco leve esculpido em madeira antiga. Críticos aumentados.",
        "item_type": "weapon", "rarity": "rare", "icon": "🏹",
        "attack_bonus": 18, "dexterity_bonus": 6, "luck_bonus": 4,
        "buy_price": 350, "sell_price": 120,
        "required_level": 8, "class_restriction": "archer"
    },
    {
        "name": "Adagas do Caos", "description": "Par de adagas amaldiçoadas que drenam vida.",
        "item_type": "weapon", "rarity": "rare", "icon": "🔪",
        "attack_bonus": 20, "dexterity_bonus": 4, "luck_bonus": 6,
        "buy_price": 380, "sell_price": 130,
        "required_level": 8, "class_restriction": "rogue"
    },
    {
        "name": "Lâmina da Tempestade", "description": "Lâmina lendária que crackle com raios.",
        "item_type": "weapon", "rarity": "legendary", "icon": "⚡",
        "attack_bonus": 55, "strength_bonus": 10, "dexterity_bonus": 8,
        "buy_price": 5000, "sell_price": 2000,
        "required_level": 20, "class_restriction": None
    },
    # ── ARMADURAS ──────────────────────────────────────────────
    {
        "name": "Armadura de Couro", "description": "Proteção básica, leve e barata.",
        "item_type": "armor", "rarity": "common", "icon": "🦺",
        "defense_bonus": 4, "buy_price": 25, "sell_price": 8,
        "required_level": 1, "class_restriction": None
    },
    {
        "name": "Manto do Aprendiz", "description": "Manto que potencializa o mana do usuário.",
        "item_type": "armor", "rarity": "uncommon", "icon": "👘",
        "defense_bonus": 2, "mana_bonus": 30, "intelligence_bonus": 4,
        "buy_price": 90, "sell_price": 30,
        "required_level": 3, "class_restriction": "mage"
    },
    {
        "name": "Armadura de Placas", "description": "Armadura pesada de aço. Defesa excelente.",
        "item_type": "armor", "rarity": "uncommon", "icon": "🛡️",
        "defense_bonus": 18, "hp_bonus": 20, "buy_price": 200, "sell_price": 70,
        "required_level": 6, "class_restriction": "warrior"
    },
    {
        "name": "Robe do Arquimago", "description": "Robe sagrado tecido com fios de magia pura.",
        "item_type": "armor", "rarity": "epic", "icon": "🌌",
        "defense_bonus": 8, "mana_bonus": 80, "intelligence_bonus": 12,
        "buy_price": 1500, "sell_price": 600,
        "required_level": 15, "class_restriction": "mage"
    },
    # ── CAPACETES ──────────────────────────────────────────────
    {
        "name": "Elmo Simples", "description": "Proteção básica para a cabeça.",
        "item_type": "helmet", "rarity": "common", "icon": "⛑️",
        "defense_bonus": 3, "buy_price": 20, "sell_price": 6,
        "required_level": 1, "class_restriction": None
    },
    {
        "name": "Coroa Mística", "description": "Coroa que amplifica poderes mágicos.",
        "item_type": "helmet", "rarity": "epic", "icon": "👑",
        "defense_bonus": 5, "intelligence_bonus": 8, "mana_bonus": 40,
        "buy_price": 1200, "sell_price": 500,
        "required_level": 14, "class_restriction": "mage"
    },
    # ── BOTAS ──────────────────────────────────────────────────
    {
        "name": "Botas de Viajante", "description": "Calçado confortável para longas jornadas.",
        "item_type": "boots", "rarity": "common", "icon": "👢",
        "defense_bonus": 2, "dexterity_bonus": 2, "buy_price": 30, "sell_price": 8,
        "required_level": 1, "class_restriction": None
    },
    {
        "name": "Botas do Vento", "description": "Botas élf icas que aumentam muito a agilidade.",
        "item_type": "boots", "rarity": "rare", "icon": "💨",
        "defense_bonus": 4, "dexterity_bonus": 8, "luck_bonus": 3,
        "buy_price": 400, "sell_price": 140,
        "required_level": 10, "class_restriction": None
    },
    # ── ANÉIS ──────────────────────────────────────────────────
    {
        "name": "Anel de Força", "description": "Anel que amplifica a força bruta.",
        "item_type": "ring", "rarity": "uncommon", "icon": "💍",
        "strength_bonus": 5, "hp_bonus": 10, "buy_price": 150, "sell_price": 50,
        "required_level": 5, "class_restriction": None
    },
    {
        "name": "Anel do Fênix", "description": "Anel lendário que garante uma segunda chance.",
        "item_type": "ring", "rarity": "legendary", "icon": "🔴",
        "hp_bonus": 100, "luck_bonus": 15, "buy_price": 8000, "sell_price": 3000,
        "required_level": 22, "class_restriction": None
    },
    # ── POÇÕES ──────────────────────────────────────────────────
    {
        "name": "Poção de Cura", "description": "Recupera 50 HP. Cheira a ervas frescas.",
        "item_type": "potion", "rarity": "common", "icon": "🧪",
        "heal_amount": 50, "buy_price": 15, "sell_price": 4,
        "required_level": 1, "class_restriction": None
    },
    {
        "name": "Poção de Mana", "description": "Restaura 40 MP. Brilha com luz azulada.",
        "item_type": "potion", "rarity": "common", "icon": "💧",
        "mana_restore": 40, "buy_price": 18, "sell_price": 5,
        "required_level": 1, "class_restriction": None
    },
    {
        "name": "Elixir Supremo", "description": "Restaura 200 HP e 150 MP de uma vez.",
        "item_type": "potion", "rarity": "rare", "icon": "✨",
        "heal_amount": 200, "mana_restore": 150, "buy_price": 250, "sell_price": 90,
        "required_level": 10, "class_restriction": None
    },
    {
        "name": "Tomo do Conhecimento", "description": "Item de missão. Contém segredos antigos.",
        "item_type": "quest", "rarity": "uncommon", "icon": "📖",
        "buy_price": 0, "sell_price": 50,
        "required_level": 1, "class_restriction": None
    },
]

# ─────────────────────────────────────────────────────────────
# MONSTERS — 10 monstros com drop tables
# ─────────────────────────────────────────────────────────────
# drop_table: [{item_name, chance (0-1), quantity_min, quantity_max}]

MONSTERS = [
    {
        "name": "Rato Gigante",
        "description": "Um rato enorme com dentes afiados. Fácil de derrotar.",
        "icon": "🐀", "level": 1, "location": "Caverna Sombria",
        "hp": 30, "max_hp": 30, "attack": 6, "defense": 2, "speed": 12,
        "crit_chance": 0.03, "dodge_chance": 0.05,
        "xp_reward": 15, "gold_reward_min": 1, "gold_reward_max": 5,
        "drop_table": json.dumps([
            {"item_name": "Poção de Cura", "chance": 0.3, "qty_min": 1, "qty_max": 1}
        ])
    },
    {
        "name": "Goblin Briguento",
        "description": "Goblin agitado com um porrete improvisado. Perigoso em grupos.",
        "icon": "👺", "level": 2, "location": "Caverna Sombria",
        "hp": 45, "max_hp": 45, "attack": 10, "defense": 4, "speed": 10,
        "crit_chance": 0.05, "dodge_chance": 0.07,
        "xp_reward": 25, "gold_reward_min": 3, "gold_reward_max": 12,
        "drop_table": json.dumps([
            {"item_name": "Espada Enferrujada", "chance": 0.1, "qty_min": 1, "qty_max": 1},
            {"item_name": "Poção de Cura", "chance": 0.4, "qty_min": 1, "qty_max": 2}
        ])
    },
    {
        "name": "Esqueleto Guerreiro",
        "description": "Ossos animados por magia sombria. Resistente e implacável.",
        "icon": "💀", "level": 3, "location": "Caverna Sombria",
        "hp": 65, "max_hp": 65, "attack": 14, "defense": 7, "speed": 8,
        "crit_chance": 0.07, "dodge_chance": 0.03,
        "xp_reward": 40, "gold_reward_min": 5, "gold_reward_max": 20,
        "drop_table": json.dumps([
            {"item_name": "Armadura de Couro", "chance": 0.15, "qty_min": 1, "qty_max": 1},
            {"item_name": "Elmo Simples", "chance": 0.1, "qty_min": 1, "qty_max": 1},
            {"item_name": "Poção de Cura", "chance": 0.5, "qty_min": 1, "qty_max": 2}
        ])
    },
    {
        "name": "Lobo Sombrio",
        "description": "Lobo enorme com olhos brilhantes. Ataques rápidos e certeiros.",
        "icon": "🐺", "level": 5, "location": "Floresta Sombria",
        "hp": 80, "max_hp": 80, "attack": 18, "defense": 8, "speed": 18,
        "crit_chance": 0.10, "dodge_chance": 0.12,
        "xp_reward": 60, "gold_reward_min": 8, "gold_reward_max": 25,
        "drop_table": json.dumps([
            {"item_name": "Poção de Cura", "chance": 0.45, "qty_min": 1, "qty_max": 2},
            {"item_name": "Botas de Viajante", "chance": 0.08, "qty_min": 1, "qty_max": 1}
        ])
    },
    {
        "name": "Bandido Florestal",
        "description": "Ex-soldado que se tornou ladrão. Usa espada e veneno.",
        "icon": "🗡️", "level": 6, "location": "Floresta Sombria",
        "hp": 95, "max_hp": 95, "attack": 22, "defense": 12, "speed": 14,
        "crit_chance": 0.12, "dodge_chance": 0.10,
        "xp_reward": 75, "gold_reward_min": 15, "gold_reward_max": 45,
        "drop_table": json.dumps([
            {"item_name": "Espada Longa de Aço", "chance": 0.05, "qty_min": 1, "qty_max": 1},
            {"item_name": "Poção de Cura", "chance": 0.5, "qty_min": 1, "qty_max": 3},
            {"item_name": "Poção de Mana", "chance": 0.2, "qty_min": 1, "qty_max": 1}
        ])
    },
    {
        "name": "Morcego Gélido",
        "description": "Morcego gigante que habita a Caverna Cristalina. Sopra gelo.",
        "icon": "🦇", "level": 8, "location": "Caverna Cristalina",
        "hp": 110, "max_hp": 110, "attack": 26, "defense": 14, "speed": 20,
        "crit_chance": 0.08, "dodge_chance": 0.15,
        "xp_reward": 90, "gold_reward_min": 12, "gold_reward_max": 35,
        "drop_table": json.dumps([
            {"item_name": "Poção de Cura", "chance": 0.4, "qty_min": 1, "qty_max": 2},
            {"item_name": "Anel de Força", "chance": 0.04, "qty_min": 1, "qty_max": 1}
        ])
    },
    {
        "name": "Elemental de Gelo",
        "description": "Criatura mágica feita de gelo puro. Imune a ataques de frio.",
        "icon": "🧊", "level": 10, "location": "Caverna Cristalina",
        "hp": 150, "max_hp": 150, "attack": 35, "defense": 20, "speed": 10,
        "crit_chance": 0.06, "dodge_chance": 0.05,
        "xp_reward": 130, "gold_reward_min": 20, "gold_reward_max": 60,
        "drop_table": json.dumps([
            {"item_name": "Bastão Arcano", "chance": 0.06, "qty_min": 1, "qty_max": 1},
            {"item_name": "Elixir Supremo", "chance": 0.1, "qty_min": 1, "qty_max": 1},
            {"item_name": "Poção de Mana", "chance": 0.45, "qty_min": 1, "qty_max": 3}
        ])
    },
    {
        "name": "Troll das Minas",
        "description": "Troll enorme que guarda as minas. Regenera HP a cada turno.",
        "icon": "👾", "level": 14, "location": "Minas de Ferro",
        "hp": 250, "max_hp": 250, "attack": 48, "defense": 30, "speed": 7,
        "crit_chance": 0.08, "dodge_chance": 0.03,
        "xp_reward": 220, "gold_reward_min": 40, "gold_reward_max": 100,
        "drop_table": json.dumps([
            {"item_name": "Armadura de Placas", "chance": 0.08, "qty_min": 1, "qty_max": 1},
            {"item_name": "Elixir Supremo", "chance": 0.2, "qty_min": 1, "qty_max": 2},
            {"item_name": "Arco Élfico", "chance": 0.03, "qty_min": 1, "qty_max": 1}
        ])
    },
    {
        "name": "Demônio de Fogo",
        "description": "Demônio invocado do Vulcão Ignis. Ataques de fogo massivos.",
        "icon": "😈", "level": 20, "location": "Vulcão Ignis",
        "hp": 400, "max_hp": 400, "attack": 75, "defense": 40, "speed": 15,
        "crit_chance": 0.12, "dodge_chance": 0.08,
        "xp_reward": 450, "gold_reward_min": 80, "gold_reward_max": 200,
        "drop_table": json.dumps([
            {"item_name": "Robe do Arquimago", "chance": 0.05, "qty_min": 1, "qty_max": 1},
            {"item_name": "Adagas do Caos", "chance": 0.05, "qty_min": 1, "qty_max": 1},
            {"item_name": "Elixir Supremo", "chance": 0.35, "qty_min": 1, "qty_max": 3},
            {"item_name": "Coroa Mística", "chance": 0.04, "qty_min": 1, "qty_max": 1}
        ])
    },
    {
        "name": "Dragão Ancião Korzath",
        "description": "O chefe final. Dragão lendário que dorme há séculos na caverna mais profunda.",
        "icon": "🐲", "level": 30, "location": "Caverna do Chefe",
        "hp": 1500, "max_hp": 1500, "attack": 150, "defense": 80, "speed": 20,
        "crit_chance": 0.20, "dodge_chance": 0.10,
        "xp_reward": 5000, "gold_reward_min": 500, "gold_reward_max": 2000,
        "drop_table": json.dumps([
            {"item_name": "Lâmina da Tempestade", "chance": 0.25, "qty_min": 1, "qty_max": 1},
            {"item_name": "Anel do Fênix", "chance": 0.20, "qty_min": 1, "qty_max": 1},
            {"item_name": "Coroa Mística", "chance": 0.30, "qty_min": 1, "qty_max": 1},
            {"item_name": "Elixir Supremo", "chance": 0.80, "qty_min": 3, "qty_max": 5}
        ])
    }
]

# ─────────────────────────────────────────────────────────────
# SKILLS — Habilidades por classe
# ─────────────────────────────────────────────────────────────

SKILLS = [
    # WARRIOR
    {"name": "Golpe Poderoso", "description": "Ataque com 150% de dano.", "icon": "💥",
     "char_class": "warrior", "mana_cost": 8, "required_level": 1,
     "damage_multiplier": 1.5, "skill_type": "attack"},
    {"name": "Escudo Divino", "description": "Aumenta defesa em 50% por 3 turnos.", "icon": "🛡️",
     "char_class": "warrior", "mana_cost": 12, "required_level": 3,
     "buff_type": "defense", "buff_value": 0.5, "buff_duration": 3, "skill_type": "buff"},
    {"name": "Fúria Berserker", "description": "Aumenta ataque em 80% mas reduz defesa em 30%.", "icon": "😡",
     "char_class": "warrior", "mana_cost": 15, "required_level": 7,
     "buff_type": "attack", "buff_value": 0.8, "buff_duration": 2,
     "debuff_type": "defense", "debuff_value": 0.3, "debuff_duration": 2,
     "skill_type": "buff"},
    {"name": "Execução", "description": "Dano massivo de 250%. Requer Golpe Poderoso.", "icon": "⚔️",
     "char_class": "warrior", "mana_cost": 25, "required_level": 10,
     "damage_multiplier": 2.5, "skill_type": "attack"},
    # MAGE
    {"name": "Bola de Fogo", "description": "Lança uma bola de fogo. 180% de dano mágico.", "icon": "🔥",
     "char_class": "mage", "mana_cost": 12, "required_level": 1,
     "damage_multiplier": 1.8, "skill_type": "attack"},
    {"name": "Escudo Arcano", "description": "Barreira mágica: +60% de defesa por 2 turnos.", "icon": "🔵",
     "char_class": "mage", "mana_cost": 15, "required_level": 3,
     "buff_type": "defense", "buff_value": 0.6, "buff_duration": 2, "skill_type": "buff"},
    {"name": "Cura Arcana", "description": "Restaura 60 HP com energia mágica.", "icon": "💚",
     "char_class": "mage", "mana_cost": 20, "required_level": 5,
     "heal_amount": 60, "skill_type": "heal"},
    {"name": "Relâmpago", "description": "Descarga elétrica massiva: 280% de dano. Requer Bola de Fogo.", "icon": "⚡",
     "char_class": "mage", "mana_cost": 35, "required_level": 12,
     "damage_multiplier": 2.8, "skill_type": "attack"},
    # ARCHER
    {"name": "Tiro Preciso", "description": "Tiro certeiro com 160% de dano. Alta chance de crítico.", "icon": "🏹",
     "char_class": "archer", "mana_cost": 8, "required_level": 1,
     "damage_multiplier": 1.6, "skill_type": "attack"},
    {"name": "Chuva de Flechas", "description": "Múltiplos ataques: 200% de dano total.", "icon": "☔",
     "char_class": "archer", "mana_cost": 18, "required_level": 5,
     "damage_multiplier": 2.0, "skill_type": "attack"},
    {"name": "Sombra Rápida", "description": "Aumenta esquiva em 40% por 3 turnos.", "icon": "💨",
     "char_class": "archer", "mana_cost": 12, "required_level": 7,
     "buff_type": "dodge", "buff_value": 0.4, "buff_duration": 3, "skill_type": "buff"},
    # ROGUE
    {"name": "Ataque Furtivo", "description": "Ataque nas costas: 200% de dano se primeiro turno.", "icon": "🌑",
     "char_class": "rogue", "mana_cost": 10, "required_level": 1,
     "damage_multiplier": 2.0, "skill_type": "attack"},
    {"name": "Veneno", "description": "Aplica veneno: causa 15 de dano por turno por 4 turnos.", "icon": "🟢",
     "char_class": "rogue", "mana_cost": 14, "required_level": 3,
     "debuff_type": "poison", "debuff_value": 15, "debuff_duration": 4, "skill_type": "debuff"},
    {"name": "Sombras Duplas", "description": "Dois ataques rápidos: 150% + 150% de dano.", "icon": "⚡",
     "char_class": "rogue", "mana_cost": 20, "required_level": 8,
     "damage_multiplier": 3.0, "skill_type": "attack"},
]

# ─────────────────────────────────────────────────────────────
# QUESTS — 10 missões (6 normais + 4 de programação)
# ─────────────────────────────────────────────────────────────

QUESTS = [
    # ── MISSÕES NORMAIS ────────────────────────────────────────
    {
        "name": "Praga de Ratos",
        "description": "Os ratos gigantes da Caverna Sombria estão invadindo os celeiros! Derrote 3 ratos.",
        "quest_type": "combat", "icon": "📜",
        "npc_giver": "Aldeão Thorin", "location": "Caverna Sombria",
        "required_level": 1,
        "objectives": json.dumps([{"type": "kill", "target": "Rato Gigante", "count": 3, "current": 0}]),
        "xp_reward": 60, "gold_reward": 25
    },
    {
        "name": "Goblins nas Minas",
        "description": "Os goblins estão bloqueando a passagem para a vila. Elimine 5 goblins.",
        "quest_type": "combat", "icon": "📜",
        "npc_giver": "Guarda Petra", "location": "Caverna Sombria",
        "required_level": 2,
        "objectives": json.dumps([{"type": "kill", "target": "Goblin Briguento", "count": 5, "current": 0}]),
        "xp_reward": 100, "gold_reward": 50
    },
    {
        "name": "O Tomo Perdido",
        "description": "O Arquimago perdeu seu tomo mágico na Floresta Sombria. Recupere-o de um bandido.",
        "quest_type": "delivery", "icon": "📖",
        "npc_giver": "Arquimago Zephyr", "location": "Floresta Sombria",
        "required_level": 5,
        "objectives": json.dumps([{"type": "collect", "target": "Tomo do Conhecimento", "count": 1, "current": 0}]),
        "xp_reward": 200, "gold_reward": 80
    },
    {
        "name": "Explorador das Cavernas",
        "description": "Explore a Caverna Cristalina e retorne com vida. A guilda precisa de um mapa.",
        "quest_type": "explore", "icon": "🗺️",
        "npc_giver": "Mestre da Guilda", "location": "Caverna Cristalina",
        "required_level": 8,
        "objectives": json.dumps([{"type": "explore", "target": "Caverna Cristalina", "count": 1, "current": 0}]),
        "xp_reward": 300, "gold_reward": 120
    },
    {
        "name": "A Caçada ao Dragão",
        "description": "O Dragão Ancião Korzath ameaça todo o reino. Derrote-o para salvar todos!",
        "quest_type": "combat", "icon": "🐲",
        "npc_giver": "Rei Aldric", "location": "Caverna do Chefe",
        "required_level": 25,
        "objectives": json.dumps([{"type": "kill", "target": "Dragão Ancião Korzath", "count": 1, "current": 0}]),
        "xp_reward": 5000, "gold_reward": 2000
    },
    {
        "name": "A Forja do Ferreiro",
        "description": "O Ferreiro precisa de 20 moedas para comprar materiais. Ajude-o!",
        "quest_type": "delivery", "icon": "⚒️",
        "npc_giver": "Ferreiro Bronn", "location": "Vila Initia",
        "required_level": 1,
        "objectives": json.dumps([{"type": "gold", "target": "gold", "count": 20, "current": 0}]),
        "xp_reward": 40, "gold_reward": 30
    },
    # ── MISSÕES DE PROGRAMAÇÃO (QuestType.CODING) ─────────────
    {
        "name": "📜 O Cálculo do Mago",
        "description": "O Arquimago Zephyr precisa calcular o dano de uma magia. Ajude-o completando o código!",
        "quest_type": "coding", "icon": "🧙",
        "npc_giver": "Arquimago Zephyr", "location": "Vila Initia",
        "required_level": 1,
        "objectives": json.dumps([]),
        "xp_reward": 80, "gold_reward": 40,
        "coding_question": "O Arquimago precisa calcular o dano total de uma magia.\nO dano base é 10 e o multiplicador é 3.\nComplete o código para imprimir o resultado da multiplicação:",
        "coding_starter_code": "dano = 10\nmultiplicador = 3\n\n# Complete: imprima o resultado de dano * multiplicador\nprint(___)",
        "coding_answer": "print(dano * multiplicador)",
        "coding_hint": "Use o operador * para multiplicar. Ex: print(a * b)",
        "hp_penalty": 20
    },
    {
        "name": "📜 A Lista de Ingredientes",
        "description": "A Alquimista precisa organizar ingredientes em uma lista Python.",
        "quest_type": "coding", "icon": "⚗️",
        "npc_giver": "Alquimista Mira", "location": "Vila Thornwood",
        "required_level": 3,
        "objectives": json.dumps([]),
        "xp_reward": 120, "gold_reward": 60,
        "coding_question": "A Alquimista precisa de uma lista com 3 ingredientes.\nCrie uma lista chamada 'ingredientes' com: 'erva', 'cristal', 'ouro'\nDepois imprima o segundo elemento (índice 1):",
        "coding_starter_code": "# Crie a lista com os 3 ingredientes\ningredientes = [___, ___, ___]\n\n# Imprima o segundo elemento\nprint(ingredientes[___])",
        "coding_answer": "print(ingredientes[1])",
        "coding_hint": "Listas em Python começam no índice 0. O segundo elemento está no índice 1.",
        "hp_penalty": 20
    },
    {
        "name": "📜 O Laço do Guerreiro",
        "description": "O Capitão precisa treinar 5 soldados. Use um loop para imprimir cada treino!",
        "quest_type": "coding", "icon": "⚔️",
        "npc_giver": "Capitão Aldric", "location": "Vila Thornwood",
        "required_level": 5,
        "objectives": json.dumps([]),
        "xp_reward": 150, "gold_reward": 75,
        "coding_question": "O Capitão treina seus soldados em sequência.\nUse um loop `for` para imprimir 'Soldado X treinou!' para X de 1 a 5:",
        "coding_starter_code": "# Use range() para criar os números de 1 a 5\nfor i in range(___, ___):\n    print(f'Soldado {___} treinou!')",
        "coding_answer": "for i in range(1, 6):",
        "coding_hint": "range(1, 6) gera os números 1, 2, 3, 4, 5. Use f-string: f'Soldado {i} treinou!'",
        "hp_penalty": 25
    },
    {
        "name": "📜 A Classe do Herói",
        "description": "O Arquimago quer que você crie uma classe Python representando um herói!",
        "quest_type": "coding", "icon": "🏆",
        "npc_giver": "Arquimago Zephyr", "location": "Vila Pyrefell",
        "required_level": 10,
        "objectives": json.dumps([]),
        "xp_reward": 300, "gold_reward": 150,
        "coding_question": "Crie uma classe 'Heroi' com:\n- Atributo 'nome' recebido no __init__\n- Método 'apresentar()' que imprime 'Eu sou [nome]!'\nDepois crie um herói chamado 'Arthur' e chame apresentar():",
        "coding_starter_code": "class Heroi:\n    def __init__(self, ___):\n        self.nome = ___\n    \n    def apresentar(self):\n        print(f'Eu sou {___}!')\n\n# Crie o herói e chame o método\nheroi = Heroi(___)\nheroi.___()",
        "coding_answer": "heroi.apresentar()",
        "coding_hint": "Classes em Python usam 'self' para referenciar o objeto atual. __init__ é o construtor.",
        "hp_penalty": 30
    }
]

# ─────────────────────────────────────────────────────────────
# NPCS — Personagens não jogáveis
# ─────────────────────────────────────────────────────────────

NPCS = [
    {
        "name": "Ferreiro Bronn",
        "role": "blacksmith",
        "icon": "⚒️",
        "location": "Vila Initia",
        "dialogue": json.dumps([
            "Bem-vindo à minha forja, aventureiro!",
            "Tenho as melhores armas desta região.",
            "Por um bom preço, posso equipar você para qualquer batalha."
        ]),
        "shop_items": json.dumps(["Espada Enferrujada", "Armadura de Couro", "Elmo Simples", "Botas de Viajante"])
    },
    {
        "name": "Mercante Lyra",
        "role": "merchant",
        "icon": "🛒",
        "location": "Vila Initia",
        "dialogue": json.dumps([
            "Poções, poções! As melhores da cidade!",
            "Viajo por todo o reino para trazer os melhores itens.",
            "Cuide-se bem, aventureiro!"
        ]),
        "shop_items": json.dumps(["Poção de Cura", "Poção de Mana", "Elixir Supremo"])
    },
    {
        "name": "Arquimago Zephyr",
        "role": "quest_giver",
        "icon": "🧙",
        "location": "Vila Initia",
        "dialogue": json.dumps([
            "Ah, um aventureiro! Tenho uma tarefa que requer... habilidade mental.",
            "Python é a linguagem dos magos modernos, meu jovem.",
            "Complete minhas missões e o conhecimento arcano será seu!"
        ]),
        "shop_items": json.dumps(["Bastão Arcano", "Manto do Aprendiz", "Poção de Mana"])
    },
    {
        "name": "Aldeão Thorin",
        "role": "quest_giver",
        "icon": "👨‍🌾",
        "location": "Vila Initia",
        "dialogue": json.dumps([
            "Os ratos estão destruindo nossa colheita!",
            "Preciso de um herói corajoso.",
            "Você parece capaz... vai encarar?"
        ]),
        "shop_items": json.dumps([])
    },
    {
        "name": "Alquimista Mira",
        "role": "alchemist",
        "icon": "⚗️",
        "location": "Vila Thornwood",
        "dialogue": json.dumps([
            "Meus caldeirões borbulham com mistérios!",
            "Cada poção conta uma história.",
            "Tenho ingredientes raros, se souber o que procura."
        ]),
        "shop_items": json.dumps(["Poção de Cura", "Poção de Mana", "Elixir Supremo"])
    },
    {
        "name": "Mestre da Guilda",
        "role": "guild_master",
        "icon": "🏰",
        "location": "Vila Thornwood",
        "dialogue": json.dumps([
            "A Guilda dos Aventureiros está sempre em busca de talentos.",
            "Complete missões para ganhar reputação.",
            "Os maiores heróis começaram aqui, nesta mesma sala."
        ]),
        "shop_items": json.dumps([])
    }
]
