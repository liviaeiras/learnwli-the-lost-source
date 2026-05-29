import React from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import useGameStore from '../../store/gameStore'

const NAV = [
  { path:'/game/town',      label:'🏘️ Vila' },
  { path:'/game/cave',      label:'🕳️ Caverna' },
  { path:'/game/quests',    label:'📜 Missões' },
  { path:'/game/inventory', label:'🎒 Inventário' },
  { path:'/game/skills',    label:'✨ Skills' },
  { path:'/game/profile',   label:'📊 Perfil' },
]

export default function TopBar() {
  const navigate = useNavigate()
  const location = useLocation()
  const { character } = useGameStore()
  return (
    <div style={{ background:'linear-gradient(180deg,#1e1810 0%,#0a0804 100%)',borderBottom:'2px solid var(--color-gold)',display:'flex',alignItems:'center',padding:'0 12px',gap:4,position:'relative',zIndex:10 }}>
      <span style={{ fontFamily:'var(--font-title)',color:'var(--color-gold)',fontSize:'1rem',marginRight:8,textShadow:'0 0 8px rgba(240,192,64,0.5)' }}>⚔️ CodeQuest</span>
      {NAV.map(n => (
        <button key={n.path} onClick={() => navigate(n.path)}
          style={{ fontFamily:'var(--font-title)',fontSize:'0.72rem',padding:'6px 10px',border:'none',borderRadius:4,cursor:'pointer',
            background: location.pathname === n.path ? 'rgba(240,192,64,0.2)' : 'transparent',
            color: location.pathname === n.path ? 'var(--color-gold)' : 'var(--color-parchment-dark)',
            borderBottom: location.pathname === n.path ? '2px solid var(--color-gold)' : '2px solid transparent',
            transition:'all 0.15s' }}>
          {n.label}
        </button>
      ))}
      <div style={{ marginLeft:'auto',fontSize:'0.72rem',fontFamily:'var(--font-title)',color:'var(--color-gold)' }}>
        🪙 {character?.gold || 0}
      </div>
    </div>
  )
}
