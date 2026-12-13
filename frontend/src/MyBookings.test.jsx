import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App.jsx'
import MyBookings from './MyBookings.jsx'

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

const booking = {
  id: 7,
  event: 1,
  tickets: 2,
  unit_price_paise: 49900,
  total_price_paise: 99800,
  status: 'confirmed',
  booked_at: '2026-12-13T06:00:00Z',
  event_name: 'Rock Night',
  event_venue: 'City Hall',
  event_starts_at: '2099-01-01T18:00:00Z',
}

function mockApi(routes) {
  const fetchMock = vi.fn(async (url, { method }) => {
    const handler = routes[`${method} ${url}`]
    return handler ? handler() : json({ detail: 'Not found.' }, 404)
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

const listing = (...bookings) => ({ 'GET /api/bookings/me': () => json(bookings) })

const cancelButton = () => screen.queryByRole('button', { name: 'Cancel' })

describe('MyBookings', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    localStorage.clear()
  })

  it('shows each booking with its event, tickets and total', async () => {
    mockApi(listing(booking))
    render(<MyBookings token="abc" />)

    const item = await screen.findByRole('listitem')

    expect(item).toHaveTextContent('Rock Night')
    expect(item).toHaveTextContent('City Hall')
    expect(item).toHaveTextContent('2 tickets')
    expect(item).toHaveTextContent('₹998.00')
  })

  it('cancels a booking and reloads the list', async () => {
    let status = 'confirmed'
    const fetchMock = mockApi({
      'GET /api/bookings/me': () => json([{ ...booking, status }]),
      'POST /api/bookings/7/cancel': () => {
        status = 'cancelled'
        return json({ ...booking, status })
      },
    })
    render(<MyBookings token="abc" />)

    await userEvent.click(await screen.findByRole('button', { name: 'Cancel' }))

    expect(await screen.findByText('Cancelled')).toBeInTheDocument()
    expect(cancelButton()).not.toBeInTheDocument()
    const [, options] = fetchMock.mock.calls.find(([url]) => url === '/api/bookings/7/cancel')
    expect(options.headers.Authorization).toBe('Bearer abc')
  })

  it('shows why a cancellation failed', async () => {
    mockApi({
      ...listing(booking),
      'POST /api/bookings/7/cancel': () => json({ detail: 'The event has started.' }, 409),
    })
    render(<MyBookings token="abc" />)

    await userEvent.click(await screen.findByRole('button', { name: 'Cancel' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('The event has started.')
  })

  it('offers no Cancel for a cancelled booking', async () => {
    mockApi(listing({ ...booking, status: 'cancelled' }))
    render(<MyBookings token="abc" />)

    expect(await screen.findByText('Cancelled')).toBeInTheDocument()
    expect(cancelButton()).not.toBeInTheDocument()
  })

  it('offers no Cancel once the event has started', async () => {
    mockApi(listing({ ...booking, event_starts_at: '2020-01-01T18:00:00Z' }))
    render(<MyBookings token="abc" />)

    expect(await screen.findByRole('listitem')).toHaveTextContent('Rock Night')
    expect(cancelButton()).not.toBeInTheDocument()
  })

  it('says when there are no bookings', async () => {
    mockApi(listing())
    render(<MyBookings token="abc" />)

    expect(await screen.findByText('No bookings yet.')).toBeInTheDocument()
  })

  it('shows why the bookings could not be loaded', async () => {
    mockApi({ 'GET /api/bookings/me': () => json({ detail: 'Server error.' }, 500) })
    render(<MyBookings token="abc" />)

    expect(await screen.findByRole('alert')).toHaveTextContent('Server error.')
  })

  it('keeps the event seats and the bookings in step in the app', async () => {
    let bookings = []
    let seats = 10
    localStorage.setItem('token', 'abc')
    mockApi({
      'GET /api/auth/me': () => json({ id: 1, email: 'a@example.com', is_staff: false }),
      'GET /api/events': () =>
        json([
          {
            id: 1,
            name: 'Rock Night',
            venue: 'City Hall',
            category: 'concert',
            starts_at: '2099-01-01T18:00:00Z',
            price_paise: 49900,
            seats_available: seats,
          },
        ]),
      'GET /api/bookings/me': () => json(bookings),
      'POST /api/events/1/book': () => {
        seats = 9
        bookings = [{ ...booking, tickets: 1 }]
        return json(bookings[0], 201)
      },
      'POST /api/bookings/7/cancel': () => {
        seats = 10
        bookings = [{ ...booking, tickets: 1, status: 'cancelled' }]
        return json(bookings[0])
      },
    })
    render(<App />)

    await userEvent.click(await screen.findByRole('button', { name: 'Book' }))
    await userEvent.click(await screen.findByRole('button', { name: 'Cancel' }))

    expect(await screen.findByText('10 seats left')).toBeInTheDocument()
    expect(await screen.findByText('Cancelled')).toBeInTheDocument()
  })
})
