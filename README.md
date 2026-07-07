# rideXserve Skills

Practical Claude skills that turn a repeat business chore into one command. This is a Claude Code **plugin marketplace**, install a skill once and it updates itself whenever a new version ships.

Maintained by Ahmed at rideXserve. Questions or a license for another business, email **info@ridexserve.org**.

---

## Available skills

| Skill | What it does |
|---|---|
| **rxs-client-receipt** | Generate a clean, print-ready receipt for a private ride, a Google Doc plus a matching PDF, filed on Google Drive, logged in Notion with an auto-incrementing receipt number, and an optional client email draft. Built for private drivers whose passengers need a receipt to expense the ride. |

More skills will be added here over time.

---

## Install (Claude Code)

Run these two lines inside Claude Code. That is the whole install.

```
/plugin marketplace add ridexserve/skills-marketplace
/plugin install rxs-client-receipt@ridexserve-skills
```

That's it. From then on, when a new version ships, your next Claude Code session picks it up automatically. No re-download, no re-import.

### Prefer the terminal?

```
claude plugin marketplace add ridexserve/skills-marketplace
claude plugin install rxs-client-receipt@ridexserve-skills
```

---

## What you need connected

The `rxs-client-receipt` skill uses your own accounts. Connect these first (all free):

| Integration | Used for | Required |
|---|---|---|
| Google Drive | Storing the Doc plus PDF for each ride | Yes |
| Notion | Logging every receipt and auto-numbering | Yes |
| Gmail | Drafting (not sending) the receipt email | Optional |

---

## First-time setup

This skill was built for a business called rideXserve. Before your first real receipt, point it at **your** business and accounts. Full step-by-step instructions live inside the skill's own `README.md` (it walks you through swapping the business name, phone, and email, creating your Drive folder, and creating your Notion database). The short version:

1. Install the skill (two commands above).
2. Ask Claude: *"Set up the rxs-client-receipt skill for my business,"* and answer its questions.
3. Make your first receipt: *"Make a receipt for John Smith, picked up downtown, dropped at the airport, base fare 80 dollars, paid cash."*

A short walkthrough video is linked on the product page where you got this.

---

## Updating

You don't do anything. Claude Code checks for updates on startup. To force a check:

```
/plugin marketplace update ridexserve-skills
```

---

## License

This skill is licensed for use by a **single business or individual**. Redistribution or resale of the skill package is not permitted. To license it for another business or client, email info@ridexserve.org. See each skill's `NOTICE.md` for the full notice.
