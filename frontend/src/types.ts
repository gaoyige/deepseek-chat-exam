export type ChatEventType =
  | 'reasoning'
  | 'content'
  | 'search'
  | 'title'
  | 'done'
  | 'error'
  | 'end'

export interface ChatEvent {
  type: ChatEventType
  data: any
}

export interface Conversation {
  id: number
  title: string
  model: string
  created_at?: string
  updated_at?: string
}

export interface Message {
  id: number | string
  role: 'user' | 'assistant'
  content: string
  reasoning_content?: string | null
  sources?: Source[]
  error?: string | null
}

export interface Source {
  url: string
  title: string
}

export interface ModelInfo {
  id: string
  name: string
  provider: string
}

export interface ChatRequestBody {
  conversation_id: number
  content: string
  model: string
  thinking: boolean
  web_search: boolean
}
