"""Build the VEEVA to Salesforce migration workshop case.

Writes (all fictional sample data, fixed seed so every run is identical):
  data/veeva_crm_accounts.xlsx       20 columns x 100 rows, VEEVA-style HCP accounts
  data/salesforce_crm_schema.xlsx    target Contact setup in Salesforce
  facilitator/mapping_reference.csv  reference answer: Claude Code's proposed mapping
  dashboard/index.html               Migration Control Tower, data injected into template.html

Run:  python scripts/build_case.py
"""
import csv
import json
import random
import re
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
rng = random.Random(20261203)

# ---------------------------------------------------------------- VEEVA data
FIRST = ["James", "Maria", "Robert", "Linda", "Michael", "Sarah", "David", "Karen", "Daniel", "Priya",
         "Ahmed", "Emily", "Wei", "Olivia", "Carlos", "Fatima", "Thomas", "Grace", "Samuel", "Hannah",
         "Raj", "Elena", "Kevin", "Aisha", "Brian", "Sofia", "Jonathan", "Mei", "Patrick", "Nora"]
LAST = ["Anderson", "Patel", "Nguyen", "Garcia", "Johnson", "Kim", "Okafor", "Miller", "Rossi", "Chen",
        "Hughes", "Lopez", "Schmidt", "Brennan", "Haddad", "Novak", "Fischer", "Reyes", "Walsh", "Sato",
        "Bennett", "Ibrahim", "Larsen", "Murphy", "Choi", "Delgado", "Foster", "Kowalski", "Mendes", "Tanaka"]
CREDENTIALS = ["MD"] * 6 + ["DO"] * 2 + ["NP", "PA", "PharmD"]
SPECIALTIES = ["Cardiology", "Oncology", "Internal Medicine", "Endocrinology",
               "Neurology", "Family Medicine", "Pulmonology"]
# (city, state, zip, territory)
PLACES = [("Boston", "MA", "02115", "NE-101"), ("Providence", "RI", "02903", "NE-101"),
          ("Hartford", "CT", "06103", "NE-101"), ("New York", "NY", "10016", "NE-102"),
          ("Philadelphia", "PA", "19104", "NE-102"), ("Atlanta", "GA", "30308", "SE-201"),
          ("Miami", "FL", "33136", "SE-201"), ("Charlotte", "NC", "28204", "SE-202"),
          ("Nashville", "TN", "37203", "SE-202"), ("Chicago", "IL", "60611", "MW-301"),
          ("Minneapolis", "MN", "55455", "MW-301"), ("Columbus", "OH", "43210", "MW-301"),
          ("Denver", "CO", "80045", "W-401"), ("Phoenix", "AZ", "85006", "W-401"),
          ("Seattle", "WA", "98104", "W-402"), ("San Diego", "CA", "92103", "W-402")]
STREETS = ["Maple Ave", "Medical Center Dr", "Washington St", "Park Blvd", "Hospital Way",
           "Oak Street", "Lakeview Rd", "Elm Court", "University Ave", "Harbor Rd"]
CHANNELS = ["Face to Face", "Remote", "Email", "Phone"]

COLUMNS = ["Account_ID_vod", "First_Name_vod__c", "Last_Name_vod__c", "Credentials_vod__c",
           "Specialty_1_vod__c", "NPI_vod__c", "Primary_Email_vod__c", "Office_Phone_vod__c",
           "Primary_Address_Line_1_vod__c", "Primary_City_vod__c", "Primary_State_vod__c",
           "Primary_Zip_vod__c", "Territory_vod__c", "Do_Not_Call_vod__c", "Email_Opt_In_vod__c",
           "Last_Call_Date_vod__c", "Call_Frequency_vod__c", "Sample_Eligible_vod__c",
           "KOL_Tier_vod__c", "Preferred_Channel_vod__c"]
assert len(COLUMNS) == 20


def account_id():
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz0123456789"
    return "001V0000" + "".join(rng.choice(chars) for _ in range(10))


