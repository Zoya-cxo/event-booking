import { useEffect, useState } from 'react'
import AdminPanel from './AdminPanel.jsx'
import { request } from './api.js'
import AuthForm from './AuthForm.jsx'
import EventList from './EventList.jsx'
import MyBookings from './MyBookings.jsx'

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem('token'))
  const [user, setUser] = useState(null)
  const [view, setView] = useState('events')
  // Bumped after a booking or a cancellation so both lists reload.
  const [changes, setChanges] = useState(0)
  const reload = () => setChanges((n) => n + 1)

  function logIn(newToken) {
    localStorage.setItem('token', newToken)
    setToken(newToken)
  }

  function logOut() {
    localStorage.removeItem('token')
    setToken(null)
    setUser(null)
    setView('events')
  }

  useEffect(() => {
    if (!token) return
    let ignore = false
    request('/auth/me', { token })
      .then((me) => !ignore && setUser(me))
      .catch(() => !ignore && logOut())
    return () => {
      ignore = true
    }
  }, [token])

  return (
    <main className="min-h-screen bg-slate-950 p-6 text-white">
      <header className="flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-2xl font-bold tracking-tight">Event Booking</h1>
        {user && (
          <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
            {user.is_staff && (
              <button
                type="button"
                onClick={() => setView(view === 'admin' ? 'events' : 'admin')}
                className="underline"
              >
                {view === 'admin' ? 'Events' : 'Admin'}
              </button>
            )}
            <span>{user.email}</span>
            <button type="button" onClick={logOut} className="underline">
              Log out
            </button>
          </div>
        )}
      </header>
      {!token && <AuthForm onLoggedIn={logIn} />}
      {token && !user && <p className="mt-16 text-center">Loading…</p>}
      {user && view === 'admin' && <AdminPanel token={token} />}
      {user && view === 'events' && (
        <>
          <EventList token={token} refresh={changes} onChange={reload} />
          <MyBookings token={token} refresh={changes} onChange={reload} />
        </>
      )}
    </main>
  )
}
