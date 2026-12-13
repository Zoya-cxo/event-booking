export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

// DRF sends either {"detail": "..."} or {"field": ["...", ...]}.
function errorMessage(data, status) {
  if (data?.detail) return data.detail
  if (!data) return `Request failed (${status}).`
  return Object.entries(data)
    .map(([field, messages]) => `${field}: ${[messages].flat().join(' ')}`)
    .join(' ')
}

export async function request(path, { method = 'GET', body, token } = {}) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`

  const response = await fetch(`/api${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  if (response.status === 204) return null

  const data = await response.json().catch(() => null)
  if (!response.ok) {
    throw new ApiError(response.status, errorMessage(data, response.status))
  }
  return data
}
