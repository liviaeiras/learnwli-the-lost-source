/**
 * src/pages/TownScreen.jsx — Tela da Vila/Localização
 *
 * BUGS CORRIGIDOS:
 *   1. ÍCONE 🛒 NOS NPCs ERRADO:
 *      A variável 'shopItems' era calculada a partir de 'selectedNpc' (o NPC
 *      clicado atualmente). Mas o ícone era renderizado dentro do .map(npc =>)
 *      para TODOS os NPCs da lista. Resultado: todos os NPCs mostravam ou
 *      escondiam o ícone de loja dependendo de qual NPC estava selecionado,
 *      não dos itens de cada um individualmente.
 *      Correção: cada NPC da lista parseia seus próprios shop_items dentro do map.
 *
 *   2. BOTÃO ⚔️ DE VIAGEM SEMPRE NAVEGAVA PARA /game/cave:
 *      O handler era: handleTravel(loc).then(() => navigate('/game/cave'))
 *      Como handleTravel() captura exceções internamente (try-catch), a Promise
 *      sempre resolvia com sucesso, e navigate() era chamado mesmo quando a
 *      viagem falhou (ex: nível insuficiente). O usuário via mensagem de erro
 *      mas era redirecionado para a caverna mesmo assim.
 *      Correção: handleTravel retorna true/false; navigate só é chamado em sucesso.
 */

import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { worldAPI, npcAPI, characterAPI } from '../services/api'
import useGameStore from '../store/gameStore'
import Modal from '../components/ui/Modal'
import ShopModal from '../components/game/ShopModal'

