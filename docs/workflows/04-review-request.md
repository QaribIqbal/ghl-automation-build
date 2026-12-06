# Workflow 04 — Review Request After Job Done

**Purpose:** Ask for a review at the moment of peak satisfaction — right
after delivery — with one polite follow-up, and route unhappy customers to a
human before they reach a public review site.

## Trigger

- **Type:** Opportunity enters stage `Job Done / Delivered` in the Lead
  Pipeline.
- **Reads:** `job_done_date` custom field (set when the stage is entered).

## Steps

| # | Delay | Action | Content summary |
|---|-------|--------|-----------------|
| 1 | 2 hours after job done | Send SMS | "Thanks for choosing {{ location.name }}! If we did a good job, a quick Google review would mean a lot: {{ review_link }}. Anything less than great? Reply here first and we'll make it right." |
| 2 | — | Wait for reply / 2 days | Branch on the reply (see below). |
| 3 | 2 days (only if no reply and no review detected) | Send Email | One gentle follow-up with the review link. No further asks after this — review begging burns goodwill. |
| 4 | On completion | Tag + stage | Tag `review-asked`. If a review is confirmed (manual check or review widget), move opportunity to `Won` and add tag `customer`. |

## Reply branch

- **Positive reply** (contains thanks/great/yes, or a star rating ≥ 4 if a
  survey link is used) → send the review link once more with thanks, end.
- **Negative reply** → workflow ends immediately, internal notification to
  the business owner, contact flagged `needs-attention`. No review link is
  sent again. The recovery conversation is a human's job, not a template's.

## Stop rules

- Any negative reply or complaint → end + human handoff (above).
- Contact already has tag `review-asked` in the last 90 days → do not enter
  the workflow again (one ask per customer per quarter, max).
- Contact in stage `Lost`, opted out, or tag `member-active` with an open
  support issue → nothing sends.

## Fields and tags used

- **Reads:** `job_done_date`, opportunity stage.
- **Writes:** tags `review-asked`, `customer`, `needs-attention`; stage move
  `Job Done / Delivered` → `Won` when a review is confirmed.
