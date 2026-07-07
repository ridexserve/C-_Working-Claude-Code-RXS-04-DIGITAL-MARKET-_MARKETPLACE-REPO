# rideXserve Client Receipt Generator

A Claude skill that generates a client-facing receipt/invoice for a private ride
(not an Uber/Lyft trip), so your clients can expense it at work. Each run produces:

- A **Google Doc** (so you can tweak it) + a matching **PDF**, filed into a
  per-ride folder on Google Drive, mirrored to a local folder
- A logged row in a **Notion database** (client info, fare breakdown, an
  auto-incrementing receipt number)
- Optionally, a **Gmail draft** with the receipt(s) attached, ready for you to
  review and send yourself

## Quick start (about 2 minutes)

1. **Install it.** In Claude Code, paste these two lines:
   ```
   /plugin marketplace add rideXserve/skills-marketplace
   /plugin install rxs-client-receipt@ridexserve-skills
   ```
2. **Connect your accounts.** Google Drive and Notion, both free. Gmail is optional.
3. **Set it up once.** Just tell Claude, "Set up this receipt skill for my business."
   It asks a few easy questions (your business name, phone, email) and does the rest for you.
4. **Make a receipt.** Say it the way you talk. "Make a receipt for John Smith, picked up
   downtown, dropped at the airport, 80 dollars, paid cash."

That's the whole thing. You get a clean PDF and a Google Doc, filed and numbered for you, and
(if you gave an email) a draft ready to send. The detailed setup is further down if you ever
want it, but step 3 above does it for you.

---

This skill was originally built for a business called "rideXserve", if you're
setting it up for your own business, **you must replace that business info and
point it at your own Drive folder / Notion database** before using it. See
Setup below.

**License:** This skill is licensed for use by a single business/individual.
Redistribution or resale of this skill package (the `.skill` file or its
source folder) is not permitted, if you'd like to license it for another
business or client, please email info@ridexserve.org.

## How it started / the problem it solves

Private ride passengers often need a receipt to expense the trip, and making each one by hand is slow and easy to get wrong. This skill generates a clean, print-ready receipt as a Google Doc plus a matching PDF, files both into a per-ride folder (Drive + local), logs the ride in Notion with an auto-incrementing receipt number, and can draft the client email, turning a manual chore into one command.

## What you need connected

| Integration | Used for | Required? |
|---|---|---|
| Google Drive | Storing the Doc + PDF per ride | Yes |
| Notion | Logging every receipt + auto-numbering | Yes |
| Gmail | Drafting (not sending) receipt emails to clients | Optional, skip Step 8 in `SKILL.md` if you don't want this |
| Local filesystem (Claude Code only) | Mirroring the Doc (as `.docx`) + PDF locally | Only if running this in Claude Code / a CLI, not the Claude.ai app |

This skill runs in **either** the Claude.ai app/Cowork or Claude Code, see the
note at the top of `SKILL.md` for how the two differ (mainly: how files get
saved locally, since the app can't write to your computer's filesystem).

## Setup (do this before first use)

### 1. Replace the business info

Open `SKILL.md` → **"Fixed business info"** section and replace:
- Business name (`rideXserve`)
- Phone number (`714-922-0143`)
- Email (`info@ridexserve.org`)

Also open `references/receipt-template.html` and `references/generate_receipt_pdf.py`
and replace every occurrence of `rideXserve`, `Your Personal Driver` (the tagline),
the phone number, and the email, these are hardcoded into both the Doc template
and the PDF generator, not read from `SKILL.md` at runtime.

### 2. Set up your Google Drive folder

Create a folder in your own Drive for receipts to live in (any location works).
Open `SKILL.md` → **"Fixed locations"** and update:
- The path description (e.g. `My Drive > Receipts`)
- The folder ID, get this from the folder's Drive URL, or just tell Claude
  "search Drive by name for `<your folder name>`" once, and it will fill in the
  ID for you the first time it runs

### 3. Create your own Notion database

Ask Claude to create a new Notion database with this schema (or create it
yourself in the Notion UI with matching property names/types):

```sql
CREATE TABLE (
  "Passenger Name" TITLE,
  "Last Name" RICH_TEXT,
  "Receipt Number" RICH_TEXT,
  "Date of Service" DATE,
  "Date Issued" DATE,
  "Passenger Phone" PHONE_NUMBER,
  "Passenger Email" EMAIL,
  "Pickup Location" RICH_TEXT,
  "Dropoff Location" RICH_TEXT,
  "Start Time" RICH_TEXT,
  "End Time" RICH_TEXT,
  "Base Fare" NUMBER FORMAT 'dollar',
  "Additional Charges" NUMBER FORMAT 'dollar',
  "Tolls/Parking" NUMBER FORMAT 'dollar',
  "Tip" NUMBER FORMAT 'dollar',
  "Total Amount Paid" NUMBER FORMAT 'dollar',
  "Payment Method" SELECT('Cash':green, 'Zelle':blue, 'Venmo':purple, 'Card':orange, 'Other':gray),
  "File Name" RICH_TEXT,
  "Google Doc Link" URL,
  "Version Letter" RICH_TEXT,
  "Notes" RICH_TEXT
)
```

Then update `SKILL.md` → **"Fixed locations"** with your database's name and
data source ID (Claude can find this for you after creating it, it's shown in
the tool result as a `collection://...` URL).

### 4. (Optional) Local folder, Claude Code only