export default function TownScreen() {
  const { character, loadCharacter, notify } = useGameStore()
  const navigate = useNavigate()
  const [locations, setLocations] = useState([])
  const [npcs, setNpcs]           = useState([])
  const [selectedNpc, setSelectedNpc] = useState(null)
  const [showShop, setShowShop]   = useState(null)
  const [dialogueIdx, setDialogueIdx] = useState(0)

  useEffect(() => {
    worldAPI.locations().then(r => setLocations(r.data)).catch(console.error)
  }, [])

  useEffect(() => {
    if (character?.current_location) {
      npcAPI.byLocation(character.current_location)
        .then(r => setNpcs(r.data))
        .catch(console.error)
    }
  }, [character?.current_location])

  // FIX: handleTravel agora retorna true/false para que o chamador saiba o resultado
  const handleTravel = async (loc) => {
    try {
      await characterAPI.move(character.id, loc.name)
      await loadCharacter(character.id)
      notify(`Viajou para ${loc.name}!`, 'success')
      return true  // FIX: indica sucesso
    } catch (e) {
      notify(e.response?.data?.detail || 'Não foi possível viajar', 'error')
      return false // FIX: indica falha
    }
  }

  const currentLoc    = locations.find(l => l.name === character?.current_location)
  const connected     = currentLoc ? JSON.parse(currentLoc.connected_locations || '[]') : []
  const connectedLocs = locations.filter(l => connected.includes(l.name))

  const dialogues = selectedNpc ? JSON.parse(selectedNpc.dialogue   || '[]') : []

  return (
    <div style={{ padding: 24, maxWidth: 900, margin: '0 auto' }}>
      {/* Location Header */}
      <div className="panel" style={{
        marginBottom: 20, padding: '20px 24px', textAlign: 'center',
        background: currentLoc
          ? `linear-gradient(180deg, ${currentLoc.background_color}88 0%, #120e08 100%)`
          : undefined,
      }}>
        <div style={{ fontSize: '3rem', marginBottom: 8 }}>{currentLoc?.icon || '🏘️'}</div>
        <h2 style={{ marginBottom: 6 }}>{character?.current_location}</h2>
        <p style={{ color: 'var(--color-parchment-dark)', fontSize: '0.85rem', fontStyle: 'italic' }}>
          {currentLoc?.description}
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        {/* NPCs */}
        <div className="panel">
          <div className="panel-title">👥 Moradores</div>
          <div style={{ padding: '10px 12px' }}>
            {npcs.length === 0 ? (
              <div style={{ color: 'var(--color-parchment-dark)', fontSize: '0.8rem', padding: 12, textAlign: 'center' }}>
                Nenhum NPC aqui
              </div>
            ) : npcs.map(npc => {
              // FIX: cada NPC parseia seus PRÓPRIOS shop_items para mostrar o ícone correto
              // Antes: 'shopItems' era de selectedNpc → todos os NPCs mostravam o mesmo ícone
              const npcShopItems = JSON.parse(npc.shop_items || '[]')

              return (
                <div key={npc.id}
                  onClick={() => { setSelectedNpc(npc); setDialogueIdx(0) }}
                  style={{
                    display: 'flex', alignItems: 'center', gap: 12,
                    padding: '10px 8px', borderRadius: 6, cursor: 'pointer',
                    marginBottom: 4, background: 'rgba(0,0,0,0.3)',
                    border: '1px solid rgba(240,192,64,0.15)', transition: 'all 0.15s',
                  }}
                  onMouseEnter={e => e.currentTarget.style.borderColor = 'rgba(240,192,64,0.5)'}
                  onMouseLeave={e => e.currentTarget.style.borderColor = 'rgba(240,192,64,0.15)'}
                >
                  <span style={{ fontSize: '1.8rem' }}>{npc.icon}</span>
                  <div>
                    <div style={{ fontFamily: 'var(--font-title)', color: 'var(--color-gold)', fontSize: '0.82rem' }}>
                      {npc.name}
                    </div>
                    <div style={{ fontSize: '0.7rem', color: 'var(--color-parchment-dark)' }}>{npc.role}</div>
                  </div>
                  {/* FIX: ícone 🛒 baseado nos items deste NPC específico */}
                  {npcShopItems.length > 0 && (
                    <span style={{ marginLeft: 'auto', fontSize: '0.7rem', color: '#f0c040' }}>🛒</span>
                  )}
                </div>
              )
            })}
          </div>
        </div>

        {/* Travel */}
        <div className="panel">
          <div className="panel-title">🗺️ Viajar Para</div>
          <div style={{ padding: '10px 12px' }}>
            {connectedLocs.length === 0 ? (
              <div style={{ color: 'var(--color-parchment-dark)', fontSize: '0.8rem', padding: 12, textAlign: 'center' }}>
                Nenhuma localização conectada
              </div>
            ) : connectedLocs.map(loc => (
              <div key={loc.id}
                onClick={() => handleTravel(loc)}
                style={{
                  display: 'flex', alignItems: 'center', gap: 12,
                  padding: '10px 8px', borderRadius: 6, marginBottom: 4,
                  cursor: character?.level >= loc.required_level ? 'pointer' : 'not-allowed',
                  background: 'rgba(0,0,0,0.3)', border: '1px solid rgba(240,192,64,0.15)',
                  opacity: character?.level >= loc.required_level ? 1 : 0.4,
                  transition: 'all 0.15s',
                }}
                onMouseEnter={e => {
                  if (character?.level >= loc.required_level)
                    e.currentTarget.style.borderColor = 'rgba(240,192,64,0.5)'
                }}
                onMouseLeave={e => e.currentTarget.style.borderColor = 'rgba(240,192,64,0.15)'}
              >
                <span style={{ fontSize: '1.8rem' }}>{loc.icon}</span>
                <div>
                  <div style={{ fontFamily: 'var(--font-title)', color: 'var(--color-gold)', fontSize: '0.82rem' }}>
                    {loc.name}
                  </div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--color-parchment-dark)' }}>
                    {loc.location_type === 'town'
                      ? '🏘️ Vila'
                      : loc.location_type === 'cave'
                        ? '🕳️ Caverna'
                        : '⚠️ Masmorra'}
                    {loc.required_level > 1 && ` • Nv.${loc.required_level}+`}
                  </div>
                </div>
                {/* FIX: botão ⚔️ só navega para caverna se a viagem realmente ocorreu */}
                {loc.location_type !== 'town' && (
                  <button
                    className="btn btn-sm"
                    style={{ marginLeft: 'auto' }}
                    onClick={async e => {
                      e.stopPropagation()
                      const ok = await handleTravel(loc)
                      // FIX ANTES: .then(() => navigate('/game/cave')) — sempre navegava, até em erro
                      // FIX DEPOIS: só navega se handleTravel retornou true (sucesso)
                      if (ok) navigate('/game/cave')
                    }}
                  >
                    ⚔️
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Botão de entrar na caverna se já estiver em uma */}
      {currentLoc?.location_type !== 'town' && (
        <div style={{ marginTop: 16, textAlign: 'center' }}>
          <button className="btn btn-primary btn-lg" onClick={() => navigate('/game/cave')}>
            ⚔️ Entrar na {currentLoc?.name}
          </button>
        </div>
      )}

      {/* NPC Dialogue Modal */}
      {selectedNpc && (
        <Modal title={`${selectedNpc.icon} ${selectedNpc.name}`} onClose={() => setSelectedNpc(null)}>
          <div style={{
            marginBottom: 16, padding: '14px 16px',
            background: 'rgba(0,0,0,0.4)', borderRadius: 6,
            border: '1px solid rgba(240,192,64,0.2)', minHeight: 60,
          }}>
            <p style={{ fontStyle: 'italic', color: 'var(--color-parchment)', lineHeight: 1.6, fontSize: '0.9rem' }}>
              "{dialogues[dialogueIdx] || 'Olá, aventureiro!'}"
            </p>
          </div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {dialogueIdx < dialogues.length - 1 && (
              <button className="btn btn-sm" onClick={() => setDialogueIdx(i => i + 1)}>Continuar →</button>
            )}
            {dialogueIdx > 0 && (
              <button className="btn btn-sm" onClick={() => setDialogueIdx(i => i - 1)}>← Anterior</button>
            )}
            {JSON.parse(selectedNpc.shop_items || '[]').length > 0 && (
              <button
                className="btn btn-primary btn-sm"
                onClick={() => { setShowShop(selectedNpc); setSelectedNpc(null) }}
              >
                🛒 Ver Loja
              </button>
            )}
          </div>
        </Modal>
      )}

      {showShop && <ShopModal npc={showShop} onClose={() => setShowShop(null)} />}
    </div>
  )
}
