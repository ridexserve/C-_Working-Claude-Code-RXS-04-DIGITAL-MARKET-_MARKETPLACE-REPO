---
name: rxs-client-receipt
description: Generate a printable rideXserve receipt/invoice for private ride clients who need to expense a ride. Trigger whenever the user says "make a receipt for [name]", "invoice for [client]", "receipt for [passenger]", "need a receipt", "update the receipt for [name]", or otherwise asks for a client/passenger receipt for a private ride. Produces a Google Doc AND a matching PDF, saved into a per-ride folder on Google Drive and mirrored into a local folder, plus a logged row in your Client Receipts Notion database, pre-filled with your business info (name, phone, email), the ride/fare details, and an auto-incrementing receipt number, using a dated version-lettered file name, formatted plain, clean, and print-ready on a white background. Always use this skill for client receipts, do not build one from scratch or from memory.
---
<!-- WATERMARK SW1|author=Ahmed (photo.aacreation@gmail.com)|skill=rxs-client-receipt|build=20260702-175032|lk=F0F0-819C-13EC|to=MASTER | do not remove — see NOTICE.md -->

# rideXserve Client Receipt Generator

Creates a client-facing receipt for a private ride (not an Uber/Lyft trip) so the user's private clients can expense it at work. Output is always a Google Doc (so the user can tweak it) plus a PDF, both filed into a per-ride folder, and a row logged in Notion.

This skill runs from either the Claude.ai app/Cowork (Google Drive connector tools, e.g. `Google Drive:create_file`) or this Claude Code CLI (MCP Google Drive tools, e.g. `mcp__<id>__create_file`, plus local filesystem `Write`/`Bash`). Use whichever tool set is available in the current session, the steps below are the same either way, just noted where they differ.

## Fixed business info (never ask for these, always use exactly this)

- Business name: **rideXserve**
- Phone: **714-922-0143**
- Email: **info@ridexserve.org**
- No business address is included on the receipt (intentional).

## Fixed locations

- **Google Drive root:** `My Drive > Context Hub > My Context > My Second Brain > rideXserve` (folder name `rideXserve`, currently folder ID `YOUR_DRIVE_FOLDER_ID`). If the ID lookup fails (folder moved/recreated), search Drive by name for `rideXserve` with parent `My Second Brain` and use whatever is found, don't hardcode a stale ID.
- **Local root:** `<YOUR-LOCAL-RECEIPTS-FOLDER>`
- **Notion database:** `rideXserve Client Receipts` (data source `collection://YOUR_NOTION_DATA_SOURCE_ID`). If that ID ever fails, search Notion for a database titled `rideXserve Client Receipts` and use whatever is found.
- Each ride gets its own folder, in **both** Drive and local, named:
  ```
  {YYYYMMDD Service Date}-RXS-Client-Receipt-{PassengerName}
  ```
  e.g. `20260625-RXS-Client-Receipt-Robert`. **Both the Doc and the PDF must end up in this folder at both ends**, Drive: native Google Doc + PDF; local: the Doc exported as `.docx` + PDF. If the user asks for edits later, reuse the same per-ride folder, don't create a new one for the same ride.

## Step 1: Collect ride details

Ask the user only for whatever isn't already given in the conversation. Needed fields:

