import { useEffect, useState } from 'react'
import { request } from './api.js'
import { dateTime, rupees } from './format.js'

export default function MyBookings({ token, refresh = 0, onChange = () => {} }) {
  const [bookings, setBookings] = useState(null)
  const [version, setVersion] = useState(0)
  const [busyId, setBusyId] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let ignore = false
    request('/bookings/me', { token })
      .then((data) => !ignore && setBookings(data))
      .catch((err) => !ignore && setError(err.message))
    return () => {
      ignore = true
    }
  }, [token, version, refresh])

  async function cancel(booking) {
    setError('')
    setBusyId(booking.id)
    try {
      await request(`/bookings/${booking.id}/cancel`, { method: 'POST', token })
    } catch (err) {
      setError(err.message)
    }
    setBusyId(null)
    setVersion((v) => v + 1)
    onChange()
  }

  return (
    <section className="mx-auto mt-10 max-w-3xl space-y-4">
      <h2 className="text-xl font-bold">My Bookings</h2>
      {error && (
        <p role="alert" className="text-red-400">
          {error}
        </p>
      )}
      {!bookings && !error && <p>Loading bookings…</p>}
      {bookings?.length === 0 && <p>No bookings yet.</p>}
      <ul className="space-y-4">
        {bookings?.map((booking) => {
          const cancelled = booking.status === 'cancelled'
          const started = new Date(booking.event_starts_at) <= new Date()
          return (
            <li key={booking.id} className="rounded border border-slate-700 bg-slate-900 p-4">
              <h3 className="text-lg font-semibold">{booking.event_name}</h3>
              <p>{booking.event_venue}</p>
              <p>{dateTime(booking.event_starts_at)}</p>
              <p>
                {booking.tickets} {booking.tickets === 1 ? 'ticket' : 'tickets'} ·{' '}
                {rupees(booking.total_price_paise)}
              </p>
              <p>{cancelled ? 'Cancelled' : 'Confirmed'}</p>
              {!cancelled && !started && (
                <button
                  type="button"
                  onClick={() => cancel(booking)}
                  disabled={busyId === booking.id}
                  className="mt-3 rounded border border-red-400 px-4 py-2 text-red-400 disabled:opacity-50"
                >
                  Cancel
                </button>
              )}
            </li>
          )
        })}
      </ul>
    </section>
  )
}