def phone(fmt):
    a, b = rng.randint(200, 989), rng.randint(1000, 9999)
    return [f"({a}) 555-{b}", f"{a}-555-{b}", f"+1 {a} 555 {b}"][fmt]


rows = []
used_npi = set()
for i in range(100):
    fn, ln = rng.choice(FIRST), rng.choice(LAST)
    city, state, zipc, terr = rng.choice(PLACES)
    npi = str(rng.randint(1000000000, 1999999999))
    while npi in used_npi:
        npi = str(rng.randint(1000000000, 1999999999))
    used_npi.add(npi)
    month, day = rng.randint(1, 11), rng.randint(1, 28)
    rows.append({
        "Account_ID_vod": account_id(),
        "First_Name_vod__c": fn,
        "Last_Name_vod__c": ln,
        "Credentials_vod__c": rng.choice(CREDENTIALS),
        "Specialty_1_vod__c": rng.choice(SPECIALTIES),
        "NPI_vod__c": npi,
        "Primary_Email_vod__c": f"{fn.lower()}.{ln.lower()}@{city.lower().replace(' ', '')}-clinic.example",
        "Office_Phone_vod__c": phone(rng.randint(0, 2)),
        "Primary_Address_Line_1_vod__c": f"{rng.randint(10, 9800)} {rng.choice(STREETS)}",
        "Primary_City_vod__c": city,
        "Primary_State_vod__c": state,
        "Primary_Zip_vod__c": zipc,
        "Territory_vod__c": terr,
        "Do_Not_Call_vod__c": "Yes_vod" if rng.random() < 0.12 else "No_vod",
        "Email_Opt_In_vod__c": rng.choices(["Opted_In_vod", "Opted_Out_vod", "Unknown_vod"], [70, 15, 15])[0],
        "Last_Call_Date_vod__c": f"{month:02d}/{day:02d}/2026",
        "Call_Frequency_vod__c": rng.choice([0, 2, 4, 4, 6, 6, 8, 12]),
        "Sample_Eligible_vod__c": rng.random() < 0.65,
        "KOL_Tier_vod__c": rng.choices(["", "Tier 1", "Tier 2", "Tier 3"], [72, 6, 10, 12])[0],
        "Preferred_Channel_vod__c": rng.choice(CHANNELS),
    })

# Deliberate data quality issues, the kind a real export carries
idx = rng.sample(range(100), 40)
for k in idx[0:5]:
    rows[k]["Specialty_1_vod__c"] = "Rheumatology"          # no Salesforce code
for k in idx[5:13]:
    rows[k]["Primary_Email_vod__c"] = ""                    # missing email
for k, bad in zip(idx[13:17], ["n/a", "unknown", "s.walsh@", "dr.chen hospital.example"]):
    rows[k]["Primary_Email_vod__c"] = bad                   # invalid email
for k in idx[17:29]:
    rows[k]["Last_Call_Date_vod__c"] = ""                   # never called
rows[idx[29]]["NPI_vod__c"] = rows[idx[30]]["NPI_vod__c"]   # duplicate NPI
for k in idx[31:37]:                                        # Excel dropped leading zero
    rows[k]["Primary_City_vod__c"], rows[k]["Primary_State_vod__c"], _, rows[k]["Territory_vod__c"] = \
        ("Boston", "MA", "", "NE-101")
    rows[k]["Primary_Zip_vod__c"] = 2115
rows[idx[37]]["Primary_Address_Line_1_vod__c"] = ""

# ---------------------------------------------------------------- Salesforce setup
US_STATES = "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split()
SPEC_CODES = {"Cardiology": "CARD", "Oncology": "ONC", "Internal Medicine": "IM", "Endocrinology": "ENDO",
              "Neurology": "NEURO", "Family Medicine": "FM", "Pulmonology": "PULM", "Dermatology": "DERM"}
