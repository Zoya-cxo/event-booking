# Event Ticket Booking System

A full-stack event ticket booking app built for the Incubyte TDD kata. Users register, log in, search upcoming events, book tickets and cancel bookings. Admins manage events and seats.

- **Backend:** Django 6 and Django REST Framework, PostgreSQL, JWT login (SimpleJWT)
- **Frontend:** React, Vite, Tailwind CSS (a single-page app)
- **Tests:** pytest (130 tests, 98% coverage) and Vitest (47 tests)
- **CI:** GitHub Actions runs both suites and the frontend build on every push

Live deployment: none. The app runs locally (see below).

## Screenshots

| Login | Events list |
|---|---|
| ![Login](docs/screenshots/01-login.png) | ![Events list](docs/screenshots/02-events.png) |

| Search | My bookings |
|---|---|
| ![Search](docs/screenshots/03-search.png) | ![My bookings](docs/screenshots/04-my-bookings.png) |

| Admin | Mobile (390px) |
|---|---|
| ![Admin](docs/screenshots/05-admin.png) | ![Mobile](docs/screenshots/06-mobile.png) |

## Features

- Register and log in with an email and password (JWT access token).
- Upcoming events list, soonest first. Sold-out events stay visible with a disabled Book button.
- Search by name, venue, category, date range and price range.
- Book any number of tickets up to the seats left. Cancel a booking before the event starts.
- "My Bookings" page with a Cancel button on bookings that can still be cancelled.
- Admin screen: create, edit and delete events, and add seats.
- Responsive layout (checked at 390px).

## Setup

You need Docker, Python 3.14 and Node 20.

### 1. Database

From the repository root:

```sh
docker compose up -d --wait
```

This starts PostgreSQL 17 on host port **5433** (not 5432, so it does not clash with a Postgres you may already run).

### 2. Backend

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py migrate
python manage.py runserver
```

The API runs on http://localhost:8000.

Settings come from environment variables, with local defaults that match `docker-compose.yml`:

| Variable | Default |
|---|---|
| `DJANGO_SECRET_KEY` | an insecure development key (set your own, at least 32 bytes, anywhere that is not local) |
| `DJANGO_DEBUG` | `1` |
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | `eventbooking` |
| `POSTGRES_HOST` / `POSTGRES_PORT` | `localhost` / `5433` |

### 3. Create an admin

Registration always creates a regular user and ignores `is_staff`. Admins are made on the command line:

```sh
python manage.py create_admin --email you@example.com --password 'choose-a-strong-password'
```

If the email already belongs to a user, that user is promoted and their password is left alone.

### 4. Frontend

In a second terminal:

```sh
cd frontend
npm install
npm run dev
```

The app runs on http://localhost:5173. The dev server proxies `/api` to the backend on port 8000.

## API

Paths have no trailing slash, as in the assignment. All endpoints except register and login need an `Authorization: Bearer <access token>` header.

| Method and path | Who | What |
|---|---|---|
| `POST /api/auth/register` | anyone | Create a regular user |
| `POST /api/auth/login` | anyone | Exchange email and password for JWT tokens |
| `GET /api/auth/me` | logged in | Current user (the app uses it after a reload) |
| `GET /api/events` | logged in | Upcoming events, soonest first |
| `GET /api/events/search` | logged in | Filter by `name`, `venue`, `category`, `min_price`, `max_price` (paise), `date_from`, `date_to` (YYYY-MM-DD, UTC) |
| `GET /api/events/<id>` | logged in | One event |
| `POST /api/events` | admin | Create an event |
| `PUT /api/events/<id>` | admin | Update an event (seats are ignored) |
| `DELETE /api/events/<id>` | admin | Delete an event with no bookings |
| `POST /api/events/<id>/add-seats` | admin | Add seats, body `{ "seats": 50 }` |
| `POST /api/events/<id>/book` | logged in | Book tickets, body `{ "tickets": 2 }` |
| `GET /api/bookings/me` | logged in | The logged-in user's bookings |
| `POST /api/bookings/<id>/cancel` | owner | Cancel a booking |

Status codes: 400 bad input, 401 not logged in, 403 not allowed, 404 not found (or not yours), 409 a valid request that clashes with the current state (not enough seats, duplicate event code, event started, already cancelled, event has bookings).

## Design decisions

The full reasoning is in [docs/DECISIONS.md](docs/DECISIONS.md). The ones that matter most:

- **No overselling.** Booking is one conditional database `UPDATE` inside a transaction, so two people clicking for the last seat cannot both win. A threaded test proves it, and I checked that the test can fail by running it against a deliberately naive read-check-save version.
- **Money is whole paise.** The price is copied onto each booking, so a later price change never alters old bookings.
- **The server decides if an event has started**, using its own clock, in UTC.
- **Business rules live in service functions**, separate from the views, so they are tested without HTTP.
- **Admins cannot be created through the API.** A test sends `is_staff: true` on registration and checks the new user is not an admin.

## Project layout

```text
backend/
  config/ settings, URLs, shared Conflict (409) exception
  accounts/ custom email-login user, register, login, me, create_admin command
  events/ event model, serializers, filters, permissions, services, views
  bookings/ booking model, services (book, cancel, add seats), views
