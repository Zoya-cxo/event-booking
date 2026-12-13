// Converts between an event from the API and the values the admin form edits.

const pad = (n) => String(n).padStart(2, '0')

// <input type="datetime-local"> wants local time as YYYY-MM-DDTHH:mm.
export function toLocalInput(iso) {
  const d = new Date(iso)
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

export const EMPTY_EVENT = {
  code: '',
  name: '',
  venue: '',
  category: '',
  startsAt: '',
  price: '',
  seats: '',
}

export function fromEvent(event) {
  return {
    code: event.code,
    name: event.name,
    venue: event.venue,
    category: event.category,
    startsAt: toLocalInput(event.starts_at),
    price: String(event.price_paise / 100),
    seats: '',
  }
}

// The form takes rupees, the API takes paise. Seats are not part of this
// payload: they are set when an event is created and never by an update.
export function toPayload(values) {
  return {
    code: values.code,
    name: values.name,
    venue: values.venue,
    category: values.category,
    starts_at: new Date(values.startsAt).toISOString(),
    price_paise: Math.round(Number(values.price) * 100),
  }
}