SF_TERRITORIES = [("US-NE-101", "New England"), ("US-NE-102", "New York & Pennsylvania"),
                  ("US-SE-201", "Georgia & Florida"), ("US-SE-202", "Carolinas & Tennessee"),
                  ("US-MW-301", "Midwest"), ("US-W-401", "Mountain West")]  # W-402 not set up yet

# (API name, label, type, length, required, picklist values / reference, description)
SF_FIELDS = [
    ("Id", "Contact ID", "ID", 18, "System", "", "Salesforce record ID, set by the platform"),
    ("Salutation", "Salutation", "Picklist", "", "No", "Dr.; Mr.; Ms.; Mx.", "Form of address"),
    ("FirstName", "First Name", "Text", 40, "No", "", "Given name"),
    ("LastName", "Last Name", "Text", 80, "Yes", "", "Family name"),
    ("Title", "Title", "Text", 128, "No", "", "Professional title or degree, e.g. MD"),
    ("Medical_Specialty__c", "Medical Specialty", "Picklist (restricted)", "", "No",
     "; ".join(f"{c} = {n}" for n, c in SPEC_CODES.items()), "Primary specialty as a code, see sheet Picklist values"),
    ("NPI_Number__c", "NPI Number", "Text (unique)", 10, "No", "", "US National Provider Identifier, must be unique"),
    ("Email", "Email", "Email", 80, "No", "", "Must be a valid email address"),
    ("Phone", "Business Phone", "Phone", 40, "No", "", "Main office phone"),
    ("MobilePhone", "Mobile", "Phone", 40, "No", "", "Mobile phone"),
    ("MailingStreet", "Mailing Street", "Text Area", 255, "No", "", "Street part of the mailing address"),
    ("MailingCity", "Mailing City", "Text", 40, "No", "", "City"),
    ("MailingStateCode", "Mailing State Code", "Picklist", "", "No", "2-letter US state codes", "State and country picklists are enabled"),
    ("MailingPostalCode", "Mailing Zip/Postal Code", "Text", 20, "No", "", "5-digit US zip, stored as text"),
    ("MailingCountryCode", "Mailing Country Code", "Picklist", "", "No", "US", "Defaults to US"),
    ("Sales_Territory__c", "Sales Territory", "Lookup(Territory__c)", "", "No", "Territory__c.Name, see sheet Territory records", "Territory the HCP belongs to"),
    ("DoNotCall", "Do Not Call", "Checkbox", "", "No", "TRUE / FALSE", "TRUE blocks phone contact"),
    ("HasOptedOutOfEmail", "Email Opt Out", "Checkbox", "", "No", "TRUE / FALSE", "TRUE means the HCP must NOT receive email"),
    ("Last_Interaction_Date__c", "Last Interaction Date", "Date", "", "No", "", "ISO date YYYY-MM-DD"),
    ("Birthdate", "Birthdate", "Date", "", "No", "", "Not used for HCPs"),
    ("LeadSource", "Lead Source", "Picklist", "", "No", "Web; Event; Referral; Data Import", "How the contact was acquired"),
    ("Department", "Department", "Text", 80, "No", "", "Hospital department"),
    ("AccountId", "Account Name", "Lookup(Account)", "", "No", "", "Hospital or practice the HCP works at"),
    ("OwnerId", "Contact Owner", "Lookup(User)", "", "Yes", "", "Sales rep who owns the contact"),
]