If you're running this in Claude Code (not the Claude.ai app), pick a local
folder for the mirrored `.docx` + PDF files and update the **"Local root"**
line in `SKILL.md` → "Fixed locations".

### 5. (Optional) Skip the email-drafting step

If you don't want Claude drafting client emails, delete or ignore Step 8 in
`SKILL.md` ("If a passenger email is known, draft (not send) an email"). No
other step depends on it.

### 6. Re-package and re-import

After editing, re-package the skill folder into a `.skill` file and re-import
it through your Claude app's skill-import UI (Customize → Skills, or
equivalent), editing the files alone isn't enough; the app needs the updated
package re-imported to pick up changes.

## Known limitations

- **No email-sending capability.** The Gmail tools available to this skill can
  only create a draft, there is no tool to actually send an email. You (or
  whoever runs this skill) must open Gmail and click Send yourself.
- **No file delete/update on Google Drive.** If a generated file needs
  replacing (e.g. a bug fix), the skill uploads a new file with the same name
  rather than overwriting, you'll need to manually delete the old one from
  Drive.
- **No update/delete on Gmail drafts.** Fixing a mistake in an existing draft
  means creating a fresh corrected one, the old one is left behind for you to
  delete manually.
- **Receipt numbering depends on Notion being in sync.** If receipts are ever
  created outside this skill, or the Notion database is edited by hand in a
  way that changes past receipt numbers, the "next number" logic can drift.

## Troubleshooting, ask Claude this

- **"It can't find my Notion database."** → Tell Claude: *"Search my Notion for the receipts database and update the data-source ID in SKILL.md."*
- **"The Drive folder ID is stale."** → Tell Claude: *"Search Drive by folder name for my receipts root and use that instead of the hardcoded ID."*
- **"The PDF title and tagline overlap."** → Known reportlab line-height bug; the bundled `references/generate_receipt_pdf.py` already sets explicit `leading`. Tell Claude: *"Regenerate the PDF with the bundled script, don't rewrite the reportlab code."*

## Name history / aliases

None, this is the skill's original name. `rxs-*` already matches the naming convention, so no rename was needed (2026-07-02).

## Version

Current version: **1.6**. See [CHANGELOG.md](CHANGELOG.md) for the full version history.

<!--sw-->⁠​‌​‌​​‌‌​‌​‌​‌‌‌​​‌‌​​​‌​‌‌‌‌‌​​​‌‌​​​​‌​‌‌‌​‌​‌​‌‌‌​‌​​​‌‌​‌​​​​‌‌​‌‌‌‌​‌‌‌​​‌​​​‌‌‌‌​‌​‌​​​​​‌​‌‌​‌​​​​‌‌​‌‌​‌​‌‌​​‌​‌​‌‌​​‌​​​​‌​​​​​​​‌​‌​​​​‌‌‌​​​​​‌‌​‌​​​​‌‌​‌‌‌‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌‌​​‌‌​​​​‌​‌‌​​​​‌​‌‌​​​‌‌​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌‌​‌​​​‌‌​‌​​‌​‌‌​‌‌‌‌​‌‌​‌‌‌​​‌​​​​​​​‌‌​​‌‌‌​‌‌​‌‌​‌​‌‌​​​​‌​‌‌​‌​​‌​‌‌​‌‌​​​​‌​‌‌‌​​‌‌​​​‌‌​‌‌​‌‌‌‌​‌‌​‌‌​‌​​‌​‌​​‌​‌‌‌‌‌​​​‌‌‌​​‌‌​‌‌​‌​‌‌​‌‌​‌​​‌​‌‌​‌‌​​​‌‌​‌‌​​​​‌‌‌‌​‌​‌‌‌​​‌​​‌‌‌‌​​​​‌‌‌​​‌‌​​‌​‌‌​‌​‌‌​​​‌‌​‌‌​‌‌​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​‌‌‌​​‌‌‌​‌​​​​‌​‌‌​‌​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​‌‌​‌​​‌​‌‌‌​​​​​‌‌‌​‌​​​‌‌‌‌‌​​​‌‌​​​‌​​‌‌‌​‌​‌​‌‌​‌​​‌​‌‌​‌‌​​​‌‌​​‌​​​​‌‌‌‌​‌​​‌‌​​‌​​​‌‌​​​​​​‌‌​​‌​​​‌‌​‌‌​​​‌‌​​​​​​‌‌​‌‌‌​​‌‌​​​​​​‌‌​​‌​​​‌​‌‌​‌​​‌‌​​​‌​​‌‌​‌‌‌​​‌‌​‌​‌​​‌‌​​​​​​‌‌​​‌‌​​‌‌​​‌​​‌‌‌‌‌​​​‌‌​‌‌​​​‌‌​‌​‌‌​​‌‌‌‌​‌​‌​​​‌‌​​​‌‌​​​​​‌​​​‌‌​​​‌‌​​​​​​‌​‌‌​‌​​‌‌‌​​​​​‌‌​​​‌​​‌‌‌​​‌​‌​​​​‌‌​​‌​‌‌​‌​​‌‌​​​‌​​‌‌​​‌‌​‌​​​‌​‌​‌​​​​‌‌​‌‌‌‌‌​​​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌‌‌‌​‌​‌​​‌‌​‌​‌​​​​​‌​‌​‌​​‌‌​‌​‌​‌​​​‌​​​‌​‌​‌​‌​​‌​⁣
