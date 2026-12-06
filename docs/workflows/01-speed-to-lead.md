# Workflow 01 — Speed-to-Lead SMS + Email Follow-Up (Reply-Stop)

**Purpose:** Contact a new lead within 60 seconds of opt-in and follow up on a
fixed cadence until they reply, book, or the sequence runs out. The moment
they reply, everything stops.

## Trigger

- **Type:** Contact Tag Added
- **Tag:** `source:lead`
- **Also requires:** contact's opportunity enters pipeline stage `New Lead`
  (see `docs/pipeline-map.md`).

## Steps

| # | Delay | Action | Content summary |
|---|-------|--------|-----------------|
| 1 | 0 min (immediate) | Send SMS | "Hi {{ contact.first_name }}, thanks for reaching out to {{ location.name }}. What can we help you with today? Reply here and we'll get right back to you." |
| 2 | 5 min | Send Email | Subject: "Thanks for getting in touch" — short intro + one clear call to action (booking link). |
| 3 | 1 hour | Send SMS | Bump: "Just floating this back up — still happy to help. Want me to send over a booking link?" |
| 4 | 1 day | Send Email | Value email: one useful tip or answer to the most common question + booking link. |
| 5 | 3 days | Send SMS | Final touch: "Last note from us — if you still need help, reply anytime and we'll pick this straight back up." |
| 6 | After step 5 | Move opportunity | Stage → `Long-Term Nurture`; add tag `nurture`. |

Each send step is preceded by a condition check (see Stop rules) — a step only
sends if none of the stop conditions are true at that moment.

## Stop rules (checked before every send)

The workflow ends immediately, with no further sends, if **any** of these
become true:

- Contact replies to any SMS or email (inbound message event) → also move
  opportunity to `Engaged`, add tag `engaged`.
- Contact books an appointment (appointment created event) → stage
  `Appointment Booked` takes over (Workflow 03).
- Contact is in pipeline stage `Lost`, or replies STOP / unsubscribes →
  GHL's built-in opt-out handling plus stage check blocks all sends.
- Contact already has tag `engaged`, `customer`, or `member-active`.

## Fields and tags used

- **Reads:** `contact.first_name`, `location.name`, opportunity stage.
- **Writes:** tags `engaged`, `nurture`; opportunity stage moves
  (`New Lead` → `Engaged` / `Long-Term Nurture`).
- **Custom field:** `lead_source_detail` (read only, for reporting).
