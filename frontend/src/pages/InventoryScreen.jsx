/**
 * src/pages/InventoryScreen.jsx — Tela de Inventário e Equipamentos
 *
 * BUGS CORRIGIDOS:
 *   1. ESTADO 'selling' DECLARADO MAS NUNCA USADO:
 *      const [selling, setSelling] = useState(false) estava declarado
 *      mas nunca era lido nem atualizado. Código morto removido.
 *
 *   2. loadInventory SEM DEPENDÊNCIA ADEQUADA:
 *      useEffect chamava loadInventory(character.id) apenas quando character.id
 *      mudava, o que é correto. Mantido sem alteração pois o comportamento é OK.
 */

import React, { useEffect, useState } from 'react'
import { shopAPI } from '../services/api'
import useGameStore from '../store/gameStore'

const RARITY_COLORS = { common: '#aaaaaa', uncommon: '#1eff00', rare: '#0070dd', epic: '#a335ee', legendary: '#ff8000' }
const RARITY_LABELS = { common: 'Comum', uncommon: 'Incomum', rare: 'Raro', epic: 'Épico', legendary: 'Lendário' }
const TYPE_ICONS    = { weapon: '⚔️', armor: '🛡️', helmet: '⛑️', boots: '👢', ring: '💍', potion: '🧪', quest: '📜', material: '🪨' }

