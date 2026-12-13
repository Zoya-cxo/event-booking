import { useState } from 'react'
import { request } from './api.js'

const inputClass = 'mt-1 w-full rounded border border-slate-700 bg-slate-900 p-2'

export default function AuthForm({ onLoggedIn }) {
  const [registering, setRegistering] = useState(false)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    const body = { email, password }
    try {
      if (registering) await request('/auth/register', { method: 'POST', body })
      const { access } = await request('/auth/login', { method: 'POST', body })
      onLoggedIn(access)
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  function switchMode() {
    setRegistering(!registering)
    setError('')
  }

  return (
    <form onSubmit={handleSubmit} className="mx-auto mt-16 max-w-sm space-y-4">
      <label className="block">
        Email
        <input
          type="email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className={inputClass}
        />
      </label>
      <label className="block">
        Password
        <input
          type="password"
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className={inputClass}
        />
      </label>
      {error && (
        <p role="alert" className="text-red-400">
          {error}
        </p>
      )}
      <button
        type="submit"
        disabled={busy}
        className="w-full rounded bg-indigo-600 p-2 font-semibold disabled:opacity-50"
      >
        {registering ? 'Register' : 'Log in'}
      </button>
      <button type="button" onClick={switchMode} className="w-full text-sm underline">
        {registering ? 'I already have an account' : 'Create an account'}
      </button>
    </form>
  )
}
