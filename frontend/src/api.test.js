import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError, request } from './api.js'

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

describe('request', () => {
  let fetchMock

  beforeEach(() => {
    fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
  })

  afterEach(() => vi.unstubAllGlobals())

  it('calls the API path and returns the parsed body', async () => {
    fetchMock.mockResolvedValue(json([{ id: 1 }]))

    await expect(request('/events')).resolves.toEqual([{ id: 1 }])

    const [url, options] = fetchMock.mock.calls[0]
    expect(url).toBe('/api/events')
    expect(options.method).toBe('GET')
    expect(options.headers.Authorization).toBeUndefined()
  })

  it('sends a body as JSON', async () => {
    fetchMock.mockResolvedValue(json({ id: 1 }, 201))

    await request('/events/1/book', { method: 'POST', body: { tickets: 2 } })

    const [, options] = fetchMock.mock.calls[0]
    expect(options.method).toBe('POST')
    expect(options.headers['Content-Type']).toBe('application/json')
    expect(options.body).toBe('{"tickets":2}')
  })

  it('sends the token as a Bearer header', async () => {
    fetchMock.mockResolvedValue(json({}))

    await request('/auth/me', { token: 'abc' })

    const [, options] = fetchMock.mock.calls[0]
    expect(options.headers.Authorization).toBe('Bearer abc')
  })

  it('returns null when there is no content', async () => {
    fetchMock.mockResolvedValue(new Response(null, { status: 204 }))

    await expect(request('/events/1', { method: 'DELETE' })).resolves.toBeNull()
  })

  it('throws the status and detail message of an error', async () => {
    fetchMock.mockResolvedValue(json({ detail: 'Not enough seats.' }, 409))

    const error = await request('/events/1/book').catch((e) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(409)
    expect(error.message).toBe('Not enough seats.')
  })

  it('names the fields in a validation error', async () => {
    fetchMock.mockResolvedValue(
      json({ email: ['Enter a valid email address.'] }, 400),
    )

    await expect(request('/auth/register')).rejects.toMatchObject({
      status: 400,
      message: 'email: Enter a valid email address.',
    })
  })

  it('copes with an error that is not JSON', async () => {
    fetchMock.mockResolvedValue(new Response('<h1>Bad gateway</h1>', { status: 502 }))

    await expect(request('/events')).rejects.toMatchObject({
      status: 502,
      message: 'Request failed (502).',
    })
  })
})