export default function InventoryScreen() {
  const { character, inventory, loadInventory, equipItem, unequipItem, notify, refreshCharacter } = useGameStore()
  const [selected, setSelected] = useState(null)
  // FIX: removido 'const [selling, setSelling] = useState(false)' — era código morto

  useEffect(() => {
    if (character) loadInventory(character.id)
  }, [character?.id]) // eslint-disable-line react-hooks/exhaustive-deps

  const handleSell = async (item) => {
    try {
      const r = await shopAPI.sell(character.id, item.item_id, 1)
      notify(r.data.message, 'success')
      await loadInventory(character.id)
      await refreshCharacter()
      setSelected(null)
    } catch (e) {
      notify(e.response?.data?.detail || 'Erro ao vender', 'error')
    }
  }

  const equippedIds = [
    character?.equipped_weapon,
    character?.equipped_armor,
    character?.equipped_helmet,
    character?.equipped_boots,
    character?.equipped_ring,
  ].filter(Boolean)

  return (
    <div style={{ padding: 20, maxWidth: 900, margin: '0 auto' }}>
      <h2 style={{ marginBottom: 16, fontSize: '1.3rem' }}>🎒 Inventário</h2>

      {/* Slots de Equipamento */}
      <div className="panel" style={{ marginBottom: 16, padding: 14 }}>
        <div className="panel-title" style={{ marginBottom: 10 }}>⚔️ Equipamentos</div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5,1fr)', gap: 8 }}>
          {[
            { slot: 'weapon',  label: 'Arma',      id: character?.equipped_weapon  },
            { slot: 'armor',   label: 'Armadura',  id: character?.equipped_armor   },
            { slot: 'helmet',  label: 'Capacete',  id: character?.equipped_helmet  },
            { slot: 'boots',   label: 'Botas',     id: character?.equipped_boots   },
            { slot: 'ring',    label: 'Anel',      id: character?.equipped_ring    },
          ].map(s => {
            const inv = inventory.find(i => i.item_id === s.id)
            return (
              <div
                key={s.slot}
                style={{
                  padding: '10px 8px', background: 'rgba(0,0,0,0.4)',
                  border: '1px solid rgba(240,192,64,0.2)', borderRadius: 6,
                  textAlign: 'center', cursor: inv ? 'pointer' : 'default',
                }}
                onClick={() => inv && setSelected(inv)}
              >
                <div style={{ fontSize: '1.6rem', marginBottom: 4 }}>
                  {inv ? inv.item.icon : TYPE_ICONS[s.slot]}
                </div>
                <div style={{ fontSize: '0.62rem', fontFamily: 'var(--font-title)', color: inv ? RARITY_COLORS[inv.item.rarity] : 'rgba(255,255,255,0.2)' }}>
                  {inv ? inv.item.name : s.label}
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Grade de Itens */}
      <div className="panel" style={{ padding: 14 }}>
        <div className="panel-title" style={{ marginBottom: 10 }}>Itens ({inventory.length})</div>
        {inventory.length === 0 ? (
          <div style={{ textAlign: 'center', color: 'var(--color-parchment-dark)', padding: 24, fontStyle: 'italic' }}>
            Inventário vazio. Explore cavernas e visite lojas!
          </div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill,minmax(90px,1fr))', gap: 8 }}>
            {inventory.map(inv => (
              <div
                key={inv.id}
                onClick={() => setSelected(inv)}
                style={{
                  padding: '10px 8px',
                  background: selected?.id === inv.id ? 'rgba(240,192,64,0.15)' : 'rgba(0,0,0,0.4)',
                  border: `1px solid ${equippedIds.includes(inv.item_id) ? 'var(--color-gold)' : RARITY_COLORS[inv.item.rarity] + '44'}`,
                  borderRadius: 6, textAlign: 'center', cursor: 'pointer',
                  transition: 'all 0.15s', position: 'relative',
                }}
                onMouseEnter={e => e.currentTarget.style.borderColor = RARITY_COLORS[inv.item.rarity]}
                onMouseLeave={e => e.currentTarget.style.borderColor = equippedIds.includes(inv.item_id) ? 'var(--color-gold)' : RARITY_COLORS[inv.item.rarity] + '44'}
              >
                {equippedIds.includes(inv.item_id) && (
                  <div style={{ position: 'absolute', top: 2, right: 4, fontSize: '0.55rem', color: 'var(--color-gold)' }}>E</div>
                )}
                <div style={{ fontSize: '1.6rem', marginBottom: 4 }}>{inv.item.icon}</div>
                <div style={{ fontSize: '0.6rem', color: RARITY_COLORS[inv.item.rarity], fontFamily: 'var(--font-title)', lineHeight: 1.2, marginBottom: 2 }}>
                  {inv.item.name}
                </div>
                {inv.quantity > 1 && (
                  <div style={{ fontSize: '0.6rem', color: 'rgba(255,255,255,0.5)' }}>x{inv.quantity}</div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Modal de Detalhe do Item */}
      {selected && (
        <div style={{
          position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.7)',
          display: 'flex', alignItems: 'flex-end', justifyContent: 'center',
          zIndex: 100, padding: 16,
        }}>
          <div className="panel" style={{ width: '100%', maxWidth: 480, padding: 20 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 14 }}>
              <span style={{ fontSize: '2.5rem' }}>{selected.item.icon}</span>
              <div>
                <div style={{ fontFamily: 'var(--font-title)', color: RARITY_COLORS[selected.item.rarity], fontSize: '1rem' }}>
                  {selected.item.name}
                </div>
                <div style={{ fontSize: '0.72rem', color: RARITY_COLORS[selected.item.rarity], opacity: 0.8 }}>
                  {RARITY_LABELS[selected.item.rarity]}
                </div>
              </div>
              <button onClick={() => setSelected(null)} style={{ marginLeft: 'auto', background: 'none', border: 'none', color: 'var(--color-gold)', cursor: 'pointer', fontSize: '1.2rem' }}>✕</button>
            </div>

            <div style={{ fontSize: '0.78rem', color: 'var(--color-parchment-dark)', marginBottom: 12, fontStyle: 'italic' }}>
              {selected.item.description}
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 6, marginBottom: 14, fontSize: '0.72rem' }}>
              {selected.item.attack_bonus      > 0 && <Stat label="ATK"     value={`+${selected.item.attack_bonus}`} />}
              {selected.item.defense_bonus     > 0 && <Stat label="DEF"     value={`+${selected.item.defense_bonus}`} />}
              {selected.item.hp_bonus          > 0 && <Stat label="HP Max"  value={`+${selected.item.hp_bonus}`} />}
              {selected.item.mana_bonus        > 0 && <Stat label="MP Max"  value={`+${selected.item.mana_bonus}`} />}
              {selected.item.strength_bonus    > 0 && <Stat label="FOR"     value={`+${selected.item.strength_bonus}`} />}
              {selected.item.intelligence_bonus > 0 && <Stat label="INT"    value={`+${selected.item.intelligence_bonus}`} />}
              {selected.item.heal_amount       > 0 && <Stat label="Cura"    value={`${selected.item.heal_amount} HP`} />}
              {selected.item.mana_restore      > 0 && <Stat label="Restaura" value={`${selected.item.mana_restore} MP`} />}
            </div>

            <div style={{ display: 'flex', gap: 8 }}>
              {['weapon', 'armor', 'helmet', 'boots', 'ring'].includes(selected.item.item_type) && (
                equippedIds.includes(selected.item_id) ? (
                  <button className="btn btn-sm" onClick={() => { unequipItem(selected.item_id); setSelected(null) }}>
                    🔓 Desequipar
                  </button>
                ) : (
                  <button className="btn btn-primary btn-sm" onClick={() => { equipItem(selected.item_id); setSelected(null) }}>
                    ⚔️ Equipar
                  </button>
                )
              )}
              <button
                className="btn btn-danger btn-sm"
                onClick={() => handleSell(selected)}
                disabled={selected.is_equipped}
              >
                🪙 Vender ({selected.item.sell_price}g)
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function Stat({ label, value }) {
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', padding: '3px 8px', background: 'rgba(0,0,0,0.3)', borderRadius: 4 }}>
      <span style={{ color: 'var(--color-parchment-dark)' }}>{label}</span>
      <span style={{ color: 'var(--color-gold)', fontFamily: 'monospace' }}>{value}</span>
    </div>
  )
}
