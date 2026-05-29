/**
 * src/App.jsx — Componente raiz da aplicação
 *
 * BUGS CORRIGIDOS:
 *   1. SEM RESTAURAÇÃO DE SESSÃO: ao recarregar a página (/game/town por exemplo),
 *      'character' era null, disparava <Navigate to="/" /> e jogava o usuário
 *      para a tela inicial sem avisar — perda total da sessão.
 *      Correção: useEffect na montagem lê o ID salvo no localStorage e
 *      recarrega o personagem automaticamente, mostrando um loading enquanto isso.
 *
 *   2. ROTA /game sem proteção durante carregamento: se o personagem ainda estava
 *      sendo carregado do localStorage, o Navigate to="/" disparava antes do
 *      loadCharacter terminar.
 *      Correção: estado isLoadingChar exibe uma tela de loading enquanto
 *      o personagem é restaurado, evitando redirect prematuro.
 */

import React, { useEffect } from 'react'
import { Routes, Route, Navigate, useNavigate } from 'react-router-dom'
import useGameStore from './store/gameStore'
import HomeScreen      from './pages/HomeScreen'
import CharacterCreate from './pages/CharacterCreate'
import GameLayout      from './pages/GameLayout'
import TownScreen      from './pages/TownScreen'
import CaveScreen      from './pages/CaveScreen'
import CombatScreen    from './pages/CombatScreen'
import InventoryScreen from './pages/InventoryScreen'
import ProfileScreen   from './pages/ProfileScreen'
import SkillTreeScreen from './pages/SkillTreeScreen'
import QuestsScreen    from './pages/QuestsScreen'
import Notification    from './components/ui/Notification'

const STORAGE_KEY = 'codequest_char_id'

function App() {
  const { character, notification, loadCharacter, isLoadingChar } = useGameStore()

  // FIX: ao montar, tenta restaurar o personagem salvo no localStorage
  useEffect(() => {
    const savedId = localStorage.getItem(STORAGE_KEY)
    if (savedId && !character) {
      console.log(`🔄 Restaurando personagem ID ${savedId} do localStorage...`)
      loadCharacter(parseInt(savedId, 10))
    }
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  // FIX: enquanto restaura o personagem, exibe um spinner ao invés de redirecionar
  if (isLoadingChar) {
    return (
      <div style={{
        minHeight: '100vh',
        background: 'radial-gradient(ellipse at center,#1a0f00 0%,#0a0804 60%,#000 100%)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 16,
      }}>
        <div style={{ fontSize: '3rem' }}>⚔️</div>
        <div style={{
          fontFamily: 'var(--font-title)',
          color: 'var(--color-gold)',
          fontSize: '1rem',
          letterSpacing: '0.1em',
        }}>
          Carregando aventura...
        </div>
        <div className="loading-spinner" />
      </div>
    )
  }

  return (
    <>
      {notification && <Notification data={notification} />}
      <Routes>
        <Route path="/"       element={<HomeScreen />} />
        <Route path="/create" element={<CharacterCreate />} />

        {/* Rota protegida: redireciona para / se não houver personagem carregado */}
        <Route path="/game" element={character ? <GameLayout /> : <Navigate to="/" replace />}>
          <Route index         element={<TownScreen />} />
          <Route path="town"   element={<TownScreen />} />
          <Route path="cave"   element={<CaveScreen />} />
          <Route path="combat" element={<CombatScreen />} />
          <Route path="inventory" element={<InventoryScreen />} />
          <Route path="profile"   element={<ProfileScreen />} />
          <Route path="skills"    element={<SkillTreeScreen />} />
          <Route path="quests"    element={<QuestsScreen />} />
        </Route>

        {/* Fallback: qualquer rota desconhecida vai para home */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  )
}

export default App