# Full definitions: the Description column in the Salesforce sheet and the dashboard hover cards
SF_DEF = {
    "Id": "Unique 18-character Salesforce record ID. Set by the platform on insert, so it cannot be loaded.",
    "Salutation": "Form of address shown before the name, for example Dr.",
    "FirstName": "Given name of the contact.",
    "LastName": "Family name of the contact. Required: a record without it is rejected.",
    "Title": "Job title or professional degree of the contact. Free text, for example MD or Head of Cardiology.",
    "Medical_Specialty__c": "Primary medical specialty as a short code from a restricted picklist. A value outside the list is rejected.",
    "NPI_Number__c": "US National Provider Identifier, 10 digits. Unique: a second record with the same value is rejected.",
    "Email": "Email address of the contact. Must be a valid address, or the record is rejected.",
    "Phone": "Main business phone of the contact.",
    "MobilePhone": "Personal mobile number of the contact.",
    "MailingStreet": "Street lines of the mailing address. Part of the compound Mailing Address field.",
    "MailingCity": "City of the mailing address.",
    "MailingStateCode": "State of the mailing address as a 2-letter code from the state picklist. State and country picklists are on.",
    "MailingPostalCode": "Zip or postal code of the mailing address, stored as text so leading zeros stay.",
    "MailingCountryCode": "Country of the mailing address as an ISO code. Defaults to US.",
    "Sales_Territory__c": "Lookup to the Territory__c record that owns the contact. Loaded by matching Territory__c.Name, for example US-NE-101.",
    "DoNotCall": "Checkbox. TRUE means the contact must not be called.",
    "HasOptedOutOfEmail": "Checkbox. TRUE means the contact must not receive email. It is an opt-out flag, the opposite of an opt-in.",
    "Last_Interaction_Date__c": "Date of the last logged interaction with the contact, as an ISO date YYYY-MM-DD.",
    "Birthdate": "Date of birth. Not used for healthcare professionals.",
    "LeadSource": "How the contact was acquired.",
    "Department": "Department of the contact within the hospital or practice.",
    "AccountId": "Lookup to the Account (hospital or practice) the contact works for.",
    "OwnerId": "User who owns the contact, normally the sales rep. Required; defaults to the user who runs the load.",
}
SF_FIELDS = [f[:6] + (SF_DEF[f[0]],) for f in SF_FIELDS]

VEEVA_DEF = {
    "Account_ID_vod": "Unique 18-character record ID of the HCP account in VEEVA CRM. Set by the system and never changes.",
    "First_Name_vod__c": "Given name of the healthcare professional, as registered by the rep or the master data feed.",
    "Last_Name_vod__c": "Family name of the healthcare professional. Required on every VEEVA person account.",
    "Credentials_vod__c": "Professional degree of the HCP: MD (Doctor of Medicine), DO (Doctor of Osteopathy), NP (Nurse Practitioner), PA (Physician Assistant) or PharmD.",
    "Specialty_1_vod__c": "Primary medical specialty of the HCP, stored as the full specialty name from the VEEVA picklist.",
    "NPI_vod__c": "US National Provider Identifier: a 10-digit number issued by CMS that uniquely identifies a healthcare provider.",
    "Primary_Email_vod__c": "Main email address used for approved email to the HCP.",
    "Office_Phone_vod__c": "Main phone number of the HCP's practice or office. Free format.",
    "Primary_Address_Line_1_vod__c": "Street and number of the HCP's primary address.",
    "Primary_City_vod__c": "City of the HCP's primary address.",
    "Primary_State_vod__c": "2-letter US state code of the primary address.",
    "Primary_Zip_vod__c": "5-digit US zip code of the primary address. Text in VEEVA, but Excel may turn it into a number and drop the leading zero.",
    "Territory_vod__c": "Code of the sales territory that owns the HCP, as region-number, for example NE-101. Drives rep alignment.",
    "Do_Not_Call_vod__c": "Picklist. Yes_vod means reps must not contact the HCP by phone.",
    "Email_Opt_In_vod__c": "Email consent status. Only Opted_In_vod allows email; Unknown_vod means no recorded consent.",
    "Last_Call_Date_vod__c": "Date of the most recent submitted call (rep interaction) with the HCP. Exported as text MM/DD/YYYY.",
    "Call_Frequency_vod__c": "Planned number of calls per quarter from the call plan. 0 means the HCP is not targeted.",
    "Sample_Eligible_vod__c": "TRUE if the HCP may receive product samples, based on licence checks.",
    "KOL_Tier_vod__c": "Key opinion leader tier. Tier 1 is the most influential; blank means the HCP is not a KOL.",
    "Preferred_Channel_vod__c": "Channel the HCP prefers for contact.",
}
VEEVA_VALUES = {
    "Credentials_vod__c": "MD; DO; NP; PA; PharmD",
    "Specialty_1_vod__c": "Cardiology; Oncology; Internal Medicine; Endocrinology; Neurology; Family Medicine; Pulmonology; Rheumatology",
    "Do_Not_Call_vod__c": "Yes_vod; No_vod",
    "Email_Opt_In_vod__c": "Opted_In_vod; Opted_Out_vod; Unknown_vod",
    "Sample_Eligible_vod__c": "TRUE; FALSE",
    "KOL_Tier_vod__c": "Tier 1; Tier 2; Tier 3; blank",
    "Preferred_Channel_vod__c": "Face to Face; Remote; Email; Phone",
}

