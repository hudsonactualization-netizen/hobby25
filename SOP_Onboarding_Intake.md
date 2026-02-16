# GrowBiz v3 – Part 02: Onboarding Intake (Working Spec)

## Goal
Capture client requirements cleanly and consistently, so the Admin can create/approve a client record and start work.

## How to implement today (fast, free)
### Option A: Google Forms
1) Create a new Google Form named: **GrowBiz Online – Client Onboarding**
2) Add questions in the exact order listed in `Onboarding_Form_Spec`.
3) For 'Industry', 'Package', and 'Mode' use dropdown/multiple-choice to enforce consistency.
4) Connect the form to a Google Sheet named **GrowBiz v3 – Intake Responses**.

### Option B: Tally / Typeform
Use `onboarding_form_schema.json` as the reference for your fields and options.

## Intake → Registry workflow (Admin)
1) Review form response for completeness.
2) If acceptable, create a new client in the Registry:
   - Generate `client_id` (CL-####)
   - Set `status = lead`
3) Send deposit instructions (KES + M-Pesa).
4) When deposit is confirmed:
   - Update `Payments` tab to `paid`
   - Set `Clients.status = active`
   - Set `Clients.onboarded_at = today`
5) Create a `Sites` record and proceed to Part 03 (Template Pack + Site Skeleton).

## Non-negotiables
- No deposit = no build
- Terms checkbox must be checked
- If assets/content are missing, client stays in `lead` until fixed
