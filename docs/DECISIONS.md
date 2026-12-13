# Decisions

Notes on the choices I made and what happens where the assignment doesn't say.

## Error codes I use
400 for bad input, 401 not logged in, 403 not allowed, 404 not found or not yours, 409 when the request is fine but clashes with the current state (not enough seats, duplicate code, already cancelled, event started).

## Stack and setup

**Django REST Framework with PostgreSQL.** I've used Django REST before and the deadline is short, so I stuck with what I know. I used Postgres over SQLite because I want the no-overselling test to run against a database with real row locking.

**Login by email with SimpleJWT.** I didn't want to write token signing myself. I'll make the custom user model before the first migration because it's hard to change after that.

**Emails are cleaned on save.** I strip and lowercase emails on `save()` so `Alice@x.com` and `alice@x.com` do not become separate accounts. Putting this in `save()` covers normal model writes in one place. `bulk_create()` and `QuerySet.update()` skip `save()`, and I have not added a database-level case-insensitive constraint.

**Admins.** An admin is a user with `is_staff`. Registration ignores that field, and admins are made with a management command. I'll write a test that sends `is_staff: true` when registering and checks the new user is not an admin.

## Booking rules

**Money is stored as whole paise, and the price is copied onto each booking.** That keeps the totals exact. JavaScript numbers are floats, so decimal amounts can come out slightly off (0.1 + 0.2 isn't 0.3), but whole numbers stay exact, so the frontend only converts to rupees for display. Copying the price means a later price change doesn't change old bookings. A decimal field would have worked too.

**Time.** The server decides whether an event has started, using its own clock and not the browser's. An event counts as started when its start time is now or earlier. Times are stored in UTC.

**Overselling.** Booking is one database update that only succeeds if enough seats are left, inside a transaction. If two people click at the same moment for the last seat, the database lets only one of them win. I rejected "read the seats, check, then save" because both requests can read the same number.

**Views and services.** Views take the request and return the response. The rules for booking, cancelling and adding seats live in separate service functions, so I can test them without HTTP.

**Bad counts.** `tickets: 0`, negative, fractional or not a number is 400, because the request itself is wrong. `tickets: 50` on a 10-seat event is 409, because it's a valid request that doesn't fit right now. Seats don't change in either case. `seats` on add-seats follows the same rule for bad numbers.

**Cancelling.** Someone else's booking returns 404, so the response doesn't confirm the booking exists. Cancelling after the event starts, or cancelling twice, is 409 and seats come back only once.

## Events

**Updating an event** doesn't change seats available. The seats field is ignored on update (the same way registration ignores `is_staff`), and seats are set when the event is created. After that they change only through booking, cancelling and add-seats. Otherwise an admin edit could push seats below what's already booked, or quietly undo bookings.

**Deleting an event with bookings** returns 409 and deletes nothing. Cancelled bookings count too, because they are still history. I'd rather keep the booking history. The cost is that a booked event can't be deleted through the API.

**Past events** don't show in the list. Booking one is 409. The Book button is disabled in the UI too, but the server checks anyway.

**Event codes** are trimmed and uppercased before saving, so `abc-1` and `ABC-1` count as the same. A duplicate is 409, and keeping an event's own code on update is fine.

**`GET /api/auth/me`** exists so the app knows who is logged in after a page reload and can show admin controls. The server still checks admin rights on every request.

## Access token lifetime

Access tokens last 8 hours because the frontend does not refresh them.
The trade-off: a stolen token stays usable for up to 8 hours, and logging
out only removes it from the browser. With more time I would use short
access tokens with refresh and revocation.
