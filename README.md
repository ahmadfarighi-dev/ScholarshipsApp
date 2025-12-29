# Popular Amazon Products Website

A lightweight static website that links to a curated set of popular Amazon products.

## Features

- **Curated popular items**: A starter list across common categories (no scraping).
- **Search + filters**: Search by keyword, filter by category, and sort.
- **Optional affiliate tag**: Add an Amazon Associates tag; links will include it as the `tag` query parameter.

## Run locally

### Option A: open directly

Open `index.html` in your browser.

### Option B: serve locally (recommended)

From the repo root:

```bash
python3 -m http.server 8000
```

Then visit:

- `http://localhost:8000`

## Customize the product list

Edit the `PRODUCTS` array in `app.js`:

- **name**: Display name
- **category**: Category label used for filters
- **description**: Short blurb shown on the card
- **query**: Search terms used to build the Amazon link
- **rank**: Lower = more popular (used for sorting)

## Notes / disclaimer

This project is not affiliated with Amazon. Amazon product popularity, availability, and pricing change frequently—use the built-in “Amazon Best Sellers” link for live rankings.
