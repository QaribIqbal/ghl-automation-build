# Workflow 05 — Membership / Course Delivery Flow

**Purpose:** Take a buyer from purchase to course completion with zero manual
work: enroll them, grant access, drip the lessons on schedule, check in on
progress, and close with a completion step and one relevant upsell. This is
the centerpiece build of this pack — every step below maps to a native
GoHighLevel workflow action, a Memberships-portal setting, or a trigger, so
it can be built inside a sub-account exactly as written.

## What needs to exist in GHL first

1. **Memberships portal:** one Membership area, one Course product inside it,
   lessons grouped into modules. Course access is granted per contact, which
   is what step 3 controls.
2. **Offer/product:** the course connected to a product + price in Payments
   (or a free lead-magnet course — the flow is identical, the trigger just
   changes from payment to form submission).
3. **Custom fields** (on the contact): `course_name`, `course_progress_pct`,
   `course_completed_date`.
4. **Tags:** `member-active`, `member-stalled`, `member-completed`.
5. **Emails:** welcome, lesson-release ×N, check-in, completion, upsell —
   built in the Email Builder and referenced by the workflow steps.

## Trigger

- **Primary:** Order Submitted / Payment Succeeded for the course product
  (Payments → product), **or** tag `course-enrolled` added (used for manual
  enrollments, comps, and migrations).
- **Filter:** contact is not in pipeline stage `Lost`; contact does not
  already have tag `member-active` for the same `course_name` (prevents
  duplicate enrollment if a payment webhook fires twice).

## Steps

### Phase 1 — Enroll and welcome (day 0)

| # | Delay | Action | Detail |
|---|-------|--------|--------|
| 1 | 0 min | Set custom fields | `course_name` = purchased course; `course_progress_pct` = 0; clear `course_completed_date`. |
| 2 | 0 min | Add tag | `member-active`. |
| 3 | 0 min | Grant course access | Memberships action: add contact to the Membership area and enroll in the course product. (Portal setting: course visibility = enrolled contacts only.) |
| 4 | 0 min | Create opportunity | Opportunity in Lead Pipeline at `Job Done / Delivered` is **not** used for members; instead create/attach an opportunity in a simple `Members` pipeline at stage `Enrolled`, so member reporting stays separate from lead reporting. |
| 5 | 5 min | Send Email — welcome | Subject: "You're in — here's how to start". Contains: portal login link, how access works (their email is their login; first login sends a magic link), lesson 1 link, expected pace ("one module a week"), and where to ask for help. |
| 6 | 5 min | Send SMS (optional, only if SMS consent) | "Welcome aboard — your course access is live. Check your email for the login link." |

### Phase 2 — Lesson drip schedule

Two supported modes; pick one per course at build time:

**Mode A — fixed cadence drip (default).** Lessons/modules unlock on a
calendar schedule from enrollment, regardless of progress. Implemented as a
sequence of wait steps in this same workflow:

| # | Timing | Action |
|---|--------|--------|
| 7 | Day 1 | Release Module 1 (portal setting or tag-gated lesson group) + Send Email "Module 1 is open" with the direct lesson link. |
| 8 | Day 8 | Release Module 2 + email. |
| 9 | Day 15 | Release Module 3 + email. |
| 10 | Day 22 | Release Module 4 (final) + email. |

**Mode B — progress-gated drip.** Each module releases only when the previous
one is marked complete in the portal. Implemented with the Memberships
"Course Progress" trigger: when `course_progress_pct` crosses the module
threshold (25 / 50 / 75), a sub-workflow grants the next module and sends the
release email. Use Mode B for courses where order matters (certifications,
cohorts); Mode A for evergreen self-paced courses.

### Phase 3 — Progress check-ins

| # | Timing | Condition | Action |
|---|--------|-----------|--------|
| 11 | Day 4 | `course_progress_pct` = 0 (hasn't started) | Send SMS nudge: "Your first lesson takes about 10 minutes — here's the link." |
| 12 | Day 10 | `course_progress_pct` < 50 | Send Email: encouragement + the exact next lesson link + one common sticking point answered. Add tag `member-stalled`. |
| 13 | Day 10 | `course_progress_pct` ≥ 50 | Send Email: progress praise + what's coming in the next module. Remove tag `member-stalled` if present. |
| 14 | Day 20 | `course_progress_pct` < 100 and tag `member-stalled` | Internal notification to the owner/coach: a human check-in beats a fourth automated nudge. Workflow continues to Phase 4 regardless. |

Progress values come from the portal's progress tracking written back to
`course_progress_pct` (via the Memberships progress trigger or a scheduled
sync — see "Honest limitations" below).

### Phase 4 — Completion + upsell

| # | Trigger | Action | Detail |
|---|---------|--------|--------|
| 15 | `course_progress_pct` = 100 (Course Completed event) | Set fields + tags | `course_completed_date` = today; remove `member-stalled`; add tag `member-completed`; keep `member-active` (access continues). |
| 16 | Same event | Move opportunity | `Members` pipeline stage → `Completed`. |
| 17 | Same event | Send Email — completion | Congratulation + certificate/portal completion link + a review/testimonial ask (links into Workflow 04's pattern, but sent from here so members are not double-asked). |
| 18 | +2 days after completion | Send Email — upsell | One relevant next step only: the advanced course, the community/coaching tier, or a done-for-you offer — whichever the business mapped to this course at build time. One email, no sequence. If the contact buys, the purchase trigger re-enters this workflow for the new course. |
| 19 | +7 days after completion | End | If no upsell purchase: move `Members` opportunity to `Alumni`. Member keeps portal access; no further automated sends. |

## Stop rules

- **Refund or chargeback event** → revoke course access (Memberships
  action), remove `member-active`, add tag `member-refunded`, end workflow,
  move the lead-pipeline opportunity to `Lost` if one exists.
- **Contact replies to any email/SMS in this flow** → automated check-ins
  pause for 7 days (a human conversation is happening); drip releases
  continue (they are content access, not marketing sends).
- **Unsubscribe / STOP** → all marketing sends end immediately; portal access
  is **not** revoked (they paid for it) — access and marketing consent are
  separate things and this flow keeps them separate.
- **Duplicate enrollment guard** → the trigger filter (same `course_name` +
  `member-active`) blocks re-entry, so a retried payment webhook can never
  restart the drip or double-send the welcome email.
- **Manual removal of tag `member-active`** by a human → workflow ends at
  the next wait step's condition check (every wait step re-checks the tag).

## Fields and tags used

- **Reads:** `course_name`, `course_progress_pct`, `course_completed_date`,
  payment status, SMS/email consent flags.
- **Writes:** all three course custom fields; tags `member-active`,
  `member-stalled`, `member-completed`, `member-refunded`; `Members`
  pipeline stages `Enrolled` → `Completed` → `Alumni`.

## Honest limitations

- GHL's native portal progress is per-lesson; writing a single
  `course_progress_pct` number back to a contact field requires the
  Memberships progress trigger/webhook or a small external sync (e.g. an n8n
  or Make scenario). This recipe names the field as the contract; the sync
  mechanism is a build-time choice, documented here rather than hidden.
- Certificate generation assumes the portal's built-in completion handling
  or a PDF generated outside GHL; the flow sends the link, it does not
  generate the certificate itself.
