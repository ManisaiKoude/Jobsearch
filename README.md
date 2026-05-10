# Job Search Hub

A lightweight Flask app to search for roles across multiple job platforms and keep your own application tracker.

## Features

- Search shortcuts for:
  - LinkedIn
  - Indeed
  - Glassdoor
  - Wellfound
  - Google Jobs
- Save interesting roles with role, company, platform, notes, and link.
- Update status as you move through the pipeline:
  - Saved
  - Applied
  - Interviewing
  - Offer
  - Rejected
- Data persisted locally in `data/applications.json`.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000
