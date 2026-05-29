import React from 'react'
export default function Notification({ data }) {
  return <div className={`notification ${data.type}`}>{data.message}</div>
}
