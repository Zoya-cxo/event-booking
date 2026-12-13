import { useState } from 'react'

const EMPTY = { name: '', venue: '', category: '', from: '', to: '', min: '', max: '' }
const inputClass = 'mt-1 block w-full rounded border border-slate-700 bg-slate-950 p-2'

function Field({ label, name, values, onChange, type = 'text', ...rest }) {
  return (
    <label className="block">
      {label}
      <input
        type={type}
        value={values[name]}
        onChange={(e) => onChange(name, e.target.value)}
        className={inputClass}
        {...rest}
      />
    </label>
  )
}

export default function EventSearchForm({ onSearch, onClear }) {
  const [values, setValues] = useState(EMPTY)
  const change = (name, value) => setValues((current) => ({ ...current, [name]: value }))

  function handleSubmit(e) {
    e.preventDefault()
    onSearch(values)
  }

  function handleClear() {
    setValues(EMPTY)
    onClear()
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="grid gap-3 rounded border border-slate-700 bg-slate-900 p-4 sm:grid-cols-2"
    >
      <Field label="Name" name="name" values={values} onChange={change} />
      <Field label="Venue" name="venue" values={values} onChange={change} />
      <Field label="Category" name="category" values={values} onChange={change} />
      <div className="hidden sm:block" />
      <Field label="From" name="from" type="date" values={values} onChange={change} />
      <Field label="To" name="to" type="date" values={values} onChange={change} />
      <Field
        label="Min price (₹)"
        name="min"
        type="number"
        min="0"
        step="0.01"
        values={values}
        onChange={change}
      />
      <Field
        label="Max price (₹)"
        name="max"
        type="number"
        min="0"
        step="0.01"
        values={values}
        onChange={change}
      />
      <div className="flex gap-3 sm:col-span-2">
        <button type="submit" className="rounded bg-indigo-600 px-4 py-2 font-semibold">
          Search
        </button>
        <button
          type="button"
          onClick={handleClear}
          className="rounded border border-slate-600 px-4 py-2"
        >
          Clear
        </button>
      </div>
    </form>
  )
}
