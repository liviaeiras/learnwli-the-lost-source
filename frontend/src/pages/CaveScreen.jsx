import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { combatAPI } from '../services/api'
import useGameStore from '../store/gameStore'

export default function CaveScreen() {
  const { character, setCombatSession, notify } = useGameStore()
  const navigate = useNavigate()
  const [monsters, setMonsters] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (character?.current_location) {
      combatAPI.monstersByLoc(character.current_location)
        .then(r => { setMonsters(r.data); setLoading(false) })
        .catch(() => setLoading(false))
    }
  }, [character?.current_location])

  const handleFight = async (monster) => {
    if (character.hp <= 0) { notify('Você está sem HP! Use uma poção.', 'error'); return }
    try {
      const { data } = await combatAPI.start(character.id, monster.id)
      setCombatSession(data)
      navigate('/game/combat')
    } catch(e) {
      notify(e.response?.data?.detail || 'Erro ao iniciar combate', 'error')
    }
  }

  const getDifficultyColor = (monsterLv) => {
    const diff = monsterLv - character?.level
    if (diff <= -3) return '#aaaaaa'
    if (diff <= 0)  return '#1eff00'
    if (diff <= 3)  return '#ffaa00'
    return '#ff4444'
  }

  const getDifficultyLabel = (monsterLv) => {
    const diff = monsterLv - character?.level
    if (diff <= -3) return 'Fácil'
    if (diff <= 0)  return 'Moderado'
    if (diff <= 3)  return 'Difícil'
    return '💀 Perigoso'
  }

  return (
    <div style={{ padding:24, maxWidth:800, margin:'0 auto' }}>
      <div className="panel" style={{ marginBottom:20, padding:'18px 24px', textAlign:'center' }}>
        <div style={{ fontSize:'2.5rem', marginBottom:8 }}>🕳️</div>
        <h2 style={{ marginBottom:4 }}>{character?.current_location}</h2>
        <p style={{ color:'var(--color-parchment-dark)', fontSize:'0.85rem', fontStyle:'italic' }}>
          Monstros espreitam nas sombras. Escolha seu inimigo com sabedoria.
        </p>
      </div>

      {loading ? (
        <div className="loading-spinner">Procurando monstros...</div>
      ) : monsters.length === 0 ? (
        <div className="panel" style={{ padding:24, textAlign:'center', color:'var(--color-parchment-dark)' }}>
          Nenhum monstro nesta localização.
          <br /><br />
          <button className="btn" onClick={() => navigate('/game/town')}>← Voltar à Vila</button>
        </div>
      ) : (
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:14 }}>
          {monsters.map(m => (
            <div key={m.id} className="panel" style={{ padding:'18px 20px', cursor:'pointer', transition:'all 0.2s' }}
              onMouseEnter={e => e.currentTarget.style.boxShadow='0 0 20px rgba(240,192,64,0.2)'}
              onMouseLeave={e => e.currentTarget.style.boxShadow=''}>
              <div style={{ display:'flex', alignItems:'flex-start', gap:14, marginBottom:14 }}>
                <div style={{ fontSize:'3rem', lineHeight:1 }}>{m.icon}</div>
                <div style={{ flex:1 }}>
                  <div style={{ fontFamily:'var(--font-title)', color:'var(--color-gold)', fontSize:'0.95rem', marginBottom:2 }}>{m.name}</div>
                  <div style={{ fontSize:'0.7rem', marginBottom:4 }}>
                    <span style={{ color: getDifficultyColor(m.level) }}>● {getDifficultyLabel(m.level)}</span>
                    <span style={{ color:'var(--color-parchment-dark)', marginLeft:8 }}>Nv.{m.level}</span>
                  </div>
                  <div style={{ fontSize:'0.72rem', color:'var(--color-parchment-dark)', fontStyle:'italic', lineHeight:1.4 }}>{m.description}</div>
                </div>
              </div>
              <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr 1fr', gap:6, marginBottom:14, fontSize:'0.68rem' }}>
                <StatPill label="HP" value={m.hp} color="#cc2222" />
                <StatPill label="ATK" value={m.attack} color="#cc8800" />
                <StatPill label="DEF" value={m.defense} color="#2244cc" />
              </div>
              <div style={{ fontSize:'0.68rem', color:'var(--color-parchment-dark)', marginBottom:12 }}>
                🏆 {m.xp_reward} XP • 🪙 {m.gold_reward_min}–{m.gold_reward_max} Ouro
              </div>
              <button className="btn btn-primary w-full" onClick={() => handleFight(m)}
                style={{ width:'100%', padding:'8px 0', fontSize:'0.8rem' }}>
                ⚔️ Lutar
              </button>
            </div>
          ))}
        </div>
      )}

      <div style={{ marginTop:16, textAlign:'center' }}>
        <button className="btn btn-sm" onClick={() => navigate('/game/town')}>← Voltar à Vila</button>
      </div>
    </div>
  )
}

function StatPill({ label, value, color }) {
  return (
    <div style={{ background:'rgba(0,0,0,0.4)', border:`1px solid ${color}33`, borderRadius:4, padding:'4px 6px', textAlign:'center' }}>
      <div style={{ color:'rgba(255,255,255,0.4)', fontSize:'0.6rem' }}>{label}</div>
      <div style={{ color, fontFamily:'monospace', fontSize:'0.75rem', fontWeight:'bold' }}>{value}</div>
    </div>
  )
}