frontend/src/ App, AuthForm, EventList, EventSearchForm, MyBookings, AdminPanel,
               EventForm, api.js (API client), and a Vitest test beside each part
docs/ DECISIONS.md, screenshots, test reports
prompts/ my AI chat history (see "My AI Usage")
```


## Tests

The backend tests need the database from step 1 running.

```sh
cd backend && pytest          # 130 tests, with a coverage report
cd frontend && npm test       # 47 tests
```

Latest results: 130 passed at 98% coverage (only `asgi.py` and `wsgi.py` are uncovered), and 47 passed. The full verbose output is saved in:

- [docs/test-reports/backend-pytest.txt](docs/test-reports/backend-pytest.txt)
- [docs/test-reports/frontend-vitest.txt](docs/test-reports/frontend-vitest.txt)

The frontend tests mock `fetch`, so they check the screens, not the live connection to the API. I checked that by hand in the browser.

### How I used TDD

The history follows red then green. A `test:` commit adds failing tests, and the next `feat:` commit makes them pass. Some commits are exceptions and say so in their message: the concurrency test (it passes against the existing code, so I proved it can fail instead) and a styling fix (line wrapping cannot be tested in jsdom).

## CI

`.github/workflows/ci.yml` runs on every push to `main` and on pull requests. The backend job runs pytest against a PostgreSQL 17 service container. The frontend job runs `npm ci`, `npm test` and `npm run build`.

## Known limitations

- Two simultaneous sign-ups with the same email can end in a 500 instead of a 409. The check and the insert are not atomic.
- I saw one 500 on `POST /api/events` during manual testing. I did not capture the cause. My guess is a double-submit race on the unique event code, but I have not confirmed it.
- Email uniqueness ignoring case relies on `save()` lowercasing the address. `bulk_create()` and `QuerySet.update()` skip `save()`, and there is no database-level case-insensitive constraint.
- The development `SECRET_KEY` is shorter than 32 bytes, which is why the test report shows `InsecureKeyLengthWarning`. Set `DJANGO_SECRET_KEY` to a longer value outside local use.
- An event with any bookings, even cancelled ones, cannot be deleted through the API. I chose to keep the booking history.
- Not deployed.

## My AI Usage

**Tool:** Claude (claude.ai chat). I used no other AI tool. Every commit where Claude helped carries a `Co-authored-by: Claude` trailer, and the complete chat history is in [prompts/](prompts/).

**How I used it:** I worked with Claude as a mentor. It proposed each step, and I ran every command, read the output and made the commits myself. In practice:

- **Claude wrote** most of the production code and the tests: the models, serializers, views, services, filters, the React components and the Vitest tests. It also wrote the CI workflow and drafted this README.
- **I did:** set up the machine and the repository, ran every command and test run, committed each step, debugged my environment (a Postgres already running on port 5432 led me to port 5433), wrote the first draft of `docs/DECISIONS.md`, tried the whole app in the browser, and took the screenshots.
- **Decisions I made or agreed to after discussion:** the status codes (400 versus 409), storing money in paise, the server clock deciding "started", ignoring seats on event update, refusing to delete events with bookings, and keeping admin creation off the API.
- **Checks I did on Claude's work:** I rejected or reworded several commit messages that overstated what I had done. I ran the concurrency test against a naive booking function to prove the test can fail. I replaced my local file paths in the test reports before committing them.

**Reflection:** AI made me faster, but its code still needed checking beyond the happy path. For example, deleting an event that had bookings raised an unhandled ProtectedError and returned a 500; it now returns a 409, and the booking history is kept. A port clash with a local PostgreSQL also taught me to check what is actually running before changing code. Next time I will write failing tests for how a delete affects related records before building the endpoint.
