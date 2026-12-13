import { useEffect, useState } from 'react'
import { request } from './api.js'
import EventSearchForm from './EventSearchForm.jsx'
import { dateTime, rupees } from './format.js'
import { toQuery } from './searchQuery.js'

function EventCard({ event, onBook }) {
  const [tickets, setTickets] = useState('1')
  const [busy, setBusy] = useState(false)
  const soldOut = event.seats_available === 0
  const started = new Date(event.starts_at) <= new Date()

  async function handleSubmit(e) {
    e.preventDefault()
    setBusy(true)
    await onBook(event, Number(tickets))
    setBusy(false)
  }

  return (
    <li className="rounded border border-slate-700 bg-slate-900 p-4">
      <h2 className="text-lg font-semibold">{event.name}</h2>
      <p>
        {event.venue} · {event.category}
      </p>
      <p>{dateTime(event.starts_at)}</p>
      <p>{rupees(event.price_paise)}</p>
      <p>{soldOut ? 'Sold out' : `${event.seats_available} seats left`}</p>
      <form onSubmit={handleSubmit} className="mt-3 flex items-end gap-3">
        <label className="block">
          Tickets
          <input
            type="number"
            min="1"
            max={event.seats_available}
            required
            value={tickets}
            onChange={(e) => setTickets(e.target.value)}
            className="mt-1 block w-24 rounded border border-slate-700 bg-slate-950 p-2"
          />
        </label>
        <button
          type="submit"
          disabled={busy || soldOut || started}
          className="rounded bg-indigo-600 px-4 py-2 font-semibold disabled:opacity-50"
        >
          Book
        </button>
      </form>
    </li>
  )
}

export default function EventList({ token, refresh = 0, onChange = () => {} }) {
  const [events, setEvents] = useState(null)
  const [version, setVersion] = useState(0)
  // Query string of the active search. Empty means "all upcoming events".
  const [query, setQuery] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    let ignore = false
    const path = query ? `/events/search?${query}` : '/events'
    request(path, { token })
      .then((data) => !ignore && setEvents(data))
      .catch((err) => !ignore && setError(err.message))
    return () => {
      ignore = true
    }
  }, [token, version, refresh, query])

  function changeQuery(next) {
    setMessage('')
    setError('')
    setQuery(next)
  }

  async function book(event, tickets) {
    setMessage('')
    setError('')
    try {
      await request(`/events/${event.id}/book`, { method: 'POST', body: { tickets }, token })
      setMessage(`Booked ${tickets} for ${event.name}.`)
    } catch (err) {
      setError(err.message)
    }
    // Reload either way: a failed booking can mean the seat count is out of date.
    // The active search stays, because query is state of its own.
    setVersion((v) => v + 1)
    onChange()
  }

  return (
    <section className="mx-auto mt-8 max-w-3xl space-y-4">
      <EventSearchForm onSearch={(values) => changeQuery(toQuery(values))} onClear={() => changeQuery('')} />
      {message && (
        <p role="status" className="text-green-400">
          {message}
        </p>
      )}
      {error && (
        <p role="alert" className="text-red-400">
          {error}
        </p>
      )}
      {!events && !error && <p>Loading events…</p>}
      {events?.length === 0 && (
        <p>{query ? 'No events match your search.' : 'No upcoming events.'}</p>
      )}
      <ul className="space-y-4">
        {events?.map((event) => (
          <EventCard key={event.id} event={event} onBook={book} />
        ))}
      </ul>
    </section>
  )
}
