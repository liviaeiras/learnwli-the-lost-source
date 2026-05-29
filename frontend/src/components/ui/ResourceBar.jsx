import React from 'react'
export default function ResourceBar({ type, current, max, label }) {
  const pct = Math.max(0, Math.min(100, (current / (max||1)) * 100))
  const colors = { hp:'#cc2222', mana:'#2244cc', xp:'#cc8800' }
  return (
    <div style={{ display:'flex',alignItems:'center',gap:8,margin:'3px 0' }}>
      <span style={{ fontFamily:'var(--font-title)',fontSize:'0.62rem',width:32,color:'#d4c090',flexShrink:0 }}>{label}</span>
      <div style={{ flex:1,height:13,background:'rgba(0,0,0,0.5)',border:'1px solid rgba(255,255,255,0.1)',borderRadius:2,overflow:'hidden',position:'relative' }}>
        <div style={{ width:`${pct}%`,height:'100%',background:`linear-gradient(90deg,${colors[type]}99,${colors[type]})`,transition:'width 0.3s',position:'relative' }}>
          <div style={{ position:'absolute',inset:0,background:'linear-gradient(180deg,rgba(255,255,255,0.2) 0%,transparent 60%)' }}/>
        </div>
        <span style={{ position:'absolute',inset:0,display:'flex',alignItems:'center',justifyContent:'center',fontSize:'0.58rem',fontFamily:'monospace',color:'rgba(255,255,255,0.9)',textShadow:'1px 1px 2px black' }}>{current}/{max}</span>
      </div>
    </div>
  )
}
