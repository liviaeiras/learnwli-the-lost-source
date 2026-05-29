import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { characterAPI } from '../services/api'
import useGameStore from '../store/gameStore'

const CLASSES = [
  { id:'warrior', name:'Guerreiro', icon:'⚔️', desc:'Combatente corpo a corpo. Alta vitalidade e força. Perfeito para iniciantes.', stats:'FOR 15 | INT 6 | DES 8 | VIT 14 | HP 140', color:'#cc4444' },
  { id:'mage',    name:'Mago',      icon:'🔮', desc:'Conjurador arcano. Magia poderosa mas frágil. Alto dano mágico.', stats:'FOR 5 | INT 16 | DES 8 | VIT 7 | HP 75', color:'#4444cc' },
  { id:'archer',  name:'Arqueiro',  icon:'🏹', desc:'Atirador preciso. Alta destreza e sorte. Críticos devastadores.', stats:'FOR 9 | INT 10 | DES 16 | VIT 9 | HP 95', color:'#44aa44' },
  { id:'rogue',   name:'Ladino',    icon:'🗡️', desc:'Assassino furtivo. Veneno e ataques surpresa. Alta sorte.', stats:'FOR 11 | INT 9 | DES 15 | VIT 8 | HP 85', color:'#aa44aa' },
]

export default function CharacterCreate() {
  const navigate = useNavigate()
  const { loadCharacter, notify } = useGameStore()
  const [name, setName] = useState('')
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleCreate = async () => {
    if (!name.trim() || !selected) { notify('Preencha nome e classe!','error'); return }
    setLoading(true)
    try {
      const { data } = await characterAPI.create({ name: name.trim(), char_class: selected })
      await loadCharacter(data.id)
      notify(`${data.name} criado com sucesso!`, 'success')
      navigate('/game/town')
    } catch(e) {
      notify(e.response?.data?.detail || 'Erro ao criar personagem','error')
    } finally { setLoading(false) }
  }

  return (
    <div style={{ minHeight:'100vh',background:'radial-gradient(ellipse at center,#1a0f00 0%,#0a0804 60%,#000 100%)',display:'flex',flexDirection:'column',alignItems:'center',justifyContent:'center',padding:32 }}>
      <div style={{ width:'100%',maxWidth:700 }}>
        <h1 style={{ textAlign:'center',marginBottom:8,fontSize:'2rem' }}>Criar Personagem</h1>
        <p style={{ textAlign:'center',color:'var(--color-parchment-dark)',marginBottom:32,fontStyle:'italic' }}>Escolha sua classe e comece sua jornada</p>

        {/* Name Input */}
        <div style={{ marginBottom:24,textAlign:'center' }}>
          <label style={{ fontFamily:'var(--font-title)',color:'var(--color-gold)',fontSize:'0.8rem',letterSpacing:'0.1em',display:'block',marginBottom:8 }}>NOME DO AVENTUREIRO</label>
          <input value={name} onChange={e => setName(e.target.value)} maxLength={50}
            placeholder="Digite seu nome..."
            style={{ fontFamily:'var(--font-body)',fontSize:'1.1rem',padding:'10px 18px',background:'rgba(0,0,0,0.6)',border:'2px solid var(--color-gold)',borderRadius:6,color:'var(--color-parchment)',width:'100%',maxWidth:320,outline:'none',textAlign:'center' }}
          />
        </div>

        {/* Class Selection */}
        <div style={{ display:'grid',gridTemplateColumns:'1fr 1fr',gap:14,marginBottom:32 }}>
          {CLASSES.map(cls => (
            <div key={cls.id} onClick={() => setSelected(cls.id)}
              style={{ padding:18,borderRadius:8,cursor:'pointer',border:`2px solid ${selected===cls.id ? cls.color : 'rgba(240,192,64,0.2)'}`,background: selected===cls.id ? `rgba(${cls.id==='warrior'?'204,68,68':cls.id==='mage'?'68,68,204':cls.id==='archer'?'68,170,68':'170,68,170'},0.1)` : 'rgba(0,0,0,0.4)',transition:'all 0.15s',transform: selected===cls.id ? 'scale(1.02)' : 'scale(1)' }}>
              <div style={{ fontSize:'2.5rem',textAlign:'center',marginBottom:8 }}>{cls.icon}</div>
              <div style={{ fontFamily:'var(--font-title)',color: selected===cls.id ? cls.color : 'var(--color-gold)',fontSize:'1rem',textAlign:'center',marginBottom:6 }}>{cls.name}</div>
              <div style={{ fontSize:'0.75rem',color:'var(--color-parchment-dark)',textAlign:'center',marginBottom:8,lineHeight:1.4 }}>{cls.desc}</div>
              <div style={{ fontSize:'0.62rem',color:'rgba(255,255,255,0.4)',textAlign:'center',fontFamily:'monospace' }}>{cls.stats}</div>
            </div>
          ))}
        </div>

        <div style={{ display:'flex',gap:12,justifyContent:'center' }}>
          <button className="btn btn-sm" onClick={() => navigate('/')}>← Voltar</button>
          <button className="btn btn-primary btn-lg" onClick={handleCreate} disabled={loading||!name||!selected}>
            {loading ? '⏳ Criando...' : '⚔️ Começar Aventura'}
          </button>
        </div>
      </div>
    </div>
  )
}
