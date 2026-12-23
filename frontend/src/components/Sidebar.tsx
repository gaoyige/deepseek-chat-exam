import { useState } from 'react'
import { useChat } from '../store/chat'
import { useAuth } from '../store/auth'

export default function Sidebar() {
  const {
    conversations,
    activeId,
    selectConversation,
    startDraft,
    renameConversation,
    deleteConversation,
  } = useChat()
  const { user, logout } = useAuth()
  const [editingId, setEditingId] = useState<number | null>(null)
  const [draftTitle, setDraftTitle] = useState('')

  async function commitRename(id: number) {
    const title = draftTitle.trim()
    setEditingId(null)
    if (title) await renameConversation(id, title)
  }

  async function onDelete(id: number, title: string) {
    if (!window.confirm(`确认删除会话「${title}」？删除后不可恢复。`)) return
    await deleteConversation(id)
  }

  return (
    <aside className="sidebar">
      <button className="new-chat" onClick={startDraft}>
        + 新建对话
      </button>

      <div className="conv-list">
        {conversations.length === 0 && <div className="conv-empty">暂无会话</div>}
        {conversations.map((conv) => (
          <div
            key={conv.id}
            className={`conv-item ${conv.id === activeId ? 'active' : ''}`}
            onClick={() => editingId !== conv.id && selectConversation(conv.id)}
          >
            {editingId === conv.id ? (
              <input
                className="conv-rename-input"
                autoFocus
                value={draftTitle}
                onChange={(e) => setDraftTitle(e.target.value)}
                onClick={(e) => e.stopPropagation()}
                onBlur={() => commitRename(conv.id)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') commitRename(conv.id)
                  if (e.key === 'Escape') setEditingId(null)
                }}
              />
            ) : (
              <>
                <span className="conv-title" title={conv.title}>
                  {conv.title}
                </span>
                <span className="conv-actions">
                  <button
                    title="重命名"
                    onClick={(e) => {
                      e.stopPropagation()
                      setEditingId(conv.id)
                      setDraftTitle(conv.title)
                    }}
                  >
                    ✎
                  </button>
                  <button title="删除" onClick={(e) => {
                      e.stopPropagation()
                      onDelete(conv.id, conv.title)
                    }}
                  >
                    🗑
                  </button>
                </span>
              </>
            )}
          </div>
        ))}
      </div>

      <div className="sidebar-footer">
        <div className="username">{user?.username ?? '未登录'}</div>
        <button className="linklike" onClick={logout}>
          退出登录
        </button>
      </div>
    </aside>
  )
}
