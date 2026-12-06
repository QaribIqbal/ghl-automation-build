# Workflow 03 — Appointment Reminders + No-Show Recovery

**Purpose:** Reduce no-shows with timed reminders, and automatically recover
the booking when someone does not show up.

## Trigger

- **Type:** Appointment Created / opportunity enters stage
  `Appointment Booked` in the Lead Pipeline.
- **Reads:** `appointment_time` custom field (or the calendar event start).

## Steps — reminder branch

| # | Timing | Action | Content summary |
|---|--------|--------|-----------------|
| 1 | On booking | Send SMS + Email (confirmation) | "You're booked for {{ appointment_time }}. Reply C to confirm or R if you need to reschedule." |
| 2 | 24 hours before | Send SMS | Reminder + reschedule link. |
| 3 | 2 hours before | Send SMS | Short reminder: "See you at {{ appointment_time }} — reply if anything changes." |
| 4 | At appointment end | Branch on appointment status | Completed → stage `Job Done / Delivered` (Workflow 04 takes over). No-show → recovery branch below. Cancelled → stage `Long-Term Nurture`, reminders end. |

## Steps — no-show recovery branch

| # | Delay | Action | Content summary |
|---|-------|--------|-----------------|
| 1 | 15 min after missed appointment | Move opportunity + tag | Stage → `Engaged`, add tag `no-show`. |
| 2 | 15 min | Send SMS | "Looks like we missed you today — no problem at all. Want to grab a new time? {{ booking_link }}" |
| 3 | 1 day | Send Email | Friendly rebook email with two suggested times + booking link. |
| 4 | 3 days | Send SMS | Final rebook nudge. If no reply → stage `Long-Term Nurture`, tag `nurture`. |
| 5 | On rebook | Move opportunity | New appointment → stage `Appointment Booked`, remove tag `no-show`, reminder branch restarts for the new time. |

## Stop rules

- Contact replies to any reminder → reminders pause and the conversation is
  flagged for a human (a reply mid-reminder usually means a reschedule
  request, which a template should not guess at).
- Appointment rescheduled → all pending reminders for the old time are
  cancelled; the branch restarts against the new `appointment_time`.
- Appointment completed or cancelled → every pending step ends.
- Contact in stage `Lost` or opted out → nothing sends.

## Fields and tags used

- **Reads:** `appointment_time`, appointment status, opportunity stage.
- **Writes:** tags `no-show`, `nurture`; stage moves `Appointment Booked` →
  `Job Done / Delivered` / `Engaged` / `Long-Term Nurture`.
