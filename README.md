# Jobbradarn

Jobbradarn collects Swedish job ads from Arbetsförmedlingen to show which
skills employers are asking for, and will match a CV against relevant ads
using retrieval-augmented generation (RAG).

> **Status:** Early development. Ad collection works; analysis and RAG are in progress.

## Quick start

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/Jeyla92/jobbradarn.git
cd jobbradarn
uv run jobbradarn
```

Example output:

```text
Antal annonser: 672
Senior Python Developer - JobBusters Aktiebolag
Verifikatör inom elektronik, HW/SW och Python - NDP IT AB
```

## How it works

The app queries the [JobTech JobSearch API](https://jobtechdev.se/en/components/jobsearch),
the open API behind Arbetsförmedlingen's job board Platsbanken, and prints
matching ads with their employer.

## Roadmap

- [x] Fetch job ads from the JobSearch API
- [ ] Store ads in PostgreSQL
- [ ] Extract skills and show demand over time
- [ ] CV matching with embeddings and vector search (RAG)
- [ ] Evaluation of retrieval quality
- [ ] REST API, Docker and CI

## Design decisions

- **uv** for dependency and Python version management: one fast tool instead
  of pip, venv and pyenv, with a lockfile for reproducible installs.
- **src layout** to keep package code separate from config and tests.
- **Official API instead of scraping**, so the data source is stable and
  legally reusable.

## Data

Job ads are published by Arbetsförmedlingen under
[CC0](https://creativecommons.org/publicdomain/zero/1.0/).

