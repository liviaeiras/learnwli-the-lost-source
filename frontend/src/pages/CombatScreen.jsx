/**
 * src/pages/CombatScreen.jsx — Tela de Combate por Turnos
 *
 * BUGS CORRIGIDOS:
 *   1. INVENTÁRIO NÃO RECARREGADO APÓS LOOT:
 *      Quando o personagem vencia o combate e recebia loot (itens),
 *      o inventário no store NÃO era recarregado. Se o jogador fosse
 *      para a tela de inventário logo após, os itens não apareciam
 *      até que loadInventory() fosse chamado de outro lugar.
 *      Correção: após vitória com loot, chama loadInventory(character.id).
 *
 *   2. combatSession NO STORE DESATUALIZADO:
 *      Após cada ação, setState(data) atualizava o estado local, mas
 *      setCombatSession() no store recebia apenas { session_id } sem o
 *      estado mais recente. Se o usuário navegasse para outra tela e
 *      voltasse, veria o estado inicial de combate (desatualizado).
 *      Correção: setCombatSession recebe o estado completo após cada ação.
 */

import React, { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { combatAPI } from '../services/api'
import useGameStore from '../store/gameStore'

export default function CombatScreen() {
  const {
    character, combatSession, setCombatSession, clearCombatSession,
    refreshCharacter, loadInventory, notify, characterSkills,
  } = useGameStore()

  const navigate    = useNavigate()
  const [state, setState]       = useState(combatSession)
  const [loading, setLoading]   = useState(false)
  const [showLoot, setShowLoot] = useState(false)
  const logRef = useRef(null)

  // Auto-scroll do log de combate
  useEffect(() => {
    if (logRef.current) logRef.current.scrollTop = logRef.current.scrollHeight
  }, [state?.combat_log])

  // Se não tem sessão ativa, volta para a caverna
  if (!combatSession) {
    navigate('/game/cave')
    return null
  }

  const isOver = state?.status !== 'active'
  const won    = state?.status === 'won'
  const fled   = state?.status === 'fled'

  const doAction = async (action) => {
    if (loading || isOver) return
    setLoading(true)
    try {
      const { data } = await combatAPI.action(combatSession.session_id, action)
      setState(data)

      // FIX: atualiza o combatSession no store com o estado completo
      // Antes: setCombatSession({ ...combatSession, session_id: ... }) — não atualizava
      setCombatSession(data)

      if (data.status !== 'active') {
        await refreshCharacter()

        // FIX: recarrega inventário após vitória para refletir o loot recebido
        if (data.loot?.length > 0) {
          await loadInventory(character.id)
          setShowLoot(true)
        }
      }
    } catch (e) {
      notify(e.response?.data?.detail || 'Erro no combate', 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleFlee   = ()        => doAction({ action: 'flee' })
  const handleAttack = ()        => doAction({ action: 'attack' })
  const handleSkill  = (skillId) => doAction({ action: 'skill', skill_id: skillId })

  const hpPct   = s => Math.max(0, (s.character_hp  / (s.character_max_hp || 1)) * 100)
  const mhpPct  = s => Math.max(0, (s.monster_hp    / (s.monster_max_hp   || 1)) * 100)
  const manaPct = s => Math.max(0, (s.character_mana / (character?.max_mana || 1)) * 100)

  const LOG_COLORS = {
    attack: '#f0c040', skill: '#a335ee', heal: '#1eff00', buff: '#0070dd',
    defeat: '#cc2222', victory: '#f0c040', level_up: '#ff8000',
    start: 'rgba(255,255,255,0.4)', poison: '#44aa00', flee: '#cccccc',
  }

  return (
    <div style={{
      padding: 16, maxWidth: 850, margin: '0 auto',
      display: 'grid', gridTemplateRows: 'auto 1fr auto',
      gap: 12, minHeight: 'calc(100vh - 52px)',
    }}>
      {/* ── COMBATENTES ─────────────────────────────────────── */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr auto 1fr', gap: 12, alignItems: 'center' }}>
        {/* Personagem */}
        <div className="panel" style={{ padding: 14 }}>
          <div style={{ fontFamily: 'var(--font-title)', color: 'var(--color-gold)', fontSize: '0.8rem', marginBottom: 8 }}>
            {character?.name}
          </div>
          <HPBar pct={hpPct(state || {})}   current={state?.character_hp   || 0} max={state?.character_max_hp || 1} color="#cc2222" label="HP" />
          <HPBar pct={manaPct(state || {})} current={state?.character_mana || 0} max={character?.max_mana    || 1} color="#2244cc" label="MP" />
        </div>

        <div style={{ textAlign: 'center', fontFamily: 'var(--font-title)', color: 'var(--color-gold)', fontSize: '1.1rem' }}>
          ⚔️<br />VS<br />⚔️
        </div>

        {/* Monstro */}
        <div className="panel" style={{ padding: 14 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
            <span style={{ fontSize: '1.8rem' }}>{state?.monster?.icon}</span>
            <div>
              <div style={{ fontFamily: 'var(--font-title)', color: '#ff6666', fontSize: '0.8rem' }}>
                {state?.monster?.name}
              </div>
              <div style={{ fontSize: '0.65rem', color: 'var(--color-parchment-dark)' }}>
                Nv.{state?.monster?.level}
              </div>
            </div>
          </div>
          <HPBar pct={mhpPct(state || {})} current={state?.monster_hp || 0} max={state?.monster_max_hp || 1} color="#8b0000" label="HP" />
        </div>
      </div>

      {/* ── LOG DE COMBATE ──────────────────────────────────── */}
      <div className="panel" style={{ overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
        <div className="panel-title">📜 Registro de Combate — Turno {state?.turn_number}</div>
        <div
          ref={logRef}
          style={{
            flex: 1, overflowY: 'auto', padding: '10px 14px',
            display: 'flex', flexDirection: 'column', gap: 4, maxHeight: 300,
          }}
        >
          {(state?.combat_log || []).map((entry, i) => (
            <div key={i} style={{
              fontSize: '0.78rem',
              color: LOG_COLORS[entry.action] || 'var(--color-parchment)',
              padding: '3px 0',
              borderBottom: '1px solid rgba(255,255,255,0.04)',
            }}>
              {entry.message}
            </div>
          ))}
        </div>
      </div>

      {/* ── AÇÕES ───────────────────────────────────────────── */}
      <div className="panel" style={{ padding: 14 }}>
        {isOver ? (
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '1.5rem', marginBottom: 8 }}>
              {won ? '🏆' : fled ? '🏃' : '💀'}
            </div>
            <div style={{
              fontFamily: 'var(--font-title)',
              color: won ? 'var(--color-gold)' : fled ? '#cccccc' : '#cc2222',
              marginBottom: 16, fontSize: '1rem',
            }}>
              {won ? 'Vitória!' : fled ? 'Fugiu com sucesso!' : 'Derrota...'}
            </div>

            {state?.level_up && (
              <div style={{
                marginBottom: 12, padding: '8px 16px',
                background: 'rgba(255,128,0,0.15)', border: '1px solid #ff8000',
                borderRadius: 6, color: '#ff8000',
                fontFamily: 'var(--font-title)', fontSize: '0.85rem',
              }}>
                🌟 LEVEL UP! Nível {state.level_up.new_level}! +3 pontos de atributo!
              </div>
            )}

            <div style={{ display: 'flex', gap: 10, justifyContent: 'center' }}>
              <button className="btn btn-primary" onClick={() => { clearCombatSession(); navigate('/game/cave') }}>
                ⚔️ Lutar Novamente
              </button>
              <button className="btn" onClick={() => { clearCombatSession(); navigate('/game/town') }}>
                🏘️ Ir para a Vila
              </button>
            </div>
          </div>
        ) : (
          <div>
            <div style={{
              fontFamily: 'var(--font-title)', fontSize: '0.72rem',
              color: 'var(--color-parchment-dark)', marginBottom: 10,
              textAlign: 'center', letterSpacing: '0.08em',
            }}>
              {state?.is_player_turn ? '⚔️ Seu Turno' : '⏳ Aguarde...'}
            </div>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', justifyContent: 'center' }}>
              <button className="btn btn-primary" onClick={handleAttack} disabled={loading}>
                ⚔️ Atacar
              </button>
              {characterSkills.map(cs => (
                <button
                  key={cs.skill_id}
                  className={`btn ${cs.skill.skill_type === 'heal' ? 'btn-primary' : 'btn-mana'}`}
                  onClick={() => handleSkill(cs.skill_id)}
                  disabled={loading || (character?.mana || 0) < cs.skill.mana_cost}
                  title={`${cs.skill.name} (${cs.skill.mana_cost} MP)`}
                >
                  {cs.skill.icon} {cs.skill.name}
                  <span style={{ fontSize: '0.65rem', opacity: 0.7 }}> ({cs.skill.mana_cost}MP)</span>
                </button>
              ))}
              <button className="btn btn-danger" onClick={handleFlee} disabled={loading}>
                🏃 Fugir
              </button>
            </div>
          </div>
        )}
      </div>

      {/* ── MODAL DE LOOT ───────────────────────────────────── */}
      {showLoot && state?.loot?.length > 0 && (
        <div style={{
          position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.9)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000,
        }}>
          <div className="panel" style={{ minWidth: 320, padding: 24, textAlign: 'center' }}>
            <h3 style={{ marginBottom: 16 }}>🎁 Loot Obtido!</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8, marginBottom: 20 }}>
              {state.loot.map((l, i) => (
                <div key={i} style={{
                  display: 'flex', alignItems: 'center', gap: 10,
                  padding: '8px 12px', background: 'rgba(0,0,0,0.4)',
                  borderRadius: 6, border: '1px solid rgba(240,192,64,0.2)',
                }}>
                  <span style={{ fontSize: '1.4rem' }}>{l.icon}</span>
                  <span style={{ fontFamily: 'var(--font-title)', fontSize: '0.8rem', color: 'var(--color-gold)' }}>
                    {l.item_name}
                  </span>
                  {l.quantity > 1 && (
                    <span style={{ marginLeft: 'auto', color: 'var(--color-parchment-dark)', fontSize: '0.75rem' }}>
                      x{l.quantity}
                    </span>
                  )}
                </div>
              ))}
            </div>
            <button className="btn btn-primary" onClick={() => setShowLoot(false)}>✓ Coletar</button>
          </div>
        </div>
      )}
    </div>
  )
}

function HPBar({ pct, current, max, color, label }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
      <span style={{ fontSize: '0.6rem', fontFamily: 'var(--font-title)', color: 'rgba(255,255,255,0.4)', width: 20 }}>
        {label}
      </span>
      <div style={{
        flex: 1, height: 12,
        background: 'rgba(0,0,0,0.5)', border: `1px solid ${color}44`,
        borderRadius: 2, overflow: 'hidden', position: 'relative',
      }}>
        <div style={{
          width: `${pct}%`, height: '100%',
          background: `linear-gradient(90deg,${color}99,${color})`,
          transition: 'width 0.4s',
        }} />
        <span style={{
          position: 'absolute', inset: 0, display: 'flex',
          alignItems: 'center', justifyContent: 'center',
          fontSize: '0.55rem', fontFamily: 'monospace',
          color: 'rgba(255,255,255,0.9)', textShadow: '1px 1px 2px black',
        }}>
          {current}/{max}
        </span>
      </div>
    </div>
  )
}