# ---------------------------------------------------------------- proposed mapping (reference answer)
# status: match = same meaning and compatible type, migrate as is
#         link  = target exists but the name, type or values differ: owner confirms the link and rule
#         create = no target field: owner approves a new field in Salesforce
MAP = [
    ("Account_ID_vod", "VEEVA Account ID", "Text 18", "create", "Legacy_Veeva_ID__c", 0,
     "No field in Salesforce keeps the source ID.",
     "Create Text(18), External ID, Unique. Needed to trace, re-run and reconcile the load.",
     {"label": "Legacy VEEVA ID", "type": "Text", "length": 18, "extra": "External ID, Unique"}),
    ("First_Name_vod__c", "First Name", "Text 40", "match", "FirstName", 98,
     "Same meaning and length.", "Copy as is.", None),
    ("Last_Name_vod__c", "Last Name", "Text 80", "match", "LastName", 98,
     "Same meaning and length. Required in Salesforce: 0 blanks found.", "Copy as is.", None),
    ("Credentials_vod__c", "Credentials", "Picklist", "link", "Title", 72,
     "Different name. Salesforce keeps the degree in the free-text Title field.",
     "Copy the value (MD, DO, NP, PA, PharmD). Optional: set Salutation = Dr. for MD and DO.", None),
    ("Specialty_1_vod__c", "Specialty", "Picklist", "link", "Medical_Specialty__c", 85,
     "Same meaning, but Salesforce stores codes, not names.",
     "Map names to codes (Cardiology = CARD ...). Rheumatology has no code: add RHEUM to the picklist or load blank.", None),
    ("NPI_vod__c", "NPI", "Text 10", "match", "NPI_Number__c", 95,
     "Same identifier and length.", "Copy as is. Resolve the duplicate NPI first: the target field is unique.", None),
    ("Primary_Email_vod__c", "Email", "Email", "match", "Email", 96,
     "Same meaning and type.", "Copy as is. Invalid addresses fail the Email type: blank them and log them.", None),
    ("Office_Phone_vod__c", "Office Phone", "Phone", "match", "Phone", 90,
     "Office phone is the business phone.", "Copy as is. Optional: normalise to (999) 555-0100.", None),
    ("Primary_Address_Line_1_vod__c", "Address Line 1", "Text 100", "link", "MailingStreet", 80,
     "Different name. Salesforce Mailing Street is part of a compound address field.",
     "Copy into MailingStreet. Set MailingCountryCode = US.", None),
    ("Primary_City_vod__c", "City", "Text 40", "match", "MailingCity", 94,
     "Same meaning and length.", "Copy as is.", None),
    ("Primary_State_vod__c", "State", "Text 2", "match", "MailingStateCode", 93,
     "Same 2-letter codes, all valid in the state picklist.", "Copy as is.", None),
    ("Primary_Zip_vod__c", "Zip", "Text 5", "match", "MailingPostalCode", 92,
     "Same meaning. Some values lost the leading zero in Excel.", "Pad to 5 digits with leading zeros.", None),
    ("Territory_vod__c", "Territory", "Text 20", "link", "Sales_Territory__c", 78,
     "Salesforce uses a lookup to Territory__c records named with a US- prefix.",
     "Look up Territory__c by 'US-' + value. W-402 has no record yet: create it before the load.", None),
    ("Do_Not_Call_vod__c", "Do Not Call", "Picklist", "link", "DoNotCall", 88,
     "Same meaning, picklist in VEEVA, checkbox in Salesforce.", "Yes_vod = TRUE, No_vod = FALSE.", None),
    ("Email_Opt_In_vod__c", "Email Opt-In", "Picklist", "link", "HasOptedOutOfEmail", 70,
     "Opposite logic: VEEVA stores opt-in, Salesforce stores opt-out.",
     "Opted_In_vod = FALSE, Opted_Out_vod = TRUE, Unknown_vod = TRUE (no consent, no email).", None),
    ("Last_Call_Date_vod__c", "Last Call Date", "Date (text MM/DD/YYYY)", "link", "Last_Interaction_Date__c", 82,
     "Same meaning, different name and date format.", "Convert MM/DD/YYYY to YYYY-MM-DD. Blank stays blank.", None),
    ("Call_Frequency_vod__c", "Call Frequency", "Number", "create", "Planned_Call_Frequency__c", 0,
     "No field for planned calls per quarter.", "Create Number(2,0).",
     {"label": "Planned Call Frequency", "type": "Number", "length": "2,0", "extra": "Calls per quarter"}),
    ("Sample_Eligible_vod__c", "Sample Eligible", "Checkbox", "create", "Sample_Eligible__c", 0,
     "No field for sample eligibility.", "Create Checkbox, default FALSE.",
     {"label": "Sample Eligible", "type": "Checkbox", "length": "", "extra": "Default FALSE"}),
    ("KOL_Tier_vod__c", "KOL Tier", "Picklist", "create", "KOL_Tier__c", 0,
     "No field for key opinion leader tier.", "Create Picklist: Tier 1; Tier 2; Tier 3. Blank = not a KOL.",
     {"label": "KOL Tier", "type": "Picklist", "length": "", "extra": "Tier 1; Tier 2; Tier 3"}),
    ("Preferred_Channel_vod__c", "Preferred Channel", "Picklist", "create", "Preferred_Channel__c", 0,
     "No field for the preferred contact channel.", "Create Picklist: Face to Face; Remote; Email; Phone.",
     {"label": "Preferred Channel", "type": "Picklist", "length": "", "extra": "Face to Face; Remote; Email; Phone"}),
]
assert [m[0] for m in MAP] == COLUMNS


