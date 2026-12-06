# Workflow 02 — Missed-Call Text-Back

**Purpose:** When a call to the business number is missed, text the caller
back within a minute so the lead is captured instead of lost to a competitor.

## Trigger

- **Type:** Call Tracking / Missed Call event on the LC-Phone number
  (in GHL: trigger "Call Status" = `no-answer` / `busy` on the location's
  number), or an inbound call with no answer recorded in the conversation.
- **Filter:** caller is not already a contact in stage `Lost`; caller number
  is a mobile capable of receiving SMS.

## Steps

| # | Delay | Action | Content summary |
|---|-------|--------|-----------------|
| 1 | 0 min | Create/update contact + opportunity | If the caller is new, create the contact, apply tag `source:lead`, place opportunity in `New Lead`. If they already exist, keep their current stage. |
| 2 | 1 min | Send SMS | "Sorry we missed your call — this is {{ location.name }}. How can we help? Reply here and we'll get back to you right away." |
| 3 | — | Hand off | If the caller replies, Workflow 01's reply-stop logic applies: tag `engaged`, stage → `Engaged`, and a human/notification takes over. If no reply within 1 hour and the contact is a brand-new lead, Workflow 01's remaining touches (steps 3–5) continue the follow-up. |

## Stop rules

- Caller replies → workflow ends; contact is now handled as `Engaged`.
- Caller calls back and the call is answered → workflow ends (call event
  supersedes the text-back).
- Caller replies STOP or is in stage `Lost` → no SMS is sent at all
  (checked before step 2).
- Same caller misses a second call within 24 hours → do not send a duplicate
  text-back; add internal note "repeat missed call" instead.

## Fields and tags used

- **Reads:** caller phone number, contact's current pipeline stage.
- **Writes:** tag `source:lead` (new callers only), tag `engaged` on reply,
  opportunity created in `New Lead` for new callers.
- **Custom field:** `lead_source_detail` = `missed-call`.
