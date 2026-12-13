// Turns the search form's values into a query string for /api/events/search.
// Only filled fields are sent. The API takes prices in paise, the form in rupees.

function toPaise(rupees) {
  return String(Math.round(Number(rupees) * 100))
}

export function toQuery(values) {
  const params = new URLSearchParams()
  const add = (key, value) => {
    const text = value.trim()
    if (text) params.set(key, text)
  }
  add('name', values.name)
  add('venue', values.venue)
  add('category', values.category)
  add('date_from', values.from)
  add('date_to', values.to)
  if (values.min.trim()) params.set('min_price', toPaise(values.min))
  if (values.max.trim()) params.set('max_price', toPaise(values.max))
  return params.toString()
}
