# Changelog — rideXserve Client Receipt Generator

| Version | Date | Changes |
|---|---|---|
| 1.0 | 2026-06-2x | Initial skill: Google Doc + PDF generation, flat Drive folder, auto-incrementing receipt number by filename scanning. |
| 1.1 | 2026-06-30 | Switched to per-ride folders on both Drive and local; added local `.docx` mirror of the Doc (previously PDF-only locally); added Notion database for client/receipt logging and made it the source of truth for receipt numbering (filename scanning was no longer reliable with per-ride folders). |
| 1.2 | 2026-06-30 | Fixed a bug where the PDF's title and tagline overlapped on the same line (missing explicit `leading`/line-height on a custom-fontSize `ParagraphStyle` in the reportlab generator). Saved the corrected generator as a real script (`references/generate_receipt_pdf.py`) instead of describing it in prose, to stop the bug from being reintroduced by future edits. |
| 1.3 | 2026-06-30 | Added `Last Name` and `Notes` fields to the Notion database (optional, never guessed/fabricated; `Notes` is internal-only and never printed on the receipt). |
| 1.4 | 2026-06-30 | Added an email-drafting step (Gmail `create_draft`, CC'd to the business's own inbox) for when a client's email is known. No send capability exists in this environment, so the workflow always ends with a draft ready for manual review/send — never an actually-sent email. |
| 1.5 | 2026-06-30 | Added README.md for setup/resale documentation. |
| 1.6 | 2026-06-30 | Added a license/terms line to README.md (single-business use, no resale of the package itself). Added the missing "no update/delete on Gmail drafts" limitation. Moved the version log out of README.md into this CHANGELOG.md now that it passed 5 entries, per the shared skill-README policy. |
