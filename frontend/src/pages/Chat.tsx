import { useEffect, useRef, useState } from 'react'
import Sidebar from '../components/Sidebar'
import MessageList from '../components/MessageList'
import Composer, { SendOptions } from '../components/Composer'
import { apiClient, TOKEN_KEY } from '../api/client'
import { streamChat } from '../api/sse'
import { useAuth } from '../store/auth'
import { useChat } from '../store/chat'
import type { ModelInfo } from '../types'

export default function ChatPage() {
  const { token, user } = useAuth()
  const {
    activeId,
    messages,
    loadConversations,
    createConversation,
    appendMessage,
    updateLastMessage,
    setConversationTitle,
  } = useChat()

  const [models, setModels] = useState<ModelInfo[]>([])
  const [busy, setBusy] = useState(false)
  const abortRef = useRef<AbortController | null>(null)

  useEffect(() => {
    loadConversations().catch(() => undefined)
    apiClient
      .get('/api/models')
      .then((r) => setModels(r.data))
      .catch(() =>
        setModels([
          { id: 'deepseek-flash', name: 'DeepSeek-V4.1-Flash', provider: 'deepseek' },
          { id: 'deepseek-v4-pro', name: 'DeepSeek-V4-Pro', provider: 'deepseek' },
        ]),
      )
  }, [])

  async function handleSend(content: string, options: SendOptions) {
    if (busy) return
    setBusy(true)

    try {
      // A draft conversation only becomes a real row once the first message is sent,
      // so clicking "新建对话" repeatedly never leaves empty conversations behind.
      let conversationId = activeId
      if (conversationId === null) {
        const created = await createConversation(options.model)
        conversationId = created.id
      }

      appendMessage({ id: `u-${Date.now()}`, role: 'user', content })
      appendMessage({
        id: `a-${Date.now()}`,
        role: 'assistant',
        content: '',
        reasoning_content: '',
        sources: [],
      })

      const controller = new AbortController()
      abortRef.current = controller
      const authToken = token ?? localStorage.getItem(TOKEN_KEY) ?? ''

      await streamChat(
        {
          conversation_id: conversationId,
          content,
          model: options.model,
          thinking: options.thinking,
          web_search: options.webSearch,
        },
        authToken,
        (event) => {
          switch (event.type) {
            case 'reasoning':
              updateLastMessage((m) => ({
                ...m,
                reasoning_content: (m.reasoning_content ?? '') + (event.data.text ?? ''),
              }))
              break
            case 'content':
              updateLastMessage((m) => ({ ...m, content: m.content + (event.data.text ?? '') }))
              break
            case 'search':
              updateLastMessage((m) => ({
                ...m,
                sources: [...(m.sources ?? []), { url: event.data.url, title: event.data.title }],
              }))
              break
            case 'title':
              if (event.data.title) setConversationTitle(conversationId!, event.data.title)
              break
            case 'error':
              updateLastMessage((m) => ({ ...m, error: event.data.message ?? '出错了' }))
              break
            default:
              break
          }
        },
        controller.signal,
      )
    } catch (error: any) {
      if (error?.name !== 'AbortError') {
        updateLastMessage((m) => ({ ...m, error: '发送失败，请重试' }))
      }
    } finally {
      abortRef.current = null
      setBusy(false)
      loadConversations().catch(() => undefined)
    }
  }

  function handleStop() {
    abortRef.current?.abort()
    setBusy(false)
  }

  return (
    <div className="chat-layout">
      <Sidebar />
      <main className="chat-main">
        <header className="chat-header">
          <span>DeepSeek 聊天</span>
          <span className="chat-user">{user?.username ?? ''}</span>
        </header>
        <MessageList messages={messages} streaming={busy} />
        <Composer models={models} busy={busy} onSend={handleSend} onStop={handleStop} />
      </main>
    </div>
  )
}
