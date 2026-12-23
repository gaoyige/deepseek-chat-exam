import axios from 'axios'

/**
 * In Docker the bundle is built with VITE_API_BASE="" so requests go to the
 * same origin and nginx proxies /api to the backend container. In local dev
 * the variable is unset and we talk to uvicorn directly.
 */
const configuredBase = (import.meta as any).env?.VITE_API_BASE
export const API_BASE =
  configuredBase === undefined ? 'http://localhost:8000' : configuredBase

export const TOKEN_KEY = 'access_token'

export const apiClient = axios.create({ baseURL: API_BASE })

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

/** Clear the session and send the user back to login instead of showing a blank page. */
export function handleUnauthorized(): void {
  localStorage.removeItem(TOKEN_KEY)
  if (!window.location.pathname.startsWith('/login')) {
    window.location.href = '/login'
  }
}

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) handleUnauthorized()
    return Promise.reject(error)
  },
)
