import { useEffect, useState } from 'react'
import { request } from './api.js'
import EventForm from './EventForm.jsx'
import { EMPTY_EVENT, fromEvent, toPayload } from './eventForm.js'
import { dateTime, rupees } from './format.js'

function AddSeats({ event, onAdd }) {
  const [seats, setSeats] = useState('')

  return (
    <div className="mt-3 flex items-end gap-3">
      <input
        type="number"
        min="1"
        step="1"
        aria-label={`Seats to add to ${event.name}`}
        value={seats}
        onChange={(e) => setSeats(e.target.value)}
        className="block w-28 rounded border border-slate-700 bg-slate-950 p-2"
      />
      <button
        type="button"
        aria-label={`Add seats to ${event.name}`}
        onClick={() => onAdd(event, Number(seats))}
        className="rounded border border-slate-600 px-4 py-2"
      >
        Add seats
      </button>
    </div>
  )
}

export default function AdminPanel({ token }) {
  const [events, setEvents] = useState(null)
  const [version, setVersion] = useState(0)
  const [createValues, setCreateValues] = useState(EMPTY_EVENT)
  // The event being edited: { id, values }, or null.
  const [editing, setEditing] = useState(null)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    let ignore = false
    request('/events', { token })
      .then((data) => !ignore && setEvents(data))
      .catch((err) => !ignore && setError(err.message))
    return () => {
      ignore = true
    }
  }, [token, version])

  // Runs one API call. On success: after() updates the form state, then the
  // message is shown and the list reloads. On failure the error is shown and
  // the forms stay as they are.
  async function run(action, success, after = () => {}) {
    setMessage('')
    setError('')
    try {
      await action()
    } catch (err) {
      setError(err.message)
      return
    }
    after()
    setMessage(success)
    setVersion((v) => v + 1)
  }

  const createEvent = () =>
    run(
      () =>
        request('/events', {
          method: 'POST',
          body: { ...toPayload(createValues), seats_available: Number(createValues.seats) },
          token,
        }),
      `Created ${createValues.name}.`,
      () => setCreateValues(EMPTY_EVENT),
    )

  const saveEvent = () =>
    run(
      () =>
        request(`/events/${editing.id}`, { method: 'PUT', body: toPayload(editing.values), token }),
      `Saved ${editing.values.name}.`,
      () => setEditing(null),
    )

  function deleteEvent(event) {
    if (!window.confirm(`Delete ${event.name}?`)) return
    return run(
      () => request(`/events/${event.id}`, { method: 'DELETE', token }),
      `Deleted ${event.name}.`,
    )
  }

  const addSeats = (event, seats) =>
    run(
      () => request(`/events/${event.id}/add-seats`, { method: 'POST', body: { seats }, token }),
      `Added ${seats} seats to ${event.name}.`,
    )

  return (
    <section className="mx-auto mt-8 max-w-3xl space-y-6">
      <h2 className="text-xl font-bold">Admin</h2>
      <EventForm
        label="Create event"
        submitLabel="Create event"
        withSeats
        values={createValues}
        onChange={(name, value) => setCreateValues((v) => ({ ...v, [name]: value }))}
        onSubmit={createEvent}
      />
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
      {events?.length === 0 && <p>No upcoming events.</p>}
      <ul className="space-y-4">
        {events?.map((event) => (
          <li key={event.id} className="rounded border border-slate-700 bg-slate-900 p-4">
            <h3 className="text-lg font-semibold">{event.name}</h3>
            <p>
              {event.code} · {event.venue} · {event.category}
            </p>
            <p>{dateTime(event.starts_at)}</p>
            <p>
              {rupees(event.price_paise)} · {event.seats_available} seats available
            </p>
            <div className="mt-3 flex gap-3">
              <button
                type="button"
                aria-label={`Edit ${event.name}`}
                onClick={() => setEditing({ id: event.id, values: fromEvent(event) })}
                className="rounded border border-slate-600 px-4 py-2"
              >
                Edit
              </button>
              <button
                type="button"
                aria-label={`Delete ${event.name}`}
                onClick={() => deleteEvent(event)}
                className="rounded border border-red-400 px-4 py-2 text-red-400"
              >
                Delete
              </button>
            </div>
            <AddSeats event={event} onAdd={addSeats} />
            {editing?.id === event.id && (
              <div className="mt-4">
                <EventForm
                  label={`Edit ${event.name}`}
                  submitLabel="Save"
                  values={editing.values}
                  onChange={(name, value) =>
                    setEditing((current) => ({ ...current, values: { ...current.values, [name]: value } }))
                  }
                  onSubmit={saveEvent}
                  onClose={() => setEditing(null)}
                />
              </div>
            )}
          </li>
        ))}
      </ul>
    </section>
  )
}