- Passenger name (required)
- Passenger last name (optional, Notion-only, never ask the user to hunt for it if they don't know it; leave blank rather than guessing. Not shown on the receipt itself, just kept in Notion for matching clients across receipts)
- Passenger phone (optional, leave blank if not given)
- Passenger email (optional, leave blank if not given)
- Date of service
- Pickup location
- Drop-off location
- Start time / End time
- Base fare
- Additional charges (default $0 if not mentioned)
- Tolls/Parking (default $0 if not mentioned)
- Tip (default $0 if not mentioned)
- Payment method (e.g. Cash, Zelle, Venmo, Card)

Compute **Total Amount Paid** = base fare + additional charges + tolls/parking + tip. Do this math yourself, don't ask the user for the total.

Use `user_time_v0` to get today's date for "Date Issued" if the user doesn't specify one.

## Step 2: Determine the receipt number

Receipt numbers follow the format `RXS-{YYYY}-{###}` (e.g. `RXS-2026-001`), incrementing sequentially and resetting to 001 at the start of each calendar year.

Query the `rideXserve Client Receipts` Notion database (`notion-query-data-sources` or `notion-search` scoped to the database) for all rows where `Receipt Number` starts with `RXS-{current_year}-`. Find the highest `###` used and increment by 1 (zero-padded to 3 digits). If none exist yet for the current year, start at `001`.

Do not derive the number from Drive/local filenames, folders are now per-ride, so filename scanning is unreliable. Notion is the single source of truth for numbering.

## Step 3: Determine the per-ride folder and file name

Folder name (both Drive and local): `{YYYYMMDD Service Date}-RXS-Client-Receipt-{PassengerName}` (see Fixed locations above).

File name (Google Doc title and PDF name) follows this pattern:

```
{YYYYMMDD Service Date}-RXS-Client-Receipt-{PassengerName}-V1{Letter}
```

Example: `20260625-RXS-Client-Receipt-Robert-V1A`

- `{YYYYMMDD Service Date}` is the ride's date of service (not today's date).
- `{PassengerName}`, strip spaces (use the passenger's first name, or hyphenate a full name, e.g. `John-Smith`).
- `{Letter}` starts at `A` for a brand-new receipt. If the user asks for updates/edits to a receipt that already exists (same date + passenger), check the existing per-ride folder (Drive or local) for the highest letter already used and increment (A→B→C...). Never reuse or overwrite a prior letter, each edit gets a new one, and the old file(s) stay in place.

## Step 4: Fill the template

Read `references/receipt-template.html` and replace every `{{PLACEHOLDER}}` with the actual values. Leave phone/email fields blank (not "N/A") if the user didn't provide them, don't invent contact info for the passenger.

## Step 5: Create the Google Doc AND upload a PDF copy to Drive

1. Locate (or create, if missing) the per-ride folder under the Drive `rideXserve` root, see Fixed locations.
2. Create the Doc inside it:
   - Claude.ai app: `Google Drive:create_file` with `title` = file name from Step 3, `textContent` = filled HTML, `contentMimeType`: `text/html`, `parentId`: the per-ride folder ID, leave `disableConversionToGoogleType` unset so it converts to a native Google Doc.
   - This CLI: use the Google Drive MCP `create_file` tool with the same parameters.
3. Once the PDF exists (Step 6), also upload it into the same Drive per-ride folder as its own file:
   - `create_file` with `title` = `{file name from Step 3}.pdf`, `parentId`: the per-ride folder ID, `base64Content` = the PDF's bytes base64-encoded, `contentMimeType`: `application/pdf`, `disableConversionToGoogleType: true` (so it stays a PDF, not converted).

## Step 6: Generate the PDF and mirror both files locally

Do NOT use Drive's export (`download_file_content`) to get a **PDF**, the base64 PDF payload is too large to move reliably and risks a corrupted file. Instead generate the PDF with `references/generate_receipt_pdf.py` (`build_receipt(out_path, data)`, pass a `data` dict with the fields shown in its `__main__` block). Use this script as-is rather than rewriting the reportlab code from scratch, see the leading/line-height note below for why.

**Every `ParagraphStyle` must set an explicit `leading` (line height) that's at least ~1.15–1.2x its `fontSize`.** If `leading` is left unset, it inherits the small default from the parent style regardless of `fontSize`, so a large heading (e.g. the 24pt "rideXserve" title) ends up with ~12pt of line spacing, the next paragraph then overlaps almost on top of it, unreadable and not print-ready. This was a bug on the first two real receipts (title and tagline collapsed onto the same line in the PDF only, the Doc/.docx were unaffected since they don't go through reportlab). Confirm the fix by rendering to an image or checking text-block y-coordinates (e.g. with PyMuPDF) before considering the PDF done, don't just eyeball the generation code.

