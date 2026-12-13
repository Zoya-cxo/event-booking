import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import EventList from './EventList.jsx'

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

const concert = {
  id: 1,
  code: 'ROCK1',
  name: 'Rock Night',
  venue: 'City Hall',
  category: 'concert',
  starts_at: '2099-01-01T18:00:00Z',
  price_paise: 49900,
  seats_available: 10,
}

function mockApi(routes) {
  const fetchMock = vi.fn(async (url, { method }) => {
    const handler = routes[`${method} ${url}`]
    return handler ? handler() : json({ detail: 'Not found.' }, 404)
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

const listing = (...events) => ({ 'GET /api/events': () => json(events) })

async function book(tickets) {
  const input = await screen.findByLabelText('Tickets')
  await userEvent.clear(input)
  await userEvent.type(input, tickets)
  await userEvent.click(screen.getByRole('button', { name: 'Book' }))
}

describe('EventList', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('shows each event with its venue, price and seats', async () => {
    mockApi(listing(concert))
    render(<EventList token="abc" />)

    const item = await screen.findByRole('listitem')

    expect(item).toHaveTextContent('Rock Night')
    expect(item).toHaveTextContent('City Hall')
    expect(item).toHaveTextContent('₹499.00')
    expect(item).toHaveTextContent('10 seats left')
  })

  it('books the chosen number of tickets and refreshes the seats', async () => {
    let seats = 10
    const fetchMock = mockApi({
      'GET /api/events': () => json([{ ...concert, seats_available: seats }]),
      'POST /api/events/1/book': () => {
        seats = 8
        return json({ id: 7 }, 201)
      },
    })
    render(<EventList token="abc" />)

    await book('2')

    expect(await screen.findByRole('status')).toHaveTextContent('Booked 2 for Rock Night.')
    expect(await screen.findByText('8 seats left')).toBeInTheDocument()
    const [, options] = fetchMock.mock.calls.find(([url]) => url === '/api/events/1/book')
    expect(options.body).toBe('{"tickets":2}')
    expect(options.headers.Authorization).toBe('Bearer abc')
  })

  it('shows why a booking failed', async () => {
    mockApi({
      ...listing(concert),
      'POST /api/events/1/book': () => json({ detail: 'Not enough seats.' }, 409),
    })
    render(<EventList token="abc" />)

    await book('2')

    expect(await screen.findByRole('alert')).toHaveTextContent('Not enough seats.')
  })

  it('cannot book a sold out event', async () => {
    mockApi(listing({ ...concert, seats_available: 0 }))
    render(<EventList token="abc" />)

    expect(await screen.findByText('Sold out')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Book' })).toBeDisabled()
  })

  it('cannot book an event that has started', async () => {
    mockApi(listing({ ...concert, starts_at: '2020-01-01T18:00:00Z' }))
    render(<EventList token="abc" />)

    expect(await screen.findByRole('button', { name: 'Book' })).toBeDisabled()
  })

  it('says when there are no upcoming events', async () => {
    mockApi(listing())
    render(<EventList token="abc" />)

    expect(await screen.findByText('No upcoming events.')).toBeInTheDocument()
  })

  it('shows why the events could not be loaded', async () => {
    mockApi({ 'GET /api/events': () => json({ detail: 'Server error.' }, 500) })
    render(<EventList token="abc" />)

    expect(await screen.findByRole('alert')).toHaveTextContent('Server error.')
  })
})
