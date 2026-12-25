import { useEffect, useState } from 'react'
import './App.css'

const api = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/+$/, '')
const messages = {
  checking: 'Checking the API…',
  online: 'API responding',
  setup: 'Configuration required',
  offline: 'API unavailable',
}

export default function App() {
  const [attempt, setAttempt] = useState(0)
  const [state, setState] = useState<keyof typeof messages>('checking')

  useEffect(() => {
    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 8000)
    let active = true
    async function check() {
      try {
        const response = await fetch(api + '/health', { signal: controller.signal, cache: 'no-store' })
        const data = await response.json()
        if (active) setState(response.ok && data.status === 'ok' ? 'online' :
          response.status === 503 && data.detail === 'Backend configuration is incomplete' ? 'setup' : 'offline')
      } catch {
        if (active) setState('offline')
      } finally {
        clearTimeout(timeout)
      }
    }
    void check()
    return () => { active = false; clearTimeout(timeout); controller.abort() }
  }, [attempt])

  return <main>
    <header>Newton AI Agent</header>
    <p className="label">BACKEND STATUS</p>
    <h1 role="status" className={state}>{messages[state]}</h1>
    <code>{api}/health</code>
    {state === 'setup' && <p>Set SUPABASE_URL, SUPABASE_KEY and AES_SECRET_KEY in backend/.env, then restart the API. Keep secrets on the server.</p>}
    {state === 'offline' && <p>Start the API with <code>uvicorn app.main:app</code> from the backend directory. If it runs elsewhere, set VITE_API_URL in dashboard/.env.local and restart Vite.</p>}
    {state === 'online' && <p>The health check passed. It checks service configuration without sending a question or contacting an AI provider.</p>}
    <button disabled={state === 'checking'} onClick={() => { setState('checking'); setAttempt(n => n + 1) }}>Check again</button>
  </main>
}
