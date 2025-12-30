# ScholarshipsApp

Personal, local-only scholarship aggregator.

## What it does

- A local website with a **Load scholarships** button that pulls scholarship/news-style listings from a few **RSS sources** into one table.
- A built-in **application autofill bookmarklet** (best effort) to help fill common fields (name/email/phone/address) on scholarship application pages.

## Run it (Linux/macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scholarship_app.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Customize sources

Edit the `SOURCES` list inside `scholarship_app.py` and add/remove RSS feed URLs you like.
