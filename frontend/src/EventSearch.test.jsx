import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import EventList from './EventList.jsx'

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

const rock = {
  id: 1,
  name: 'Rock Night',
  venue: 'City Hall',
  category: 'concert',
  starts_at: '2099-01-01T18:00:00Z',
  price_paise: 49900,
  seats_available: 10,
}
const derby = { ...rock, id: 2, name: 'Derby', venue: 'Stadium', category: 'sports' }

function mockApi({ search = () => json([rock]), book } = {}) {
  const fetchMock = vi.fn(async (url, { method }) => {
    const [path] = url.split('?')
    if (method === 'GET' && path === '/api/events') return json([rock, derby])
    if (method === 'GET' && path === '/api/events/search') return search()
    if (method === 'POST' && book) return book()
    return json({ detail: 'Not found.' }, 404)
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

const type = (label, text) => userEvent.type(screen.getByLabelText(label), text)
const set = (label, value) =>
  fireEvent.change(screen.getByLabelText(label), { target: { value } })
const search = () => userEvent.click(screen.getByRole('button', { name: 'Search' }))

const searchParams = (fetchMock) =>
  fetchMock.mock.calls
    .map(([url]) => url)
    .filter((url) => url.startsWith('/api/events/search'))
    .map((url) => Object.fromEntries(new URLSearchParams(url.split('?')[1])))

describe('EventList search', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('sends only the filled filters, with prices in paise', async () => {
    const fetchMock = mockApi()
    render(<EventList token="abc" />)
    await screen.findByText('Derby')

    await type('Name', 'rock')
    set('Category', 'concert')
    await type('Min price (₹)', '100')
    await type('Max price (₹)', '499.99')
    await search()

    await vi.waitFor(() => expect(screen.queryByText('Derby')).not.toBeInTheDocument())
    expect(searchParams(fetchMock).at(-1)).toEqual({
      name: 'rock',
      category: 'concert',
      min_price: '10000',
      max_price: '49999',
    })
  })

  it('searches by venue and date range', async () => {
    const fetchMock = mockApi()
    render(<EventList token="abc" />)
    await screen.findByText('Derby')

    await type('Venue', 'hall')
    set('From', '2099-01-01')
    set('To', '2099-01-31')
    await search()

    await vi.waitFor(() =>
      expect(searchParams(fetchMock).at(-1)).toEqual({
        venue: 'hall',
        date_from: '2099-01-01',
        date_to: '2099-01-31',
      }),
    )
  })

  it('says when nothing matches', async () => {
    mockApi({ search: () => json([]) })
    render(<EventList token="abc" />)
    await screen.findByText('Derby')

    await type('Name', 'opera')
    await search()

    expect(await screen.findByText('No events match your search.')).toBeInTheDocument()
  })

  it('clears the filters and shows all events again', async () => {
    mockApi()
    render(<EventList token="abc" />)
    await screen.findByText('Derby')
    await type('Name', 'rock')
    await search()
    await vi.waitFor(() => expect(screen.queryByText('Derby')).not.toBeInTheDocument())

    await userEvent.click(screen.getByRole('button', { name: 'Clear' }))

    expect(await screen.findByText('Derby')).toBeInTheDocument()
    expect(screen.getByLabelText('Name')).toHaveValue('')
  })

  it('shows why a search failed', async () => {
    mockApi({ search: () => json({ min_price: ['Enter a number.'] }, 400) })
    render(<EventList token="abc" />)
    await screen.findByText('Derby')

    await type('Name', 'rock')
    await search()

    expect(await screen.findByRole('alert')).toHaveTextContent('min_price: Enter a number.')
  })

  it('keeps the filter when the list reloads after a booking', async () => {
    const fetchMock = mockApi({ book: () => json({ id: 7 }, 201) })
    render(<EventList token="abc" />)
    await screen.findByText('Derby')
    await type('Name', 'rock')
    await search()
    await vi.waitFor(() => expect(screen.queryByText('Derby')).not.toBeInTheDocument())

    await userEvent.click(screen.getByRole('button', { name: 'Book' }))

    await vi.waitFor(() => expect(searchParams(fetchMock)).toHaveLength(2))
    expect(searchParams(fetchMock).at(-1)).toEqual({ name: 'rock' })
  })
})
