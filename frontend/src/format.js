export const rupees = (paise) => `₹${(paise / 100).toFixed(2)}`

// A month name keeps 12 January from reading as 1 December.
export const dateTime = (iso) =>
  new Date(iso).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })
