import { KeyboardEvent, useState } from 'react'
import type { ModelInfo } from '../types'

export interface SendOptions {
  model: string
  thinking: boolean
  webSearch: boolean
}

export default function Composer({
  models,
  busy,
  onSend,
  onStop,
}: {
  models: ModelInfo[]
  busy: boolean
  onSend: (content: string, options: SendOptions) => void
  onStop: () => void
}) {
  const [value, setValue] = useState('')
  const [thinking, setThinking] = useState(false)
  const [webSearch, setWebSearch] = useState(false)
  const [model, setModel] = useState(models[0]?.id ?? 'deepseek-flash')

  const selectedModel = models.some((m) => m.id === model)
    ? model
    : models[0]?.id ?? 'deepseek-flash'

  function submit() {
    const content = value.trim()
    if (!content || busy) return
    onSend(content, { model: selectedModel, thinking, webSearch })
    setValue('')
  }

  function onKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit()
    }
  }

  return (
    <div className="composer">
      <div className="composer-box">
        <textarea
          rows={3}
          placeholder="给 DeepSeek 发送消息"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={onKeyDown}
        />
        <div className="composer-bar">
          <div className="toggles">
            <button
              className={`chip ${thinking ? 'chip-on' : ''}`}
              onClick={() => setThinking(!thinking)}
              type="button"
            >
              深度思考
            </button>
            <button
              className={`chip ${webSearch ? 'chip-on' : ''}`}
              onClick={() => setWebSearch(!webSearch)}
              type="button"
            >
              联网搜索
            </button>
          </div>
          <div className="send-side">
            <select value={selectedModel} onChange={(e) => setModel(e.target.value)}>
              {models.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </select>
            {busy ? (
              <button className="send-btn stop" onClick={onStop} type="button">
                ■
              </button>
            ) : (
              <button className="send-btn" onClick={submit} type="button">
                ↑
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
