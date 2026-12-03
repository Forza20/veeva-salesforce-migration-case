# Facilitator notes

Keep this folder away from participants until after Step 2. The full proposal per attribute is in `mapping_reference.csv`.

## Answer key

| VEEVA field | Status | Salesforce field | Why it is not a simple copy |
|---|---|---|---|
| Account_ID_vod | Create | Legacy_Veeva_ID__c | No place for the source ID. Needed as External ID to re-run and reconcile |
| First_Name_vod__c | Match | FirstName | |
| Last_Name_vod__c | Match | LastName | Required in Salesforce |
| Credentials_vod__c | Link | Title | Names share no words: needs meaning, not string matching |
| Specialty_1_vod__c | Link | Medical_Specialty__c | Names in VEEVA, codes in Salesforce |
| NPI_vod__c | Match | NPI_Number__c | Target is unique |
| Primary_Email_vod__c | Match | Email | Email type rejects invalid values |
| Office_Phone_vod__c | Match | Phone | |
| Primary_Address_Line_1_vod__c | Link | MailingStreet | Part of a compound address |
| Primary_City_vod__c | Match | MailingCity | |
| Primary_State_vod__c | Match | MailingStateCode | |
| Primary_Zip_vod__c | Match | MailingPostalCode | Leading zeros |
| Territory_vod__c | Link | Sales_Territory__c | Lookup by name with a US- prefix |
| Do_Not_Call_vod__c | Link | DoNotCall | Picklist to checkbox |
| Email_Opt_In_vod__c | Link | HasOptedOutOfEmail | Opposite logic: opt-in becomes opt-out |
| Last_Call_Date_vod__c | Link | Last_Interaction_Date__c | MM/DD/YYYY to ISO |
| Call_Frequency_vod__c | Create | Planned_Call_Frequency__c | |
| Sample_Eligible_vod__c | Create | Sample_Eligible__c | |
| KOL_Tier_vod__c | Create | KOL_Tier__c | Mostly blank on purpose: blank means not a KOL |
| Preferred_Channel_vod__c | Create | Preferred_Channel__c | |

## Data traps built into the 100 rows

A "match" does not mean clean data. Check whether participants find these:

- 5 rows with specialty Rheumatology, which has no Salesforce code.
- 1 duplicate NPI. The target field is unique, so one row fails.
- 8 blank and 4 invalid email addresses.
- 6 zip codes that lost a leading zero in Excel (2115 instead of 02115).
- 15 rows in territory W-402, which has no Territory__c record yet.
- 15 rows with Unknown email consent. The safe rule is opt-out.
- 12 blank last call dates and 1 blank address.

## Discussion points

- Why is Email_Opt_In the riskiest link? A wrong rule sends email to people who did not consent.
- Who decides Rheumatology: add a picklist value, or load blank? This is a business decision, not a technical one.
- Why create Legacy_Veeva_ID__c even though nobody asked for it?
- Claude Code proposes; the owner decides. Where would you not trust a confidence score of 70%?
