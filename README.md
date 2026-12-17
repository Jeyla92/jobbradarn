# Jobbradarn

![CI](https://github.com/Jeyla92/jobbradarn/actions/workflows/ci.yml/badge.svg)

Jobbradarn collects Swedish job ads from Arbetsförmedlingen, shows which skills
employers ask for, and matches a CV against the ads using retrieval-augmented
generation (RAG). Everything runs locally: no API keys, and your CV never
leaves your computer.

In an evaluation on seven test queries, semantic search found more than twice
as many relevant ads as keyword search (66% vs 26% precision@5).

![Semantic search in the web interface](docs/images/sok.png)

## Features

- **Collect** all ads for any keyword from Arbetsförmedlingen's open JobSearch API
- **Analyse** which skills are most in demand, overall or alongside a given skill
- **Search semantically**: describe what you want in your own words and find ads
  by meaning, not exact keywords
- **Match a CV** against the ads: find the best fits, list missing skills, and
  get feedback written by a local language model
- **Evaluate** search quality against a keyword baseline
- **Web interface** with Streamlit for statistics, search and CV matching

## Screenshots

| Skill statistics | CV matching |
|---|---|
| ![Most requested skills](docs/images/statistik.png) | ![CV matching with AI feedback](docs/images/matcha-cv.png) |

## How it works

```mermaid
flowchart LR
    A[JobSearch API] --> B[Fetch and clean]
    B --> C[(SQLite)]
    C --> D[Split into chunks]
    D --> E[Embeddings<br/>MiniLM]
    F[CV or query] --> G[Cosine similarity]
    E --> G
    G --> H[Best ads and<br/>matching chunks]
    H --> I[Gemma 3 via Ollama]
    I --> J[Feedback]
```

1. **Retrieval.** Each ad is split into overlapping chunks of 60 words. A
   multilingual embedding model turns every chunk into a 384-dimensional vector.
   A CV or search query is embedded the same way, and ads are ranked by the
   cosine similarity of their best-matching chunk.
2. **Generation.** For the top matches, the CV and the most relevant chunks of
   each ad are sent to a local language model, which explains why the CV fits
   and what is missing.

## Quick start

Requires [uv](https://docs.astral.sh/uv/). CV matching also requires
[Ollama](https://ollama.com).

```bash
git clone https://github.com/Jeyla92/jobbradarn.git
cd jobbradarn
uv run jobbradarn systemutvecklare     # fetch ads into the local database
uv run streamlit run src/jobbradarn/app.py
```

For CV matching, install Ollama and download the language model:

```bash
ollama pull gemma3:4b
```

The embedding model (about 250 MB) is downloaded automatically the first time
you search.

## Usage

| Command | What it does |
|---|---|
| `uv run jobbradarn <keyword>` | Fetch all ads for a keyword (default: python) |
| `uv run jobbradarn-stats [skill]` | Show the most requested skills, optionally among ads that mention a skill |
| `uv run jobbradarn-search "<text>"` | Semantic search in your own words |
| `uv run jobbradarn-match [cv.txt]` | Match a CV against the ads (default: `data/cv.txt`) |
| `uv run jobbradarn-eval` | Measure search quality against a keyword baseline |
| `uv run streamlit run src/jobbradarn/app.py` | Open the web interface in your browser |

Example from `jobbradarn-stats python` (721 ads mentioning Python):

```text
AI                  271   38%  ███████
Git                 200   28%  █████
SQL                 180   25%  █████
Linux               168   23%  ████
Azure               164   23%  ████
```

## Evaluation

Seven test queries, each with a list of words that a relevant ad title should
contain. The metric is precision@5: the share of the top five results that are
relevant. The baseline ranks ads by how many query words they contain.

| Query | Semantic search | Keyword baseline |
|---|---:|---:|
| jag vill jobba med data och analys | 100% | 0% |
| bygga hemsidor och webbappar | 40% | 0% |
| jobba med molnet och servrar | 80% | 20% |
| testa mjukvara och hitta buggar | 60% | 60% |
| artificiell intelligens och maskininlärning | 80% | 60% |
| java backend | 100% | 40% |
| leda ett team av utvecklare | 0% | 0% |
| **Average** | **66%** | **26%** |

How to read these numbers:

- **The baseline is deliberately simple.** A stronger baseline such as BM25
  would likely score higher, so the real gap is probably smaller.
- **The labels are strict.** Relevant ads for "bygga hemsidor" titled
  *Sitevision-utvecklare* or *Optimizely-utvecklare* count as misses because
  their titles contain none of the listed words.
- **Embeddings capture topic, not seniority.** No method found leadership roles,
  and a junior CV was matched with a *Team Lead* position.
- **Seven queries is a small test set**, so one query moves the average by
  about 14 percentage points.

### Prompt improvements

A first version of the matching prompt produced three recurring errors, found by
reading the output: claiming skills were missing when they were in the CV,
guessing the candidate's gender, and suggesting the candidate highlight skills
they do not have. The prompt now addresses the candidate as "du", forbids
suggesting unlisted skills, and includes a rule-based list of missing skills as
a reference. Temperature is set to 0 so outputs can be compared between versions.

## Design decisions

- **Local models only.** The CV contains personal data, so it is processed on
  the user's machine. No API keys are needed, so nothing secret can leak.
- **Two models with separate jobs.** A small embedding model (MiniLM) handles
  retrieval; a language model (Gemma 3 4B) handles generation.
- **Similarity built from scratch.** Cosine similarity and ranking are written
  with NumPy instead of a vector database, to show how retrieval works.
- **Chunking with overlap and title.** The embedding model only reads about 128
  tokens, so long ads are split into overlapping chunks that each start with the
  ad title.
- **One module per responsibility.** Fetching, cleaning, storage, analysis,
  search, matching and evaluation can be changed and tested independently. The
  web interface reuses them without adding new logic.
- **Official API instead of scraping**, so the data source is stable and
  legally reusable.
- **Readable over fast.** Similarity scores are computed in a Python loop rather
  than one vectorised NumPy operation, to keep each step easy to follow. At this
  data size a search still takes well under a second.
- **Code in English, output in Swedish.** The ads and the intended users are
  Swedish, so messages, prompts and AI feedback are in Swedish.

## Project structure

```text
src/jobbradarn/
├── __init__.py     # fetch ads for a keyword
├── api.py          # JobSearch API client with pagination
├── parse.py        # keep only the fields the project needs
├── storage.py      # SQLite: ads, chunks and vectors
├── analysis.py     # skill extraction and statistics
├── chunking.py     # split ads into overlapping chunks
├── embeddings.py   # embedding model
├── vectors.py      # cosine similarity
├── search.py       # semantic search
├── llm.py          # local language model via Ollama
├── match.py        # CV matching (RAG)
├── evaluate.py     # precision@5 against a keyword baseline
└── app.py          # Streamlit web interface
tests/              # 30 tests with pytest, no network or models needed
docs/images/        # screenshots
```

## Development

```bash
uv run pytest            # run the tests
uv run ruff check .      # lint
uv run ruff format .     # format
```

GitHub Actions runs the linter and all tests on every push. Tests use fake
models, so CI needs neither Ollama nor internet access.

## Privacy and limitations

All data is stored in `data/`, which is excluded from Git: the ads database,
the downloaded models and your CV. Job ads can contain names of contact
persons, so the collected data is never published.

The feedback is generated by a language model and can be wrong. Always check it
against the original ad before acting on it. The project is meant to run
locally and is not offered as a hosted service.

## Roadmap

- [x] Collect, clean and store job ads
- [x] Skill analysis
- [x] Semantic search with chunking
- [x] CV matching with a local language model (RAG)
- [x] Evaluation against a baseline
- [x] Web interface with Streamlit
- [ ] Stronger baseline (BM25) and a larger evaluation set
- [ ] Remove duplicate ads posted under different ids
- [ ] Docker

## Data and licences

- Job ads: Arbetsförmedlingen, published under
  [CC0](https://creativecommons.org/publicdomain/zero/1.0/)
- Embedding model: paraphrase-multilingual-MiniLM-L12-v2, Apache 2.0
- Language model: Gemma 3, under Google's Gemma Terms of Use
