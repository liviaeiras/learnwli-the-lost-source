import React, { useEffect, useState } from 'react'
import { skillsAPI } from '../services/api'
import useGameStore from '../store/gameStore'

export default function SkillTreeScreen() {
  const { character, characterSkills, loadCharacterSkills, refreshCharacter, notify } = useGameStore()
  const [allSkills, setAllSkills] = useState([])
  const [learning, setLearning] = useState(null)

  useEffect(() => {
    if (character) {
      skillsAPI.byClass(character.char_class).then(r => setAllSkills(r.data))
      loadCharacterSkills(character.id)
    }
  }, [character?.id])

  const learnedIds = characterSkills.map(cs => cs.skill_id)

  const handleLearn = async (skill) => {
    setLearning(skill.id)
    try {
      const r = await skillsAPI.learn(character.id, skill.id)
      notify(r.data.message, 'success')
      await loadCharacterSkills(character.id)
      await refreshCharacter()
    } catch(e) { notify(e.response?.data?.detail||'Erro','error') }
    setLearning(null)
  }

  const TYPE_COLORS = { attack:'#cc4444', heal:'#44cc44', buff:'#4444cc', debuff:'#aa44aa' }
  const TYPE_LABELS = { attack:'Ataque', heal:'Cura', buff:'Buff', debuff:'Debuff' }

  return (
    <div style={{ padding:24, maxWidth:800, margin:'0 auto' }}>
      <h2 style={{ marginBottom:6, fontSize:'1.3rem' }}>✨ Árvore de Habilidades</h2>
      <p style={{ color:'var(--color-parchment-dark)', fontSize:'0.8rem', marginBottom:20, fontStyle:'italic' }}>
        Custo: Nível × 50 ouro • Ouro atual: 🪙{character?.gold}
      </p>
      <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:14 }}>
        {allSkills.map(skill => {
          const learned = learnedIds.includes(skill.id)
          const canLearn = character?.level >= skill.required_level && !learned
          const cost = skill.required_level * 50
          const canAfford = character?.gold >= cost
          return (
            <div key={skill.id} className="panel" style={{ padding:16, opacity: learned ? 1 : canLearn ? 1 : 0.6,
              borderColor: learned ? 'var(--color-gold)' : 'rgba(240,192,64,0.2)',
              background: learned ? 'linear-gradient(180deg,rgba(240,192,64,0.08) 0%,#120e08 100%)' : undefined }}>
              <div style={{ display:'flex', alignItems:'flex-start', gap:12, marginBottom:10 }}>
                <div style={{ fontSize:'2rem', background:'rgba(0,0,0,0.4)', borderRadius:8, padding:'6px 8px', border:`1px solid ${TYPE_COLORS[skill.skill_type]}44` }}>
                  {skill.icon}
                </div>
                <div style={{ flex:1 }}>
                  <div style={{ display:'flex', alignItems:'center', gap:6, marginBottom:2 }}>
                    <span style={{ fontFamily:'var(--font-title)', color: learned ? 'var(--color-gold)' : 'var(--color-parchment)', fontSize:'0.85rem' }}>{skill.name}</span>
                    <span style={{ fontSize:'0.6rem', padding:'2px 6px', borderRadius:3, background:`${TYPE_COLORS[skill.skill_type]}22`, color:TYPE_COLORS[skill.skill_type], border:`1px solid ${TYPE_COLORS[skill.skill_type]}44` }}>
                      {TYPE_LABELS[skill.skill_type]}
                    </span>
                  </div>
                  <div style={{ fontSize:'0.7rem', color:'var(--color-parchment-dark)', lineHeight:1.4 }}>{skill.description}</div>
                </div>
              </div>
              <div style={{ display:'grid', gridTemplateColumns:'repeat(3,1fr)', gap:4, marginBottom:10, fontSize:'0.65rem' }}>
                <MiniInfo label="MP" value={skill.mana_cost} />
                <MiniInfo label="Nv. Min" value={skill.required_level} />
                {skill.damage_multiplier > 1 && <MiniInfo label="Dmg" value={`×${skill.damage_multiplier}`} />}
                {skill.heal_amount > 0 && <MiniInfo label="Cura" value={skill.heal_amount} />}
                {skill.buff_type && <MiniInfo label={skill.buff_type} value={`+${(skill.buff_value*100).toFixed(0)}%`} />}
              </div>
              <div style={{ display:'flex', alignItems:'center', justifyContent:'space-between' }}>
                <span style={{ fontSize:'0.68rem', color:'var(--color-gold)' }}>🪙 {cost} ouro</span>
                {learned ? (
                  <span style={{ fontSize:'0.7rem', color:'#1eff00', fontFamily:'var(--font-title)' }}>✓ Aprendida</span>
                ) : (
                  <button className="btn btn-sm" onClick={() => handleLearn(skill)}
                    disabled={!canLearn || !canAfford || learning===skill.id}
                    title={!canLearn && !learned ? `Requer Nível ${skill.required_level}` : !canAfford ? `Precisa de ${cost} ouro` : ''}>
                    {learning===skill.id ? '⏳' : canLearn && canAfford ? '📖 Aprender' : `🔒 Nv.${skill.required_level}`}
                  </button>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

function MiniInfo({ label, value }) {
  return (
    <div style={{ textAlign:'center', padding:'3px 4px', background:'rgba(0,0,0,0.3)', borderRadius:4 }}>
      <div style={{ color:'rgba(255,255,255,0.3)', fontSize:'0.58rem' }}>{label}</div>
      <div style={{ color:'var(--color-parchment)', fontFamily:'monospace', fontSize:'0.7rem' }}>{value}</div>
    </div>
  )
}
