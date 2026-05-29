import React, { useEffect, useState } from 'react'
import { questAPI } from '../services/api'
import useGameStore from '../store/gameStore'

const STATUS_COLORS = { available:'#aaaaaa', active:'#f0c040', completed:'#1eff00', failed:'#cc2222' }
const STATUS_LABELS = { available:'Disponível', active:'Em Andamento', completed:'Completa', failed:'Falhou' }
const TYPE_ICONS = { combat:'⚔️', explore:'🗺️', delivery:'📦', coding:'💻' }

export default function QuestsScreen() {
  const { character, loadQuests, quests, refreshCharacter, notify } = useGameStore()
  const [selected, setSelected] = useState(null)
  const [codingAnswer, setCodingAnswer] = useState('')
  const [codingResult, setCodingResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [filter, setFilter] = useState('all')

  useEffect(() => {
    if (character) loadQuests(character.id)
  }, [character?.id])

  const handleAccept = async (quest) => {
    try {
      await questAPI.accept(character.id, quest.id)
      await loadQuests(character.id)
      notify(`Missão "${quest.name}" aceita!`, 'success')
    } catch(e) { notify(e.response?.data?.detail||'Erro','error') }
  }

  const handleSubmitCoding = async () => {
    if (!codingAnswer.trim()) return
    setLoading(true)
    try {
      const r = await questAPI.submitCoding(character.id, selected.id, codingAnswer)
      setCodingResult(r.data)
      if (r.data.correct) {
        await loadQuests(character.id)
        await refreshCharacter()
      }
    } catch(e) { notify(e.response?.data?.detail||'Erro','error') }
    setLoading(false)
  }

  const filtered = filter === 'all' ? quests : quests.filter(q => q.status === filter || q.quest_type === filter)

  return (
    <div style={{ padding:20, maxWidth:900, margin:'0 auto' }}>
      <h2 style={{ marginBottom:12, fontSize:'1.3rem' }}>📜 Missões</h2>

      {/* Filter */}
      <div style={{ display:'flex', gap:6, marginBottom:16, flexWrap:'wrap' }}>
        {['all','active','completed','coding'].map(f => (
          <button key={f} onClick={() => setFilter(f)} className="btn btn-sm"
            style={{ borderColor: filter===f ? 'var(--color-gold)' : 'rgba(240,192,64,0.2)', background: filter===f ? 'rgba(240,192,64,0.15)' : '' }}>
            {f==='all'?'📋 Todas':f==='active'?'⚔️ Ativas':f==='completed'?'✅ Completas':'💻 Programação'}
          </button>
        ))}
      </div>

      <div style={{ display:'grid', gridTemplateColumns: selected ? '1fr 1fr' : '1fr', gap:16 }}>
        {/* Quest List */}
        <div style={{ display:'flex', flexDirection:'column', gap:10 }}>
          {filtered.length === 0 ? (
            <div className="panel" style={{ padding:24, textAlign:'center', color:'var(--color-parchment-dark)', fontStyle:'italic' }}>
              Nenhuma missão encontrada
            </div>
          ) : filtered.map(q => (
            <div key={q.id} onClick={() => { setSelected(q); setCodingAnswer(''); setCodingResult(null) }}
              className="panel" style={{ padding:'14px 16px', cursor:'pointer', borderColor: selected?.id===q.id ? 'var(--color-gold)' : '',
                background: selected?.id===q.id ? 'rgba(240,192,64,0.05)' : '', transition:'all 0.15s' }}>
              <div style={{ display:'flex', alignItems:'flex-start', gap:10 }}>
                <span style={{ fontSize:'1.5rem' }}>{q.icon}</span>
                <div style={{ flex:1 }}>
                  <div style={{ display:'flex', alignItems:'center', gap:6, marginBottom:2 }}>
                    <span style={{ fontFamily:'var(--font-title)', color:'var(--color-gold)', fontSize:'0.82rem' }}>{q.name}</span>
                    <span style={{ fontSize:'0.6rem', color:STATUS_COLORS[q.status] }}>● {STATUS_LABELS[q.status]}</span>
                  </div>
                  <div style={{ fontSize:'0.7rem', color:'var(--color-parchment-dark)', marginBottom:6, lineHeight:1.4 }}>{q.description}</div>
                  <div style={{ display:'flex', gap:10, fontSize:'0.65rem' }}>
                    <span style={{ color:'#cc8800' }}>🏆 {q.xp_reward} XP</span>
                    <span style={{ color:'var(--color-gold)' }}>🪙 {q.gold_reward}</span>
                    <span style={{ color:'rgba(255,255,255,0.4)' }}>{TYPE_ICONS[q.quest_type]} {q.quest_type}</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Quest Detail */}
        {selected && (
          <div className="panel" style={{ padding:20, position:'sticky', top:0, alignSelf:'start' }}>
            <div style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start', marginBottom:14 }}>
              <div>
                <h3 style={{ fontSize:'1rem', marginBottom:4 }}>{selected.name}</h3>
                <div style={{ fontSize:'0.7rem', color:'var(--color-parchment-dark)' }}>
                  📍 {selected.location} • 👤 {selected.npc_giver} • Nv.{selected.required_level}+
                </div>
              </div>
              <button onClick={() => setSelected(null)} style={{ background:'none', border:'none', color:'var(--color-gold)', cursor:'pointer' }}>✕</button>
            </div>

            <div style={{ fontSize:'0.78rem', color:'var(--color-parchment-dark)', marginBottom:14, lineHeight:1.6, fontStyle:'italic' }}>
              {selected.description}
            </div>

            {/* Coding Quest */}
            {selected.quest_type === 'coding' && (
              <div>
                <div style={{ padding:'12px 14px', background:'rgba(0,0,0,0.5)', border:'1px solid rgba(240,192,64,0.2)', borderRadius:6, marginBottom:12 }}>
                  <div style={{ fontFamily:'var(--font-title)', color:'var(--color-gold)', fontSize:'0.72rem', marginBottom:8 }}>📋 Desafio</div>
                  <p style={{ fontSize:'0.78rem', color:'var(--color-parchment)', lineHeight:1.6, whiteSpace:'pre-wrap' }}>{selected.coding_question}</p>
                </div>
                {selected.coding_starter_code && (
                  <div style={{ marginBottom:12 }}>
                    <div style={{ fontFamily:'var(--font-title)', color:'var(--color-gold)', fontSize:'0.7rem', marginBottom:6 }}>🖥️ Código Inicial</div>
                    <pre style={{ background:'#0d1117', border:'1px solid rgba(255,255,255,0.1)', borderRadius:6, padding:'10px 12px', fontSize:'0.75rem', color:'#e6edf3', overflowX:'auto', fontFamily:'monospace', lineHeight:1.6 }}>
                      {selected.coding_starter_code}
                    </pre>
                  </div>
                )}
                <div style={{ marginBottom:12 }}>
                  <div style={{ fontFamily:'var(--font-title)', color:'var(--color-gold)', fontSize:'0.7rem', marginBottom:6 }}>✍️ Sua Resposta</div>
                  <textarea value={codingAnswer} onChange={e => setCodingAnswer(e.target.value)}
                    placeholder="Digite a linha de código que completa o desafio..."
                    style={{ width:'100%', minHeight:80, padding:'10px 12px', background:'#0d1117', border:'1px solid rgba(240,192,64,0.3)', borderRadius:6, color:'#e6edf3', fontFamily:'monospace', fontSize:'0.8rem', resize:'vertical', outline:'none', boxSizing:'border-box' }}
                  />
                </div>
                {codingResult && (
                  <div style={{ padding:'10px 14px', borderRadius:6, marginBottom:12,
                    background: codingResult.correct ? 'rgba(30,255,0,0.1)' : 'rgba(204,34,34,0.1)',
                    border: `1px solid ${codingResult.correct ? '#1eff00' : '#cc2222'}` }}>
                    <div style={{ fontSize:'0.8rem', color: codingResult.correct ? '#1eff00' : '#ff6666', fontFamily:'var(--font-title)' }}>
                      {codingResult.message}
                    </div>
                    {codingResult.hint && (
                      <div style={{ marginTop:8, fontSize:'0.72rem', color:'var(--color-gold)', opacity:0.8 }}>
                        💡 Dica: {codingResult.hint}
                      </div>
                    )}
                  </div>
                )}
                {selected.status !== 'completed' && (
                  <button className="btn btn-primary w-full" onClick={handleSubmitCoding} disabled={loading || !codingAnswer.trim()} style={{ width:'100%' }}>
                    {loading ? '⏳ Verificando...' : '💻 Enviar Resposta'}
                  </button>
                )}
              </div>
            )}

            {/* Normal Quest */}
            {selected.quest_type !== 'coding' && (
              <div>
                <div style={{ display:'flex', gap:12, marginBottom:14, fontSize:'0.75rem' }}>
                  <div style={{ flex:1, padding:'8px 10px', background:'rgba(0,0,0,0.3)', borderRadius:6, textAlign:'center' }}>
                    <div style={{ color:'rgba(255,255,255,0.4)', marginBottom:2 }}>Recompensa XP</div>
                    <div style={{ color:'#cc8800' }}>🏆 {selected.xp_reward}</div>
                  </div>
                  <div style={{ flex:1, padding:'8px 10px', background:'rgba(0,0,0,0.3)', borderRadius:6, textAlign:'center' }}>
                    <div style={{ color:'rgba(255,255,255,0.4)', marginBottom:2 }}>Recompensa Ouro</div>
                    <div style={{ color:'var(--color-gold)' }}>🪙 {selected.gold_reward}</div>
                  </div>
                </div>
                {selected.status === 'available' && (
                  <button className="btn btn-primary w-full" onClick={() => handleAccept(selected)} style={{ width:'100%' }}>
                    📜 Aceitar Missão
                  </button>
                )}
                {selected.status === 'active' && (
                  <div style={{ padding:'8px 12px', background:'rgba(240,192,64,0.1)', border:'1px solid rgba(240,192,64,0.3)', borderRadius:6, fontSize:'0.75rem', color:'var(--color-gold)', textAlign:'center' }}>
                    ⚔️ Missão em andamento! Complete os objetivos.
                  </div>
                )}
                {selected.status === 'completed' && (
                  <div style={{ padding:'8px 12px', background:'rgba(30,255,0,0.1)', border:'1px solid #1eff00', borderRadius:6, fontSize:'0.75rem', color:'#1eff00', textAlign:'center' }}>
                    ✅ Missão completa!
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
