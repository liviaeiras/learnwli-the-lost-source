import React from 'react'
export default function Modal({ title, children, onClose }) {
  return (
    <div style={{ position:'fixed',inset:0,background:'rgba(0,0,0,0.85)',display:'flex',alignItems:'center',justifyContent:'center',zIndex:1000 }}>
      <div className="panel" style={{ minWidth:360,maxWidth:600,maxHeight:'85vh',overflowY:'auto' }}>
        <div className="panel-title" style={{ display:'flex',justifyContent:'space-between',alignItems:'center',padding:'10px 16px' }}>
          <span>{title}</span>
          {onClose && <button onClick={onClose} style={{ background:'none',border:'none',color:'#f0c040',cursor:'pointer',fontSize:'1.2rem' }}>✕</button>}
        </div>
        <div style={{ padding:16 }}>{children}</div>
      </div>
    </div>
  )
}