# ---------------------------------------------------------------- profile
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def profile(col):
    vals = [r[col] for r in rows]
    filled = [v for v in vals if v not in ("", None)]
    issues = []
    if col == "Primary_Email_vod__c":
        bad = [v for v in filled if not EMAIL_RE.match(str(v))]
        issues.append(f"{len(bad)} invalid addresses ({', '.join(bad)})")
    if col == "Specialty_1_vod__c":
        n = sum(1 for v in filled if v not in SPEC_CODES)
        issues.append(f"{n} rows say Rheumatology, which has no Salesforce code")
    if col == "NPI_vod__c":
        d = [k for k, c in Counter(filled).items() if c > 1]
        issues.append(f"{len(d)} duplicate NPI ({', '.join(d)}) breaks the unique target field")
    if col == "Primary_Zip_vod__c":
        n = sum(1 for v in filled if len(str(v)) < 5)
        issues.append(f"{n} zips lost a leading zero (2115 instead of 02115)")
    if col == "Territory_vod__c":
        known = {t[0][3:] for t in SF_TERRITORIES}
        n = sum(1 for v in filled if v not in known)
        issues.append(f"{n} rows in W-402, which has no Territory__c record yet")
    if col == "Email_Opt_In_vod__c":
        n = sum(1 for v in filled if v == "Unknown_vod")
        issues.append(f"{n} rows have Unknown consent")
    blanks = 100 - len(filled)
    if blanks and col not in ("KOL_Tier_vod__c",):
        issues.append(f"{blanks} blank")
    top = Counter(str(v) for v in filled).most_common(4)
    return {"fill": len(filled), "distinct": len(set(map(str, filled))),
            "maxlen": max((len(str(v)) for v in filled), default=0),
            "samples": [f"{v} ({c})" if c > 1 else v for v, c in top],
            "issues": [x for x in issues if not x.startswith("0 ")]}


