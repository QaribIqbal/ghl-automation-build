# Lead Pipeline Map — GoHighLevel

One pipeline, used by every workflow in this pack. Stage names, entry rules and
exit rules are exact: build them verbatim in a sub-account and the workflows in
`docs/workflows/` will line up with the stage names they reference.

**Pipeline name:** `Lead Pipeline`

| # | Stage | Entry rule (how a contact gets here) | Exit rule (what moves them out) |
|---|-------|--------------------------------------|---------------------------------|
| 1 | New Lead | Contact created from any source (form, funnel, manual import, API) and tag `source:lead` applied. Workflow 01 fires on entry. | First reply received, call answered, or appointment booked → next stage. No activity after the full speed-to-lead sequence (5 touches / 3 days) → `Long-Term Nurture`. |
| 2 | Engaged | Contact replied to any SMS/email, answered a call, or clicked a booking link. Tag `engaged` applied, all follow-up sequences stop. | Appointment booked → `Appointment Booked`. Goes silent for 14 days after last reply → `Long-Term Nurture`. |
| 3 | Appointment Booked | Booking created on the linked calendar. Workflow 03 (reminders) fires on entry. | Appointment completed → `Job Done / Delivered`. No-show → back to `Engaged` with tag `no-show` and Workflow 03 recovery branch fires. Cancelled → `Long-Term Nurture`. |
| 4 | Job Done / Delivered | Service delivered, course completed, or invoice paid — whichever the business defines as "done". Workflow 04 (review request) fires on entry. | Review left or 30 days pass → `Won`. Refund/dispute → `Lost`. |
| 5 | Won | Customer completed the happy path (paid + reviewed, or paid + 30 days with no dispute). Tag `customer` applied. Eligible for upsell and referral campaigns. | Terminal stage for this pipeline. New purchase re-enters at `Job Done / Delivered`. |
| 6 | Long-Term Nurture | Contact exhausted a sequence without engaging, or went silent. Enters the monthly nurture cadence (1 value email/month, no SMS unless opted in). | Any reply or booking → back to `Engaged` / `Appointment Booked`. Unsubscribe or STOP → `Lost`. |
| 7 | Lost | Contact replied STOP, unsubscribed, explicitly declined, was marked invalid, or disputed/refunded. All workflows check this stage and refuse to send. | Terminal. Only a manual move by a human takes a contact out of `Lost`. |

## Global rules

- **Reply-stop is absolute.** Any inbound SMS or email reply moves the contact
  to `Engaged` (or leaves them where they are if further along) and every
  active follow-up workflow ends via its stop conditions. No workflow in this
  pack sends to a contact in `Lost`.
- **One owner field.** Every stage move also writes the opportunity's
  `status` and keeps a single opportunity per contact in this pipeline, so
  reporting never double-counts a lead.
- **Tags mirror stages.** Stage moves are driven by tags + opportunity stage
  changes together (`engaged`, `no-show`, `customer`, `member-active`), so a
  workflow can trigger on either signal.

## Custom fields the pipeline depends on

| Field key | Type | Used by |
|-----------|------|---------|
| `lead_source_detail` | Text | Reporting on where the lead came from |
| `appointment_time` | Date/time | Workflow 03 reminder offsets |
| `job_done_date` | Date | Workflow 04 review-request delay |
| `course_name` | Text | Workflow 05 (membership/course delivery) |
| `course_progress_pct` | Number | Workflow 05 progress check-ins |
| `course_completed_date` | Date | Workflow 05 completion + upsell step |
