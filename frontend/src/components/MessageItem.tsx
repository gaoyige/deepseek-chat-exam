import { memo } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import rehypeHighlight from 'rehype-highlight'
import ReasoningBlock from './ReasoningBlock'
import SearchSources from './SearchSources'
import type { Message } from '../types'

function MessageItem({ message, streaming }: { message: Message; streaming: boolean }) {
  const isUser = message.role === 'user'

  return (
    <div className={`msg ${isUser ? 'msg-user' : 'msg-assistant'}`}>
      <div className="msg-role">{isUser ? '我' : 'DeepSeek'}</div>
      <div className="msg-body">
        {!isUser && (
          <ReasoningBlock
            text={message.reasoning_content ?? ''}
            streaming={streaming && !message.content}
          />
        )}
        {!isUser && <SearchSources sources={message.sources ?? []} />}

        {message.error ? (
          <div className="msg-error">{message.error}</div>
        ) : isUser ? (
          <div className="user-text">{message.content}</div>
        ) : (
          <div className="markdown">
            {/* Re-parsing the accumulated text on every delta keeps half-open
                code fences from breaking the render. */}
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              rehypePlugins={[rehypeHighlight]}
            >
              {message.content}
            </ReactMarkdown>
            {streaming && <span className="cursor">▍</span>}
          </div>
        )}
      </div>
    </div>
  )
}

export default memo(MessageItem)
