import { API_BASE, handleUnauthorized } from './client'
import type { ChatEvent, ChatRequestBody } from '../types'

/**
 * Stream /api/chat over fetch + ReadableStream.
 *
 * EventSource cannot be used here: it cannot carry an Authorization header, so
 * the JWT would never reach the backend.
 */
export async function streamChat(
  body: ChatRequestBody,
  token: string,
  onEvent: (event: ChatEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  const response = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(body),
    signal,
  })

  if (response.status === 401) {
    handleUnauthorized()
    return
  }
  if (!response.ok || !response.body) {
    onEvent({ type: 'error', data: { message: `请求失败 (${response.status})` } })
    return
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder('utf-8')
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })

    // Frames are separated by a blank line; keep any partial frame buffered.
    const frames = buffer.split('\n\n')
    buffer = frames.pop() ?? ''

    for (const frame of frames) {
      const line = frame.trim()
      if (!line.startsWith('data:')) continue
      const payload = line.slice(5).trim()
      if (!payload) continue
      try {
        onEvent(JSON.parse(payload) as ChatEvent)
      } catch {
        // ignore malformed frame rather than killing the whole stream
      }
    }
  }
}