For the local Doc copy, DO use Drive's export via `download_file_content` on the Doc created in Step 5, with `exportMimeType: application/vnd.openxmlformats-officedocument.wordprocessingml.document` (`.docx`), this file is small (a few KB, plain text/table receipt, no images) so the base64 payload is safe to move, unlike a PDF export.

- **This CLI:** create the per-ride folder if it doesn't exist at `<YOUR-LOCAL-RECEIPTS-FOLDER>\{ride folder}\` and write BOTH files there directly:
  - `{file name from Step 3}.pdf` (the reportlab-generated PDF)
  - `{file name from Step 3}.docx` (decode the base64 from `download_file_content` on the Doc and write the raw bytes, this is the actual Doc content, not an HTML stand-in)
  Then base64-encode the PDF and upload it to the Drive per-ride folder per Step 5.3, so Drive ends up with Doc + PDF and local ends up with `.docx` + PDF.
- **Claude.ai app/Cowork** (no access to the user's local `C:` drive): save the PDF to `/mnt/user-data/outputs/{file name from Step 3}.pdf`, upload it to the Drive per-ride folder per Step 5.3, and present it with `present_files`. Tell the user to save both the PDF and a `.docx` export of the Doc (Drive: File > Download > Microsoft Word) into `<YOUR-LOCAL-RECEIPTS-FOLDER>\{ride folder}\` themselves, since the app can't write to their local drive.

## Step 7: Log the receipt in Notion

Create a page in the `rideXserve Client Receipts` database (see Fixed locations) with one row per receipt:

- Passenger Name, Last Name (if known, leave blank otherwise, don't guess), Receipt Number, Date of Service, Date Issued, Passenger Phone, Passenger Email, Pickup Location, Dropoff Location, Start Time, End Time, Base Fare, Additional Charges, Tolls/Parking, Tip, Total Amount Paid, Payment Method, File Name, Google Doc Link, Version Letter, Notes.

`Notes` is internal-only (never printed on the receipt), only fill it if the user volunteers something worth remembering about the client or ride (e.g. "regular customer", "prefers early pickups"). Leave it blank otherwise; don't fabricate a note just to fill the field.

If this is an edit to an existing receipt (new version letter), update the existing row instead of creating a new one, keep Receipt Number and the original Date Issued, but update File Name, Version Letter, and any changed ride/fare fields.

## Step 8: If a passenger email is known, draft (not send) an email

Whenever the passenger's email is known, whether just given by the user, already on file in the Notion database from a prior receipt, or the user explicitly asks to email/send a receipt to a client, draft a simple email with the receipt(s) attached, using the Gmail `create_draft` tool:

- **To:** the passenger's email
- **CC:** `info@ridexserve.org` (always, this is rideXserve's own inbox)
- **Subject:** short and plain, e.g. `Your rideXserve Receipt(s) - {Date(s) of Service}`. **Use a literal `&`, not the HTML entity `&amp;`**, this tool sends the subject/body as plain text, so an HTML entity shows up literally in the recipient's inbox. Confirmed by testing: an `&amp;`-encoded subject actually rendered as `&amp;` in the draft.
- **Body:** brief and plain, greet by first name, list the receipt(s) with their date and receipt number, a closing line, sign off as rideXserve with the phone number. No HTML needed.
- **Attachments:** the PDF(s) for the receipt(s) in question, base64-encoded, `mimeType: application/pdf`. (The tool's own description says attachments aren't supported, but passing the `attachments` array does work, confirmed by testing.)

**There is no "send" tool for Gmail in this environment, only `create_draft`.** Never claim you sent an email; you can only prepare the draft. After creating it:
1. Show the user the exact subject, recipients, and body in chat so they can review it here first.
2. Tell them the draft is ready and where to find it (Gmail Drafts, matching the subject).
3. The user clicks Send themselves in Gmail, that is the only way this becomes a sent email. Do not tell them you'll send it once they approve; tell them it'll be sitting in Drafts for them to send.

If the user asks to fix a mistake in an already-created draft, there's also no update/delete-draft tool, create a new corrected draft and tell the user which of the (now duplicate) drafts to delete themselves.

## Step 9: Confirm to the user

Report back concisely:
- The file name used (and letter, if this was an update)
- The internal receipt number (from Step 2)
- The Google Doc link
- Where the PDF was saved (local path, or that it's ready to download above if running in the app)
- That the Notion row is logged
- If Step 8 applied: that the email draft is ready in Gmail Drafts for their review/send

Don't add extra commentary, sections, or padding, this is a transactional output, not a script.

<!--sw-->⁠​‌​‌​​‌‌​‌​‌​‌‌‌​​‌‌​​​‌​‌‌‌‌‌​​​‌‌​​​​‌​‌‌‌​‌​‌​‌‌‌​‌​​​‌‌​‌​​​​‌‌​‌‌‌‌​‌‌‌​​‌​​​‌‌‌‌​‌​‌​​​​​‌​‌‌​‌​​​​‌‌​‌‌​‌​‌‌​​‌​‌​‌‌​​‌​​​​‌​​​​​​​‌​‌​​​​‌‌‌​​​​​‌‌​‌​​​​‌‌​‌‌‌‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌‌​​‌‌​​​​‌​‌‌​​​​‌​‌‌​​​‌‌​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌‌​‌​​​‌‌​‌​​‌​‌‌​‌‌‌‌​‌‌​‌‌‌​​‌​​​​​​​‌‌​​‌‌‌​‌‌​‌‌​‌​‌‌​​​​‌​‌‌​‌​​‌​‌‌​‌‌​​​​‌​‌‌‌​​‌‌​​​‌‌​‌‌​‌‌‌‌​‌‌​‌‌​‌​​‌​‌​​‌​‌‌‌‌‌​​​‌‌‌​​‌‌​‌‌​‌​‌‌​‌‌​‌​​‌​‌‌​‌‌​​​‌‌​‌‌​​​​‌‌‌‌​‌​‌‌‌​​‌​​‌‌‌‌​​​​‌‌‌​​‌‌​​‌​‌‌​‌​‌‌​​​‌‌​‌‌​‌‌​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​‌‌‌​​‌‌‌​‌​​​​‌​‌‌​‌​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​‌‌​‌​​‌​‌‌‌​​​​​‌‌‌​‌​​​‌‌‌‌‌​​​‌‌​​​‌​​‌‌‌​‌​‌​‌‌​‌​​‌​‌‌​‌‌​​​‌‌​​‌​​​​‌‌‌‌​‌​​‌‌​​‌​​​‌‌​​​​​​‌‌​​‌​​​‌‌​‌‌​​​‌‌​​​​​​‌‌​‌‌‌​​‌‌​​​​​​‌‌​​‌​​​‌​‌‌​‌​​‌‌​​​‌​​‌‌​‌‌‌​​‌‌​‌​‌​​‌‌​​​​​​‌‌​​‌‌​​‌‌​​‌​​‌‌‌‌‌​​​‌‌​‌‌​​​‌‌​‌​‌‌​​‌‌‌‌​‌​‌​​​‌‌​​​‌‌​​​​​‌​​​‌‌​​​‌‌​​​​​​‌​‌‌​‌​​‌‌‌​​​​​‌‌​​​‌​​‌‌‌​​‌​‌​​​​‌‌​​‌​‌‌​‌​​‌‌​​​‌​​‌‌​​‌‌​‌​​​‌​‌​‌​​​​‌‌​‌‌‌‌‌​​​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌‌‌‌​‌​‌​​‌‌​‌​‌​​​​​‌​‌​‌​​‌‌​‌​‌​‌​​​‌​​​‌​‌​‌​‌​​‌​⁣
