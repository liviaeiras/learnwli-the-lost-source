import React, { useEffect, useState } from 'react'
import Modal from '../ui/Modal'
import { shopAPI } from '../../services/api'
import useGameStore from '../../store/gameStore'

const RARITY_COLORS = { common:'#aaa', uncommon:'#1eff00', rare:'#0070dd', epic:'#a335ee', legendary:'#ff8000' }

export default function ShopModal({ npc, onClose }) {
  const { character, loadCharacter, notify } = useGameStore()
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    shopAPI.items().then(r => {
      const npcItems = JSON.parse(npc.shop_items || '[]')
      setItems(r.data.filter(i => npcItems.includes(i.name)))
      setLoading(false)
    })
  }, [npc])

  const handleBuy = async (item) => {
    try {
      const r = await shopAPI.buy(character.id, item.id)
      notify(r.data.message, 'success')
      await loadCharacter(character.id)
    } catch(e) {
      notify(e.response?.data?.detail || 'Erro', 'error')
    }
  }

  return (
    <Modal title={`🛒 Loja de ${npc.name}`} onClose={onClose}>
      <div style={{ marginBottom:10, fontSize:'0.8rem', color:'var(--color-gold)' }}>
        🪙 Seu ouro: {character?.gold}
      </div>
      {loading ? <div className="loading-spinner" style={{ minHeight:80 }}>Carregando...</div> :
        <div style={{ display:'flex', flexDirection:'column', gap:8 }}>
          {items.map(item => (
            <div key={item.id} style={{ display:'flex', alignItems:'center', gap:10, padding:'8px 10px', background:'rgba(0,0,0,0.3)', borderRadius:6, border:`1px solid ${RARITY_COLORS[item.rarity]}33` }}>
              <span style={{ fontSize:'1.5rem' }}>{item.icon}</span>
              <div style={{ flex:1 }}>
                <div style={{ fontFamily:'var(--font-title)', color: RARITY_COLORS[item.rarity], fontSize:'0.8rem' }}>{item.name}</div>
                <div style={{ fontSize:'0.67rem', color:'var(--color-parchment-dark)' }}>
                  {item.attack_bonus > 0 && `ATK +${item.attack_bonus} `}
                  {item.defense_bonus > 0 && `DEF +${item.defense_bonus} `}
                  {item.heal_amount > 0 && `Cura ${item.heal_amount} `}
                  {item.mana_restore > 0 && `MP +${item.mana_restore} `}
                  {item.required_level > 1 && `• Nv.${item.required_level}+`}
                </div>
              </div>
              <div style={{ textAlign:'right' }}>
                <div style={{ color:'var(--color-gold)', fontSize:'0.8rem', fontFamily:'monospace' }}>🪙 {item.buy_price}</div>
                <button className="btn btn-sm" onClick={() => handleBuy(item)} disabled={character?.gold < item.buy_price}>Comprar</button>
              </div>
            </div>
          ))}
        </div>
      }
    </Modal>
  )
}
