import { useEffect, useRef } from 'react'
import MessageItem from './MessageItem'
import type { Message } from '../types'

export default function MessageList({
  messages,
  streaming,
}: {
  messages: Message[]
  streaming: boolean
}) {
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  if (messages.length === 0) {
    return (
      <div className="msg-list msg-list-empty">
        <div className="empty-hint">给 DeepSeek 发送消息，开始一段新对话</div>
      </div>
    )
  }

  return (
    <div className="msg-list">
      {messages.map((message, index) => (
        <MessageItem
          key={message.id}
          message={message}
          streaming={streaming && index === messages.length - 1}
        />
      ))}
      <div ref={bottomRef} />
    </div>
  )
}
