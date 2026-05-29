import React, { useState } from 'react'
import { characterAPI } from '../services/api'
import useGameStore from '../store/gameStore'

const CLASS_INFO = {
  warrior: { name:'Guerreiro', icon:'⚔️', color:'#cc4444' },
  mage:    { name:'Mago',      icon:'🔮', color:'#4444cc' },
  archer:  { name:'Arqueiro',  icon:'🏹', color:'#44aa44' },
  rogue:   { name:'Ladino',    icon:'🗡️', color:'#aa44aa' },
}

export default function ProfileScreen() {
  const { character, refreshCharacter, notify } = useGameStore()
  const [alloc, setAlloc] = useState({ strength:0, intelligence:0, dexterity:0, vitality:0, luck:0 })
  const [saving, setSaving] = useState(false)
  if (!character) return null

  const info = CLASS_INFO[character.char_class]
  const remaining = character.attribute_points - Object.values(alloc).reduce((a,b)=>a+b,0)

  const increment = (attr) => {
    if (remaining <= 0) return
    setAlloc(a => ({...a, [attr]: a[attr]+1}))
  }
  const decrement = (attr) => {
    if (alloc[attr] <= 0) return
    setAlloc(a => ({...a, [attr]: a[attr]-1}))
  }

  const handleSave = async () => {
    const total = Object.values(alloc).reduce((a,b)=>a+b,0)
    if (total === 0) { notify('Nenhum ponto para alocar', 'info'); return }
    setSaving(true)
    try {
      await characterAPI.allocate(character.id, alloc)
      await refreshCharacter()
      setAlloc({ strength:0, intelligence:0, dexterity:0, vitality:0, luck:0 })
      notify('Atributos atualizados!', 'success')
    } catch(e) { notify(e.response?.data?.detail||'Erro','error') }
    setSaving(false)
  }

  return (
    <div style={{ padding:24, maxWidth:700, margin:'0 auto' }}>
      {/* Header */}
      <div className="panel" style={{ padding:'24px 28px', marginBottom:20, textAlign:'center', background:`linear-gradient(180deg,${info.color}22 0%,#120e08 100%)` }}>
        <div style={{ fontSize:'4rem', marginBottom:8 }}>{info.icon}</div>
        <h2 style={{ marginBottom:4, fontSize:'1.8rem' }}>{character.name}</h2>
        <div style={{ color:'var(--color-parchment-dark)', fontSize:'0.85rem', marginBottom:12 }}>
          {info.name} • Nível {character.level}
        </div>
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr 1fr', gap:12, maxWidth:400, margin:'0 auto' }}>
          <MiniStat label="XP" value={`${character.xp}/${character.xp_to_next}`} color="var(--xp-color)" />
          <MiniStat label="Ouro" value={`🪙 ${character.gold}`} color="var(--color-gold)" />
          <MiniStat label="Pontos" value={`✨ ${character.attribute_points}`} color="#a335ee" />
        </div>
      </div>

      {/* Stats + Allocation */}
      <div className="panel" style={{ padding:18, marginBottom:16 }}>
        <div className="panel-title" style={{ marginBottom:12 }}>📊 Atributos</div>
        {remaining > 0 && (
          <div style={{ marginBottom:12, padding:'8px 12px', background:'rgba(240,192,64,0.1)', border:'1px solid var(--color-gold)', borderRadius:6, fontSize:'0.78rem', color:'var(--color-gold)', textAlign:'center' }}>
            ✨ {remaining} pontos disponíveis para alocar
          </div>
        )}
        <div style={{ display:'flex', flexDirection:'column', gap:8 }}>
          {[
            { key:'strength',     label:'Força',        icon:'💪', desc:'Aumenta dano físico' },
            { key:'intelligence', label:'Inteligência', icon:'🧠', desc:'Aumenta dano mágico e mana' },
            { key:'dexterity',    label:'Destreza',     icon:'🎯', desc:'Aumenta velocidade e esquiva' },
            { key:'vitality',     label:'Vitalidade',   icon:'❤️', desc:'Aumenta HP máximo' },
            { key:'luck',         label:'Sorte',        icon:'🍀', desc:'Aumenta chance de crítico' },
          ].map(a => (
            <div key={a.key} style={{ display:'flex', alignItems:'center', gap:10, padding:'8px 12px', background:'rgba(0,0,0,0.3)', borderRadius:6 }}>
              <span style={{ fontSize:'1.2rem', width:24 }}>{a.icon}</span>
              <div style={{ flex:1 }}>
                <div style={{ fontFamily:'var(--font-title)', fontSize:'0.78rem', color:'var(--color-gold)' }}>{a.label}</div>
                <div style={{ fontSize:'0.62rem', color:'var(--color-parchment-dark)' }}>{a.desc}</div>
              </div>
              <div style={{ display:'flex', alignItems:'center', gap:6 }}>
                {remaining > 0 && <button onClick={() => decrement(a.key)} style={{ width:22,height:22,borderRadius:'50%',border:'1px solid rgba(255,255,255,0.2)',background:'rgba(0,0,0,0.4)',color:'white',cursor:'pointer',fontSize:'0.8rem' }}>−</button>}
                <span style={{ fontFamily:'monospace', color:'var(--color-gold)', fontSize:'1rem', minWidth:36, textAlign:'center' }}>
                  {character[a.key]}{alloc[a.key]>0?<span style={{color:'#1eff00',fontSize:'0.75rem'}}> +{alloc[a.key]}</span>:''}
                </span>
                {remaining > 0 && <button onClick={() => increment(a.key)} style={{ width:22,height:22,borderRadius:'50%',border:'1px solid rgba(255,255,255,0.2)',background:'rgba(0,0,0,0.4)',color:'white',cursor:'pointer',fontSize:'0.8rem' }}>+</button>}
              </div>
            </div>
          ))}
        </div>
        {Object.values(alloc).some(v=>v>0) && (
          <button className="btn btn-primary w-full" style={{ marginTop:14, width:'100%' }} onClick={handleSave} disabled={saving}>
            {saving ? '⏳...' : '✨ Confirmar Atributos'}
          </button>
        )}
      </div>

      {/* Combat Stats */}
      <div className="panel" style={{ padding:18 }}>
        <div className="panel-title" style={{ marginBottom:12 }}>⚔️ Stats de Combate</div>
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:8 }}>
          <MiniStat label="HP" value={`${character.hp}/${character.max_hp}`} color="#cc2222" />
          <MiniStat label="Mana" value={`${character.mana}/${character.max_mana}`} color="#2244cc" />
          <MiniStat label="Localização" value={character.current_location} color="var(--color-gold)" />
          <MiniStat label="Nível" value={character.level} color="#a335ee" />
        </div>
      </div>
    </div>
  )
}

function MiniStat({ label, value, color }) {
  return (
    <div style={{ padding:'8px 10px', background:'rgba(0,0,0,0.3)', borderRadius:6, textAlign:'center' }}>
      <div style={{ fontSize:'0.62rem', color:'var(--color-parchment-dark)', marginBottom:4, fontFamily:'var(--font-title)', letterSpacing:'0.05em' }}>{label}</div>
      <div style={{ color, fontFamily:'monospace', fontSize:'0.85rem' }}>{value}</div>
    </div>
  )
}
