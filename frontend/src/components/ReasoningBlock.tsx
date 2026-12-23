import { useState } from 'react'

export default function ReasoningBlock({
  text,
  streaming,
}: {
  text: string
  streaming: boolean
}) {
  const [open, setOpen] = useState(false)
  if (!text && !streaming) return null

  return (
    <div className="reasoning">
      <button className="reasoning-toggle" onClick={() => setOpen(!open)}>
        <span className={streaming ? 'spinner' : 'dot'} />
        {streaming ? '思考中…' : '已思考'}
        <span className="chevron">{open ? '▾' : '▸'}</span>
      </button>
      {open && <div className="reasoning-body">{text}</div>}
    </div>
  )
}
