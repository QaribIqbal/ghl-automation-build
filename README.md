# GoHighLevel Automation Build Pack

Pipelines, workflows, and a complete membership/course delivery flow for
GoHighLevel — documented as buildable recipes, mirrored in a machine-readable
schema, with a small API script that creates the pipeline the workflows
depend on.

> **Honest framing:** this is a self-built demo build, created as a portfolio
> proof piece. It is not client work, and no client or business is running it
> in production. Everything below is written so a reviewer can rebuild it in
> their own sub-account and judge the build quality directly.

## The problem this pack solves

Most small businesses using GoHighLevel have the tool but not the system:
leads sit unanswered for hours, missed calls go nowhere, appointments get
forgotten, nobody asks for reviews, and course creators sell a membership and
then hand-deliver access over email. This pack is the five workflows that fix
that, built around one pipeline so every automation agrees on where a contact
is and when to stop talking to them.

## What's in the pack

| File | Contents |
|------|----------|
| `docs/pipeline-map.md` | The Lead Pipeline: 7 stages from New Lead to Won/Lost, with entry and exit rules per stage, plus the Members pipeline used by the course flow. |
| `docs/workflows/01-speed-to-lead.md` | Speed-to-lead SMS + email sequence (first touch in under a minute) with absolute reply-stop rules. |
| `docs/workflows/02-missed-call-text-back.md` | Missed-call text-back that captures the caller as a lead instead of losing them. |
| `docs/workflows/03-appointment-reminder-no-show.md` | Timed reminders plus an automatic no-show recovery branch. |
| `docs/workflows/04-review-request.md` | Post-delivery review ask with a negative-reply handoff to a human. |
| `docs/workflows/05-membership-course-delivery.md` | **Centerpiece:** purchase → welcome → course access grant → lesson drip → progress check-ins → completion → upsell. |
| `workflows.json` | Machine-readable mirror of all five workflows: triggers, actions, stop conditions, fields and tags. Docs and JSON are kept in sync — the API script reads this file. |
| `scripts/create_pipeline.py` | Python helper (stdlib only) that creates the custom fields and pipelines in a sub-account via the GHL v2 API, with a dry-run mode. |

## How the membership/course flow works end to end

1. **Purchase or enroll.** A successful payment for the course product (or a
   manual `course-enrolled` tag) triggers the flow. A guard on the trigger
   stops a duplicate payment webhook from enrolling anyone twice.
2. **Access is granted, not emailed.** The flow sets the course custom fields,
   tags the contact `member-active`, and grants Memberships-portal access to
   the course — the portal itself handles login, so there is no password to
   send or lose.
3. **Welcome.** One email with the login link, lesson 1, the expected pace,
   and the support route; an SMS pointer if the contact consented to SMS.
4. **Lessons drip.** Either on a fixed weekly cadence, or progress-gated —
   each module unlocks when the previous one's progress threshold is crossed.
   The recipe documents both modes and when to use each.
5. **Progress check-ins.** Day 4 / 10 / 20 checks read `course_progress_pct`:
   a nudge if they never started, help if they're stalled, praise if they're
   moving — and at day 20 a stalled member gets a human, not a fourth robot.
6. **Completion + upsell.** At 100% the flow stamps the completion date, sends
   the completion/certificate email with a testimonial ask, and two days
   later sends exactly one relevant upsell email. No sequence, no nagging.
7. **Edge cases are handled, not ignored.** Refund → access revoked and the
   flow ends. Unsubscribe → marketing stops but paid portal access stays
   (consent and access are separate). A reply → automated check-ins pause
   while a human talks to them.

Full step-by-step build: `docs/workflows/05-membership-course-delivery.md`.

## Stack

- **GoHighLevel** — workflows, pipelines, Memberships portal, LC-Phone SMS,
  email builder, Payments.
- **Python 3 (standard library only)** — the API helper script; no
  dependencies to install.
- **JSON** — `workflows.json` as the single source the script reads.

## Run the script (dry-run)

No token needed — dry-run is the default when no credentials are set, and it
makes no network calls:

```bash
cd scripts
python3 create_pipeline.py
```

It prints every custom field and every pipeline stage it would create,
straight from `workflows.json`. To run it for real against a sub-account,
copy `.env.example` to `.env`, add a Private Integration token and location
ID, and run the same command (or `--live` to be explicit).

## What is real vs documented-only

- **Real:** the pipeline definitions, the field/tag contracts, and the API
  script — run it in dry-run and it prints exactly what it would create; run
  it live and it creates the fields and pipelines via the official API.
- **Documented build recipes:** the five workflows. GHL workflows are built
  in the visual workflow builder, so each recipe is written to be followed
  step by step in the builder — trigger, every step, every stop rule, every
  field and tag named. Nothing about them is hand-waved, but they are
  recipes, not exported workflow files.
- **Named limitations:** course-progress write-back and certificate
  generation need a small sync or an outside step; the course recipe says so
  openly instead of pretending otherwise.

## About

Built by Qarib Iqbal (n8n / Make automation, Vapi & Retell voice agents,
GoHighLevel builds) as a portfolio proof project — a demo build, not client
work.
