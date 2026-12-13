import { fireEvent, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import AdminPanel from './AdminPanel.jsx'

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

const rock = {
  id: 1,
  code: 'ROCK-1',
  name: 'Rock Night',
  venue: 'City Hall',
  category: 'concert',
  starts_at: '2099-01-01T18:00:00Z',
  price_paise: 49900,
  seats_available: 10,
}

function mockApi(overrides = {}) {
  const routes = { 'GET /api/events': () => json([rock]), ...overrides }
  const fetchMock = vi.fn(async (url, { method }) => {
    const handler = routes[`${method} ${url}`]
    return handler ? handler() : json({ detail: 'Not found.' }, 404)
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

const callsTo = (fetchMock, method, url) =>
  fetchMock.mock.calls.filter(([u, options]) => u === url && options.method === method)

const bodySent = (fetchMock, method, url) =>
  JSON.parse(callsTo(fetchMock, method, url)[0][1].body)

async function fillCreateForm(overrides = {}) {
  const form = await screen.findByRole('form', { name: 'Create event' })
  const texts = {
    Code: 'ev-2',
    Name: 'Jazz Night',
    Venue: 'Blue Room',
    Category: 'jazz',
    'Price (₹)': '499.99',
    Seats: '50',
    ...overrides,
  }
  for (const [label, text] of Object.entries(texts)) {
    await userEvent.type(within(form).getByLabelText(label), text)
  }
  fireEvent.change(within(form).getByLabelText('Starts at'), {
    target: { value: '2099-02-01T20:30' },
  })
  return form
}

async function openEditForm() {
  await userEvent.click(await screen.findByRole('button', { name: 'Edit Rock Night' }))
  return screen.getByRole('form', { name: 'Edit Rock Night' })
}

describe('AdminPanel', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    vi.restoreAllMocks()
  })

  it('creates an event, with the price in paise', async () => {
    const fetchMock = mockApi({ 'POST /api/events': () => json({ id: 2 }, 201) })
    render(<AdminPanel token="abc" />)

    const form = await fillCreateForm()
    await userEvent.click(within(form).getByRole('button', { name: 'Create event' }))

    expect(await screen.findByRole('status')).toHaveTextContent('Created Jazz Night.')
    expect(bodySent(fetchMock, 'POST', '/api/events')).toEqual({
      code: 'ev-2',
      name: 'Jazz Night',
      venue: 'Blue Room',
      category: 'jazz',
      starts_at: new Date('2099-02-01T20:30').toISOString(),
      price_paise: 49999,
      seats_available: 50,
    })
    expect(within(form).getByLabelText('Name')).toHaveValue('')
    await vi.waitFor(() => expect(callsTo(fetchMock, 'GET', '/api/events')).toHaveLength(2))
  })

  it('shows why creating an event failed', async () => {
    mockApi({
      'POST /api/events': () =>
        json({ detail: 'An event with this code already exists.' }, 409),
    })
    render(<AdminPanel token="abc" />)

    const form = await fillCreateForm()
    await userEvent.click(within(form).getByRole('button', { name: 'Create event' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'An event with this code already exists.',
    )
  })

  it('adds seats to an event', async () => {
    const fetchMock = mockApi({ 'POST /api/events/1/add-seats': () => json({ id: 1 }) })
    render(<AdminPanel token="abc" />)

    await userEvent.type(await screen.findByLabelText('Seats to add to Rock Night'), '25')
    await userEvent.click(screen.getByRole('button', { name: 'Add seats to Rock Night' }))

    expect(await screen.findByRole('status')).toHaveTextContent('Added 25 seats to Rock Night.')
    expect(bodySent(fetchMock, 'POST', '/api/events/1/add-seats')).toEqual({ seats: 25 })
    await vi.waitFor(() => expect(callsTo(fetchMock, 'GET', '/api/events')).toHaveLength(2))
  })

  it('shows why adding seats failed', async () => {
    mockApi({
      'POST /api/events/1/add-seats': () =>
        json({ seats: ['Ensure this value is less than or equal to 1000000.'] }, 400),
    })
    render(<AdminPanel token="abc" />)

    await userEvent.type(await screen.findByLabelText('Seats to add to Rock Night'), '25')
    await userEvent.click(screen.getByRole('button', { name: 'Add seats to Rock Night' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'seats: Ensure this value is less than or equal to 1000000.',
    )
  })

  it('edits an event without sending seats', async () => {
    const fetchMock = mockApi({
      'PUT /api/events/1': () => json({ ...rock, name: 'Rock Night II' }),
    })
    render(<AdminPanel token="abc" />)

    const form = await openEditForm()
    expect(within(form).getByLabelText('Name')).toHaveValue('Rock Night')
    expect(within(form).getByLabelText('Price (₹)')).toHaveValue(499)
    expect(within(form).queryByLabelText('Seats')).not.toBeInTheDocument()

    fireEvent.change(within(form).getByLabelText('Name'), { target: { value: 'Rock Night II' } })
    await userEvent.click(within(form).getByRole('button', { name: 'Save' }))

    expect(await screen.findByRole('status')).toHaveTextContent('Saved Rock Night II.')
    expect(bodySent(fetchMock, 'PUT', '/api/events/1')).toEqual({
      code: 'ROCK-1',
      name: 'Rock Night II',
      venue: 'City Hall',
      category: 'concert',
      starts_at: new Date(rock.starts_at).toISOString(),
      price_paise: 49900,
    })
    await vi.waitFor(() =>
      expect(screen.queryByRole('form', { name: 'Edit Rock Night' })).not.toBeInTheDocument(),
    )
  })

  it('shows why an update failed and keeps the form open', async () => {
    mockApi({
      'PUT /api/events/1': () =>
        json({ detail: 'An event with this code already exists.' }, 409),
    })
    render(<AdminPanel token="abc" />)

    const form = await openEditForm()
    await userEvent.click(within(form).getByRole('button', { name: 'Save' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'An event with this code already exists.',
    )
    expect(screen.getByRole('form', { name: 'Edit Rock Night' })).toBeInTheDocument()
  })

  it('deletes an event after the admin confirms', async () => {
    const confirm = vi.spyOn(window, 'confirm').mockReturnValue(true)
    const fetchMock = mockApi({
      'DELETE /api/events/1': () => new Response(null, { status: 204 }),
    })
    render(<AdminPanel token="abc" />)

    await userEvent.click(await screen.findByRole('button', { name: 'Delete Rock Night' }))

    expect(confirm).toHaveBeenCalledWith('Delete Rock Night?')
    expect(await screen.findByRole('status')).toHaveTextContent('Deleted Rock Night.')
    expect(callsTo(fetchMock, 'DELETE', '/api/events/1')).toHaveLength(1)
  })

  it('does not delete when the admin says no', async () => {
    const confirm = vi.spyOn(window, 'confirm').mockReturnValue(false)
    const fetchMock = mockApi()
    render(<AdminPanel token="abc" />)

    await userEvent.click(await screen.findByRole('button', { name: 'Delete Rock Night' }))

    expect(confirm).toHaveBeenCalled()
    expect(callsTo(fetchMock, 'DELETE', '/api/events/1')).toHaveLength(0)
  })

  it('shows why a delete failed', async () => {
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    mockApi({
      'DELETE /api/events/1': () =>
        json({ detail: 'This event has bookings and cannot be deleted.' }, 409),
    })
    render(<AdminPanel token="abc" />)

    await userEvent.click(await screen.findByRole('button', { name: 'Delete Rock Night' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'This event has bookings and cannot be deleted.',
    )
  })
})
