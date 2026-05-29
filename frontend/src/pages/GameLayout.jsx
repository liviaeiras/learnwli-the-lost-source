import React from 'react'
import { Outlet } from 'react-router-dom'
import TopBar from '../components/game/TopBar'
import CharacterPanel from '../components/game/CharacterPanel'

export default function GameLayout() {
  return (
    <div style={{ display:'grid',gridTemplateRows:'52px 1fr',gridTemplateColumns:'220px 1fr',height:'100vh',overflow:'hidden',background:'var(--color-void)' }}>
      <div style={{ gridColumn:'1/-1',gridRow:1 }}>
        <TopBar />
      </div>
      <div style={{ gridColumn:1,gridRow:2,overflowY:'auto',borderRight:'1px solid rgba(240,192,64,0.2)' }}>
        <CharacterPanel />
      </div>
      <div style={{ gridColumn:2,gridRow:2,overflowY:'auto' }}>
        <Outlet />
      </div>
    </div>
  )
}
