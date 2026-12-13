const FIELDS = [
  { name: 'code', label: 'Code' },
  { name: 'name', label: 'Name' },
  { name: 'venue', label: 'Venue' },
  { name: 'category', label: 'Category' },
  { name: 'startsAt', label: 'Starts at', type: 'datetime-local' },
  { name: 'price', label: 'Price (₹)', type: 'number', min: '0', step: '0.01' },
  { name: 'seats', label: 'Seats', type: 'number', min: '0', step: '1', createOnly: true },
]

const inputClass = 'mt-1 block w-full rounded border border-slate-700 bg-slate-950 p-2'

// Controlled form: the parent owns the values, so it decides when to reset.
export default function EventForm({ label, values, onChange, onSubmit, submitLabel, withSeats, onClose }) {
  function handleSubmit(e) {
    e.preventDefault()
    onSubmit()
  }

  return (
    <form
      aria-label={label}
      onSubmit={handleSubmit}
      className="grid gap-3 rounded border border-slate-700 bg-slate-900 p-4 sm:grid-cols-2"
    >
      {FIELDS.filter((field) => withSeats || !field.createOnly).map(({ name, label: text, createOnly, ...rest }) => (
        <label key={name} className="block">
          {text}
          <input
            required
            type="text"
            {...rest}
            value={values[name]}
            onChange={(e) => onChange(name, e.target.value)}
            className={inputClass}
          />
        </label>
      ))}
      <div className="flex gap-3 sm:col-span-2">
        <button type="submit" className="rounded bg-indigo-600 px-4 py-2 font-semibold">
          {submitLabel}
        </button>
        {onClose && (
          <button type="button" onClick={onClose} className="rounded border border-slate-600 px-4 py-2">
            Close
          </button>
        )}
      </div>
    </form>
  )
}
