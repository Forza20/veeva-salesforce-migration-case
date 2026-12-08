# Migration Control Tower: design decisions

## Summary
The Migration Control Tower (https://claude.ai/artifact/93gwwcTjLuJx2n2XfcBSz7) is the page where a migration owner decides, for each VEEVA CRM Account field, how it lands in the Salesforce Contact object before the load. This grill settled six decisions: how decisions reach the build, what "ready" means, how consent is confirmed and attributed, how data issues are handled, and what the page may show once data is real. No visual was drawn.

## Terms
- **decision**: the owner's choice for one open VEEVA field (link, create, or exclude). Avoid: answer, mapping choice.
- **data issue**: a problem in the sample rows that can fail or corrupt the load, such as a duplicate NPI. Avoid: error, warning.
- **mapping complete**: every open VEEVA field has a decision. Avoid: ready.
- **load ready**: mapping complete and every data issue has a chosen handling. Avoid: done, ready to build.

## Why
Decisions currently save into the page and reach Claude Code by copying two CSVs into a case folder by hand. The headline says "ready to build the load file" as soon as all red wires are decided, even though data issues remain (one duplicate NPI, Rheumatology with no Salesforce code, W-402 with no Territory__c record, 6 zips that lost a leading zero, invalid emails). The Unknown email consent rule affects 15 of 100 rows. The artifact is public and embeds sample values.

## Locked decisions

### Decision reaches the build through stamped CSVs (Q1)
Chosen: **B**. Keep the CSV hand-over, add a version stamp and row hash to each file, and have Claude Code refuse a file that does not match the current field list.

| Option | ux | correct | risk | cost |
|---|---|---|---|---|
| A. Manual CSV only | mixed | mixed | poor | good |
| **B. CSV plus stamp and hash** | good | good | good | good |
| C. Write straight to repo or database | good | good | mixed | mixed |

Rejected: A leaves the stale or mis-pasted file failure open. C adds credentials and a backend to a public page.

### Two readiness states (Q2)
Chosen: **C**. "Mapping complete" when all decisions are made; "load ready" only after every data issue has a chosen handling.

| Option | ux | correct | risk | cost |
|---|---|---|---|---|
| A. Ready at all decisions | good | poor | poor | good |
| B. Ready only when issues handled | mixed | good | good | good |
| **C. Two states** | good | good | good | good |

Rejected: A overstates progress. B blocks an owner who only maps.

### Consent rule needs explicit, logged confirmation (Q3)
Chosen: **B**. The Unknown_vod to HasOptedOutOfEmail = TRUE rule is flagged as a compliance rule. The owner must confirm it explicitly, and the confirmation is logged with name and date.

| Option | ux | correct | risk | cost |
|---|---|---|---|---|
| A. Pre-filled default | good | mixed | poor | good |
| **B. Explicit confirm, logged** | mixed | good | good | good |
| C. No proposal, forced choice | poor | good | good | good |

Rejected: A leaves an unlogged click as the only evidence. C adds friction to a rule that is very likely correct.

### Confirmation name comes from host identity when available (Q4)
Chosen: **B**. Use the host viewer identity when available, free text as fallback, and record which source was used.

| Option | ux | correct | risk | cost |
|---|---|---|---|---|
| A. Free-text name | good | poor | poor | good |
| **B. Host identity, free-text fallback, source logged** | good | good | mixed | good |
| C. Timestamp only, sign-off elsewhere | mixed | mixed | mixed | good |

Rejected: A proves nothing. C moves the evidence out of the log. Weakest axis of B is risk: the fallback is self-declared, so the log must show the source.

### Data issues use a fixed menu per issue type (Q5)
Chosen: **A**. Each issue type has a fixed menu (fix automatically, blank, skip row, add value). Add an "escalate" entry that keeps the load blocked for an issue the menu cannot cover.

| Option | ux | correct | risk | cost |
|---|---|---|---|---|
| **A. Fixed menu per type** | good | good | good | good |
| B. Free-text instruction | mixed | poor | poor | mixed |
| C. Menu plus confirmed free-text escape | good | good | mixed | mixed |

Rejected: B makes the load unreproducible. C lets prose into the log. Weakest point of A is flexibility, covered by the escalate entry.

### Real data is masked on the page (Q6)
Chosen: **B**. For real projects the page shows only field-level profile stats and masked samples (counts, patterns, ***@domain), never row values.

| Option | ux | correct | risk | cost |
|---|---|---|---|---|
| A. Public, workshop only, never real data | good | good | mixed | good |
| **B. Stats and masked samples** | mixed | good | good | good |
| C. Private page, full samples | good | mixed | mixed | good |

Rejected: A relies on discipline. C still stores personal data in a page source that can later be shared. Weakest axis of B is ux: fewer examples to eyeball.

## Routine choices
None. All six questions were durable.

## Verified facts
- The artifact is public and embeds its sample data in the page source.
- The page has 20 VEEVA attributes: 8 match, 7 link, 5 create (12 need a decision), counted from the case data embedded in the page.
- Decisions are held in page state with a browser-only fallback.

## Risks
- Version stamp and hash only help if Claude Code actually enforces the check.
- Self-declared names (fallback in Q4) are weak audit evidence.
- The fixed menu will miss unusual issues until an escalate path is used.
- Masking reduces the owner's ability to eyeball real values.

## Deferred
None.

## Open threads
None.
