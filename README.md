# Scholar Scraper: LLM-powered opportunity extraction

[![tests](https://github.com/mohammed-elhaj/scholar_scraber/actions/workflows/tests.yml/badge.svg)](https://github.com/mohammed-elhaj/scholar_scraber/actions/workflows/tests.yml)

A data pipeline that turns unstructured scholarship and opportunity posts into a clean, queryable database. It crawls listing pages, uses **Google Gemini** to fill a detailed JSON schema from each post's HTML, splits multi-level scholarships into one record per degree level, loads everything into **SQLite** with **SQLAlchemy**, and serves it through a **Flask** REST API.

The repo includes **417 extracted records** across six categories: degree scholarships (58), conferences (132), exchange programs (85), fellowships (65), internships (55) and online courses (24).

## Pipeline

```mermaid
flowchart LR
    L[Category listing pages] --> U[URL crawler<br/>follows pagination]
    U --> H[Fetch post HTML<br/>requests]
    H --> C[Clean HTML<br/>BeautifulSoup: drop nav, scripts, footer]
    C --> G[Gemini extraction<br/>fill structure.json<br/>retries + backoff]
    G --> J[(JSON per opportunity)]
    J --> S[Split by degree level<br/>importer_multi.py]
    S --> I[Import<br/>importer.py]
    I --> DB[(SQLite<br/>SQLAlchemy models)]
    DB --> API[Flask REST API]
```

**Extraction.** `structure.json` defines the target schema: basic info and timeline, program details, benefits, eligibility (nationality, GPA, language, experience, age) and application requirements. Gemini gets the cleaned HTML plus the schema and must return JSON only, with empty fields where the post has no information. Responses are stripped of Markdown fences, validated as JSON objects and retried with exponential backoff (up to 3 tries).

**Normalisation.** A scholarship that covers bachelor's, master's and PhD study is split into one record per level, so durations, allowances, GPA limits and required documents describe only that level.

**Storage.** `models.py` defines a normalised schema: scholarships, funding, locations, degree levels, study fields, required documents, benefits, eligibility and contacts.

## API

| Endpoint | Returns |
|---|---|
| `GET /api/scholarship-types` | available opportunity types |
| `GET /api/scholarships/<type>` | summary list for a type |
| `GET /api/scholarship/<id>` | full record with funding, eligibility, documents and contacts |

## Run it

```bash
git clone https://github.com/mohammed-elhaj/scholar_scraber.git
cd scholar_scraber
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**Scrape** (needs a Gemini API key; `GEMINI_MODEL` lets you choose the model):

```bash
export GEMINI_API_KEY=your-key
python CategoryScraper.py          # writes JSON files under scholarships/<category>/
```

**Split and load the data** that's already in the repo:

```bash
python importer_multi.py scholarships/Bachelor-Master-Phd-Scholarships
python importer.py scholarships/processed_scholarships/masters MASTER
python importer.py scholarships/Conferences CONFERENCE
```

**Serve the API:**

```bash
python app.py                      # http://127.0.0.1:5000/api/scholarship-types
```

## Tests

```bash
pip install pytest beautifulsoup4
pytest -q tests
```

The tests check HTML cleaning, splitting a multi-level scholarship into per-level records without changing the original, and that every committed record is valid JSON with the expected root. They need no API key. GitHub Actions runs them on every push.

## Tech stack

Python · Google Gemini · BeautifulSoup · requests · SQLAlchemy · SQLite · Flask · pytest · GitHub Actions

## Project structure

```
scholar_scraber/
├── main.py               # ScholarshipScraper (Gemini extraction) and URL crawler
├── CategoryScraper.py    # scrape whole categories into folders
├── For9aAnalyzer.py      # experimental extractor for another opportunities site
├── importer_multi.py     # split multi-level records by degree level
├── importer.py           # load JSON into SQLite
├── models.py             # SQLAlchemy schema
├── app.py                # Flask REST API
├── structure.json        # extraction schema given to Gemini
├── scholarships/         # extracted records by category
└── tests/
```

## Responsible scraping

The scraper sends a request per page with no rate limiting. Before running it again, check each site's terms and `robots.txt`, and add a delay between requests.
