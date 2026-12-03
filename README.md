# VEEVA to Salesforce: a CRM migration case with Claude Code

A workshop case. Participants use Claude Code to move healthcare professional (HCP) account data from a VEEVA CRM export to a Salesforce Contact setup. The fields in the two systems have different names, types and values. Claude Code profiles the data, proposes a mapping, and the data migration owner decides every open item in the **Migration Control Tower**.

All data is fictional sample data. The field names follow VEEVA and Salesforce naming conventions. They do not describe any real organisation's setup.

## What is in the case

| File | What it is |
|---|---|
| `data/veeva_crm_accounts.xlsx` | The source: VEEVA CRM export, sheet `Account_HCP`, 20 columns, 100 rows |
| `data/salesforce_crm_schema.xlsx` | The target: Salesforce Contact fields (24), picklist values, territory records |
| Migration Control Tower | The owner's dashboard (published page): https://claude.ai/artifact/93gwwcTjLuJx2n2XfcBSz7 |
| `dashboard/template.html` | Source of the dashboard; `dashboard/index.html` is the built page |
| `facilitator/mapping_reference.csv` | The reference answer: proposed status, target field and rule per attribute |
| `facilitator/FACILITATOR.md` | Answer key, data traps and timing for the workshop leader |
| `scripts/build_case.py` | Rebuilds every file above from one fixed seed |

## The mapping at a glance

| Status | Count | Meaning | Owner action |
|---|---|---|---|
| Match | 8 | Same meaning and compatible type, only the name differs | None; confirm if you want |
| Link | 7 | A Salesforce field exists, but the name, type or values differ | Confirm the target field and the transformation rule |
| Create | 5 | No Salesforce field exists | Approve a new custom field, or exclude the data |

## Workshop flow (about 60 minutes)

Open Claude Code in this folder. Then run the steps in order. Each step has a prompt to paste.

**Step 1. Profile the source (10 min)**

```
Read data/veeva_crm_accounts.xlsx. For each of the 20 columns give the data type, fill rate, distinct values and any data quality problems.
```

**Step 2. Compare with the target (15 min)**

```
Read data/salesforce_crm_schema.xlsx, all three sheets. For each VEEVA column propose a Salesforce field. Mark it match, link or create. Give a confidence score, the reason and the transformation rule. Compare by meaning, type and values, not only by name. Save it as mapping_proposal.csv.
```

Compare the result with the Control Tower. Where does Claude Code agree, and where not?

**Step 3. Decide as the migration owner (15 min)**

Open the Migration Control Tower (dark theme by default; switch to Light in the top bar). Hover any VEEVA or Salesforce field to read its definition, then check the quality checks in the panel. Click each red wire and make a decision: link, create or exclude. Edit the rule where you disagree. When all 12 are decided, download or copy `decision_log.csv` and `field_spec.csv` into this folder.

**Step 4. Build the load (20 min)**

```
Read decision_log.csv and field_spec.csv in this folder. Build the final field mapping. Write scripts/transform.py that turns data/veeva_crm_accounts.xlsx into salesforce_contact_load.csv, applying each rule. List every row that would fail the load, and why.
```

## Rebuild the files

```
pip install openpyxl
python scripts/build_case.py
```

The seed is fixed, so every run gives the same data. Republish `dashboard/index.html` to the artifact after a rebuild.

## About saving decisions in the Control Tower

- The owner of the page saves decisions to the page. Everyone who opens it sees them.
- A viewer with view access saves decisions in their own browser only. Each participant can then practise without changing the shared page.
- To start a workshop clean, republish `dashboard/index.html`.
