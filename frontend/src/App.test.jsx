import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App.jsx'

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

const user = { id: 1, email: 'a@example.com', is_staff: false }

function mockApi(routes) {
  const fetchMock = vi.fn(async (url, { method }) => {
    const handler = routes[`${method} ${url}`]
    return handler ? handler() : json({ detail: 'Not found.' }, 404)
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

const loggedInRoutes = {
  'POST /api/auth/login': () => json({ access: 'abc', refresh: 'def' }),
  'GET /api/auth/me': () => json(user),
}

async function fillAndSubmit(button) {
  const actor = userEvent.setup()
  await actor.type(screen.getByLabelText('Email'), 'a@example.com')
  await actor.type(screen.getByLabelText('Password'), 's3cret-pass')
  await actor.click(screen.getByRole('button', { name: button }))
}

describe('authentication', () => {
  beforeEach(() => localStorage.clear())
  afterEach(() => vi.unstubAllGlobals())

  it('asks a visitor to log in', () => {
    mockApi({})
    render(<App />)

    expect(screen.getByLabelText('Email')).toBeInTheDocument()
    expect(screen.getByLabelText('Password')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Log in' })).toBeInTheDocument()
  })

  it('logs in and remembers the token', async () => {
    mockApi(loggedInRoutes)
    render(<App />)

    await fillAndSubmit('Log in')

    expect(await screen.findByText('a@example.com')).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBe('abc')
  })

  it('shows why a login failed', async () => {
    mockApi({
      'POST /api/auth/login': () => json({ detail: 'Wrong email or password.' }, 401),
    })
    render(<App />)

    await fillAndSubmit('Log in')

    expect(await screen.findByRole('alert')).toHaveTextContent('Wrong email or password.')
  })

  it('registers and then logs in', async () => {
    const fetchMock = mockApi({
      ...loggedInRoutes,
      'POST /api/auth/register': () => json(user, 201),
    })
    render(<App />)

    await userEvent.click(screen.getByRole('button', { name: 'Create an account' }))
    await fillAndSubmit('Register')

    expect(await screen.findByText('a@example.com')).toBeInTheDocument()
    expect(fetchMock.mock.calls.map(([url]) => url).slice(0, 2)).toEqual([
      '/api/auth/register',
      '/api/auth/login',
    ])
  })

  it('stays logged in after a reload', async () => {
    localStorage.setItem('token', 'abc')
    mockApi(loggedInRoutes)
    render(<App />)

    expect(await screen.findByText('a@example.com')).toBeInTheDocument()
  })

  it('drops a token the server rejects', async () => {
    localStorage.setItem('token', 'expired')
    mockApi({
      'GET /api/auth/me': () => json({ detail: 'Token is invalid.' }, 401),
    })
    render(<App />)

    expect(await screen.findByRole('button', { name: 'Log in' })).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBeNull()
  })

  it('logs out', async () => {
    localStorage.setItem('token', 'abc')
    mockApi(loggedInRoutes)
    render(<App />)

    await userEvent.click(await screen.findByRole('button', { name: 'Log out' }))

    expect(screen.getByRole('button', { name: 'Log in' })).toBeInTheDocument()
    expect(localStorage.getItem('token')).toBeNull()
  })
})
