/**
 * src/pages/HomeScreen.jsx — Tela Inicial
 *
 * BUGS CORRIGIDOS:
 *   1. DELETAR PERSONAGEM NÃO LIMPAVA O ESTADO GLOBAL:
 *      Ao deletar um personagem, apenas o array local `saves` era atualizado.
 *      Se o personagem deletado fosse o atualmente carregado no store,
 *      o estado global continuava com o personagem deletado.
 *      Correção: chama logout() do store ao deletar o personagem ativo.
 *
 *   2. NAVEGAR PARA HOME SEM LOGOUT:
 *      Não havia como o usuário "sair" do personagem e escolher outro.
 *      O personagem ficava preso no store até o refresh.
 *      Correção: ao carregar um personagem diferente ou deletar, o estado anterior é limpo.
 */

import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { characterAPI } from '../services/api'
import useGameStore from '../store/gameStore'

export default function HomeScreen() {
  const navigate = useNavigate()
  const { loadCharacter, logout, character } = useGameStore()
  const [saves, setSaves]     = useState([])
  const [loading, setLoading] = useState(true)

  // FIX: se chegou na HomeScreen com um personagem ativo, faz logout limpo
  useEffect(() => {
    if (character) {
      logout()
    }
    characterAPI.list()
      .then(r => { setSaves(r.data); setLoading(false) })
      .catch(() => setLoading(false))
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const handleLoad = async (char) => {
    await loadCharacter(char.id)
    navigate('/game/town')
  }

  const handleDelete = async (id, e) => {
    e.stopPropagation()
    if (!confirm('Deletar este personagem permanentemente?')) return
    await characterAPI.delete(id)
    setSaves(s => s.filter(c => c.id !== id))
    // FIX: se deletou o personagem ativo, limpa o store também
    if (character?.id === id) {
      logout()
    }
  }

  const CLASS_ICONS = { warrior: '⚔️', mage: '🔮', archer: '🏹', rogue: '🗡️' }

  return (
    <div style={{
      minHeight: '100vh',
      background: 'radial-gradient(ellipse at center, #1a0f00 0%, #0a0804 50%, #000 100%)',
      display: 'flex', flexDirection: 'column', alignItems: 'center',
      justifyContent: 'center', padding: 32,
    }}>
      {/* Título */}
      <div style={{ textAlign: 'center', marginBottom: 48 }}>
        <div style={{ fontSize: '4rem', marginBottom: 8 }}>⚔️</div>
        <h1 style={{
          fontFamily: 'var(--font-title)', fontSize: '3.5rem',
          color: 'var(--color-gold)', textShadow: '0 0 30px rgba(240,192,64,0.6)',
          letterSpacing: '0.15em', marginBottom: 4,
        }}>
          CodeQuest
        </h1>
        <p style={{
          fontFamily: 'var(--font-body)', color: 'var(--color-parchment-dark)',
          fontSize: '1.1rem', fontStyle: 'italic',
        }}>
          Aprenda a programar enquanto conquista o reino
        </p>
      </div>

      {/* Botões */}
      <div style={{ display: 'flex', gap: 16, marginBottom: 40 }}>
        <button className="btn btn-primary btn-lg" onClick={() => navigate('/create')}>
          ✨ Nova Aventura
        </button>
      </div>

      {/* Personagens Salvos */}
      {loading ? (
        <div className="loading-spinner">Carregando...</div>
      ) : saves.length > 0 && (
        <div style={{ width: '100%', maxWidth: 480 }}>
          <h3 style={{ textAlign: 'center', marginBottom: 16, fontSize: '0.85rem', letterSpacing: '0.1em' }}>
            CONTINUAR AVENTURA
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {saves.map(c => (
              <div
                key={c.id}
                className="panel"
                onClick={() => handleLoad(c)}
                style={{ padding: '14px 18px', display: 'flex', alignItems: 'center', gap: 14, cursor: 'pointer', transition: 'all 0.15s' }}
                onMouseEnter={e => e.currentTarget.style.borderColor = 'var(--color-gold)'}
                onMouseLeave={e => e.currentTarget.style.borderColor = ''}
              >
                <span style={{ fontSize: '2rem' }}>{CLASS_ICONS[c.char_class]}</span>
                <div style={{ flex: 1 }}>
                  <div style={{ fontFamily: 'var(--font-title)', color: 'var(--color-gold)', fontSize: '0.9rem' }}>
                    {c.name}
                  </div>
                  <div style={{ fontSize: '0.72rem', color: 'var(--color-parchment-dark)' }}>
                    Nível {c.level} • {c.current_location} • 🪙{c.gold}
                  </div>
                </div>
                <button className="btn btn-danger btn-sm" onClick={e => handleDelete(c.id, e)}>🗑️</button>
              </div>
            ))}
          </div>
        </div>
      )}

      <div style={{ marginTop: 48, fontSize: '0.7rem', color: 'rgba(255,255,255,0.2)', fontFamily: 'monospace' }}>
        CodeQuest RPG • Aprenda Python enquanto aventura
      </div>
    </div>
  )
}