# ---------------------------------------------------------------- write Excel
HEAD = Font(bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="2E6F8E")


def style(ws, widths):
    for c in ws[1]:
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(vertical="center")
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


(ROOT / "data").mkdir(exist_ok=True)
wb = Workbook()
ws = wb.active
ws.title = "Account_HCP"
ws.append(COLUMNS)
for r in rows:
    ws.append([r[c] for c in COLUMNS])
style(ws, [max(14, len(c) + 2) for c in COLUMNS])
wb.save(ROOT / "data" / "veeva_crm_accounts.xlsx")

wb = Workbook()
ws = wb.active
ws.title = "Contact fields"
ws.append(["Object", "API Name", "Field Label", "Data Type", "Length", "Required",
           "Picklist Values / Reference", "Description"])
for f in SF_FIELDS:
    ws.append(["Contact", *f])
style(ws, [10, 26, 24, 22, 8, 10, 48, 48])
ws2 = wb.create_sheet("Picklist values")
ws2.append(["Field", "Value (API)", "Label"])
for n, c in SPEC_CODES.items():
    ws2.append(["Medical_Specialty__c", c, n])
for s in ["Dr.", "Mr.", "Ms.", "Mx."]:
    ws2.append(["Salutation", s, s])
for s in US_STATES:
    ws2.append(["MailingStateCode", s, s])
style(ws2, [24, 14, 22])
ws3 = wb.create_sheet("Territory records")
ws3.append(["Object", "Name", "Description", "Active"])
for n, d in SF_TERRITORIES:
    ws3.append(["Territory__c", n, d, True])
style(ws3, [14, 14, 30, 8])
wb.save(ROOT / "data" / "salesforce_crm_schema.xlsx")

# ---------------------------------------------------------------- reference mapping + dashboard
(ROOT / "facilitator").mkdir(exist_ok=True)
with open(ROOT / "facilitator" / "mapping_reference.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["veeva_field", "veeva_type", "status", "salesforce_field", "confidence", "rationale", "rule"])
    for m in MAP:
        w.writerow([m[0], m[2], m[3], m[4], m[5] or "", m[6], m[7]])

case = {
    "attrs": [{"v": m[0], "label": m[1], "vtype": m[2], "status": m[3], "target": m[4], "conf": m[5],
               "why": m[6], "rule": m[7], "spec": m[8], "def": VEEVA_DEF[m[0]],
               "values": VEEVA_VALUES.get(m[0], ""), **profile(m[0])} for m in MAP],
    "sf": [{"api": f[0], "label": f[1], "type": f[2], "len": f[3], "req": f[4], "values": f[5], "def": f[6]}
           for f in SF_FIELDS],
    "rows": len(rows),
}
tpl = (ROOT / "dashboard" / "template.html").read_text(encoding="utf-8")
blob = json.dumps(case, ensure_ascii=False).replace("<", "\\u003c")
(ROOT / "dashboard" / "index.html").write_text(tpl.replace("__CASE__", blob), encoding="utf-8")

c = Counter(m[3] for m in MAP)
print(f"VEEVA: {len(COLUMNS)} columns x {len(rows)} rows | Salesforce: {len(SF_FIELDS)} fields | "
      f"match {c['match']}, link {c['link']}, create {c['create']}")
for a in case["attrs"]:
    if a["issues"]:
        print(" ", a["v"], "|", "; ".join(a["issues"]))
