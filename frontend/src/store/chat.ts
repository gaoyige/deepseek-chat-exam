import { create } from 'zustand'
import { apiClient } from '../api/client'
import type { Conversation, Message } from '../types'

interface ChatState {
  conversations: Conversation[]
  activeId: number | null
  messages: Message[]
  loadingConversations: boolean
  setActiveId: (id: number | null) => void
  loadConversations: () => Promise<void>
  selectConversation: (id: number) => Promise<void>
  startDraft: () => void
  createConversation: (model: string) => Promise<Conversation>
  renameConversation: (id: number, title: string) => Promise<void>
  deleteConversation: (id: number) => Promise<void>
  appendMessage: (message: Message) => void
  updateLastMessage: (updater: (message: Message) => Message) => void
  setConversationTitle: (id: number, title: string) => void
}

export const useChat = create<ChatState>((set, get) => ({
  conversations: [],
  activeId: null,
  messages: [],
  loadingConversations: false,

  setActiveId: (id) => set({ activeId: id }),

  async loadConversations() {
    set({ loadingConversations: true })
    try {
      const { data } = await apiClient.get('/api/conversations')
      set({ conversations: data })
    } finally {
      set({ loadingConversations: false })
    }
  },

  async selectConversation(id) {
    set({ activeId: id, messages: [] })
    const { data } = await apiClient.get(`/api/conversations/${id}/messages`)
    set({ messages: data })
  },

  /** Open a blank draft. The conversation row is only created on first send. */
  startDraft() {
    set({ activeId: null, messages: [] })
  },

  async createConversation(model) {
    const { data } = await apiClient.post('/api/conversations', { model })
    set((state) => ({ conversations: [data, ...state.conversations], activeId: data.id }))
    return data
  },

  async renameConversation(id, title) {
    const { data } = await apiClient.patch(`/api/conversations/${id}`, { title })
    set((state) => ({
      conversations: state.conversations.map((c) => (c.id === id ? data : c)),
    }))
  },

  async deleteConversation(id) {
    await apiClient.delete(`/api/conversations/${id}`)
    const { activeId } = get()
    set((state) => ({
      conversations: state.conversations.filter((c) => c.id !== id),
      ...(activeId === id ? { activeId: null, messages: [] } : {}),
    }))
  },

  appendMessage(message) {
    set((state) => ({ messages: [...state.messages, message] }))
  },

  updateLastMessage(updater) {
    set((state) => {
      if (state.messages.length === 0) return state
      const next = [...state.messages]
      next[next.length - 1] = updater(next[next.length - 1])
      return { messages: next }
    })
  },

  setConversationTitle(id, title) {
    set((state) => ({
      conversations: state.conversations.map((c) => (c.id === id ? { ...c, title } : c)),
    }))
  },
}))
