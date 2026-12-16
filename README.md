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

## Usage

```bash
uv run jobbradarn                    # searches for "python" by default
uv run jobbradarn java               # search for any keyword
uv run jobbradarn "data engineer"    # use quotes for multiple words
```

Example output:

```text
Antal annonser för 'java': 244
Java developer - Deverything AB - Stockholm
Fullstackutvecklare Java - NDP IT AB - Göteborg
Sparade 5 annonser i data/java.json
```

Ads are saved to `data/<keyword>.json` with the fields `id`, `headline`,
`employer`, `municipality`, `published`, `url` and `description`.

## How it works

| Module | Responsibility |
|---|---|
| `api.py` | Fetches ads from the JobSearch API |
| `parse.py` | Keeps only the fields the project needs |
| `storage.py` | Saves ads as JSON |
| `__init__.py` | Entry point that ties the steps together |

## Roadmap

- [x] Fetch job ads from the JobSearch API
- [x] Choose search keyword from the command line
- [x] Simplify and save ads as JSON
- [ ] Fetch all matching ads with pagination
- [ ] Store ads in PostgreSQL
- [ ] Extract skills and show demand over time
- [ ] CV matching with embeddings and vector search (RAG)
- [ ] Evaluation of retrieval quality
- [ ] REST API, Docker and CI

## Design decisions

- **uv** for dependency and Python version management: one fast tool instead
  of pip, venv and pyenv, with a lockfile for reproducible installs.
- **src layout** to keep package code separate from config and tests.
- **One module per responsibility**, so fetching, cleaning and saving can be
  changed and reused independently.
- **Official API instead of scraping**, so the data source is stable and
  legally reusable.

## Data

Job ads are published by Arbetsförmedlingen under
[CC0](https://creativecommons.org/publicdomain/zero/1.0/).