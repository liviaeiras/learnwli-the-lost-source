import React from 'react'
import ResourceBar from '../ui/ResourceBar'
import useGameStore from '../../store/gameStore'

const CLASS_ICONS = { warrior:'⚔️', mage:'🔮', archer:'🏹', rogue:'🗡️' }
const CLASS_LABELS = { warrior:'Guerreiro', mage:'Mago', archer:'Arqueiro', rogue:'Ladino' }

export default function CharacterPanel() {
  const { character } = useGameStore()
  if (!character) return null
  return (
    <div className="panel" style={{ margin:8 }}>
      <div className="panel-title">⚔️ Personagem</div>
      <div style={{ padding:'12px 14px' }}>
        <div style={{ textAlign:'center', marginBottom:10 }}>
          <div style={{ fontSize:'2.5rem', lineHeight:1 }}>{CLASS_ICONS[character.char_class]}</div>
          <div style={{ fontFamily:'var(--font-title)',color:'var(--color-gold)',fontSize:'0.95rem',marginTop:4 }}>{character.name}</div>
          <div style={{ fontSize:'0.72rem',color:'var(--color-parchment-dark)' }}>{CLASS_LABELS[character.char_class]} • Nv.{character.level}</div>
        </div>
        <ResourceBar type="hp"   current={character.hp}   max={character.max_hp}   label="HP" />
        <ResourceBar type="mana" current={character.mana} max={character.max_mana} label="MP" />
        <ResourceBar type="xp"   current={character.xp}   max={character.xp_to_next} label="XP" />
        <div style={{ marginTop:10,display:'grid',gridTemplateColumns:'1fr 1fr',gap:4 }}>
          <StatRow icon="💪" label="FOR" value={character.strength}/>
          <StatRow icon="🧠" label="INT" value={character.intelligence}/>
          <StatRow icon="🎯" label="DES" value={character.dexterity}/>
          <StatRow icon="❤️" label="VIT" value={character.vitality}/>
          <StatRow icon="🍀" label="SOR" value={character.luck}/>
          <StatRow icon="🪙" label="Ouro" value={character.gold}/>
        </div>
        {character.attribute_points > 0 && (
          <div style={{ marginTop:8,padding:'6px 10px',background:'rgba(240,192,64,0.1)',border:'1px solid var(--color-gold)',borderRadius:4,textAlign:'center',fontSize:'0.75rem',color:'var(--color-gold)' }}>
            ✨ {character.attribute_points} pontos disponíveis!
          </div>
        )}
        <div style={{ marginTop:8,fontSize:'0.7rem',color:'var(--color-parchment-dark)',textAlign:'center' }}>
          📍 {character.current_location}
        </div>
      </div>
    </div>
  )
}

function StatRow({ icon, label, value }) {
  return (
    <div style={{ display:'flex',alignItems:'center',gap:4,fontSize:'0.72rem',color:'var(--color-parchment)' }}>
      <span>{icon}</span>
      <span style={{ color:'var(--color-parchment-dark)' }}>{label}:</span>
      <span style={{ color:'var(--color-gold)',fontFamily:'monospace' }}>{value}</span>
    </div>
  )
}
