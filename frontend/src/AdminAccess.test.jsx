import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App.jsx'

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

function mockApi(me) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url, { method }) => {
      if (method === 'GET' && url === '/api/auth/me') return json(me)
      if (method === 'GET') return json([])
      return json({ detail: 'Not found.' }, 404)
    }),
  )
}

const staff = { id: 1, email: 'boss@example.com', is_staff: true }
const regular = { id: 2, email: 'a@example.com', is_staff: false }

describe('admin access', () => {
  beforeEach(() => localStorage.setItem('token', 'abc'))
  afterEach(() => {
    vi.unstubAllGlobals()
    localStorage.clear()
  })

  it('shows staff an Admin button', async () => {
    mockApi(staff)
    render(<App />)

    expect(await screen.findByRole('button', { name: 'Admin' })).toBeInTheDocument()
  })

  it('does not show a regular user an Admin button', async () => {
    mockApi(regular)
    render(<App />)

    await screen.findByText('a@example.com')
    expect(screen.queryByRole('button', { name: 'Admin' })).not.toBeInTheDocument()
  })

  it('switches between the admin screen and the events', async () => {
    mockApi(staff)
    render(<App />)

    await userEvent.click(await screen.findByRole('button', { name: 'Admin' }))
    expect(await screen.findByRole('form', { name: 'Create event' })).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: 'Events' }))
    expect(await screen.findByRole('button', { name: 'Search' })).toBeInTheDocument()
  })
})
