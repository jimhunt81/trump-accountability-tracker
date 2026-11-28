# The Trump Accountability Tracker

A project by James Hunt, started January 17, 2025: a dated, searchable archive of the second Trump administration's record.

**Live site:** https://jimhunt81.github.io/trump-accountability-tracker/

It's a plain static site (HTML, CSS and vanilla JavaScript) with no build step. GitHub Pages serves it straight from the `main` branch.

| File | What it is |
|---|---|
| `index.html` | Page layout, header and About section |
| `styles.css` | Styles (white background with green accents, and deliberately no red) |
| `app.js` | Loads `entries.json` and handles search, filters, shareable links and lazy rendering |
| `entries.json` | **All of the content.** Edit this file to add or change entries |
| `CLASSIFICATION_NOTES.md` | How entries were categorized, plus a list of low-confidence classifications to double-check |
| `tools/` | Python scripts used for the first import from the Google Doc. Re-running them rebuilds `entries.json` from scratch and overwrites hand edits |

## How `entries.json` is structured

```json
{
  "meta": {
    "title": "The Trump Accountability Tracker",
    "lastUpdated": "2026-11-27",
    "headings": [
      { "name": "Corruption", "slug": "corruption",
        "tags": ["Conflict of interest", "Pay-to-play", "Trump crypto", "Controversial pardons"] }
    ]
  },
  "entries": [
    {
      "id": "2026-11-27-01",
      "date": "2026-11-27",
      "text": "The National Capital Planning Commission ... could give final approval to some of his D.C. projects.",
      "heading": "Abuse of Power",
      "tags": ["Obstruction of Congress/Judiciary"],
      "sources": [
        { "url": "https://www.nytimes.com/2026/11/27/us/politics/planning-board-trump-construction-meeting.html",
          "outlet": "NYT" }
      ]
    }
  ]
}
```

Field rules:

- `id`: unique. The convention is `YYYY-MM-DD-NN`, where NN is the entry's number within that day.
- `date`: `YYYY-MM-DD`. The site sorts newest first and groups entries by day, so the order in the file doesn't matter.
- `text`: one entry in James's words.
- `heading`: exactly one of the nine headings listed in `meta.headings[].name`.
- `tags`: 1 to 3 topic tags. Normally the first tag belongs to the entry's heading, and the others can come from any heading. Use the exact spelling from `meta.headings[].tags`.
- `sources`: a list of `{ "url", "outlet" }`. Leave it as `[]` when there's no link yet, and the site will show a muted "Source needed". Only add real article URLs.

To add an entry, put a new object in `entries` and bump `meta.lastUpdated`. You can check that the file is still valid JSON with `python3 -m json.tool entries.json > /dev/null`.

## Shareable links

Filters are stored in the URL hash, so you can link straight to any list:

- `#heading=epstein-files-and-sexual-predators`
- `#tag=trump-crypto` (the tag slug is the tag name in lowercase, with anything that isn't a letter or number replaced by `-`)
- `#month=2026-11`
- `#q=tariffs`
- Combine them with `&`, for example `#heading=immigration-and-ice&month=2026-01`

Heading slugs: `corruption`, `abuse-of-power`, `immigration-and-ice`, `doge`, `cruelty-and-bigotry`, `epstein-files-and-sexual-predators`, `war-national-security-and-foreign-policy`, `truth-and-fitness`, `government-dysfunction`.
