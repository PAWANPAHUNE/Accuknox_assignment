# Accuknox Assignment — Pawan Pahune

Responses and code for the Accuknox take-home: three Python/SQLite tasks, short written answers on LLMs and vector databases, and a project write-up.

**[📄 Read the full responses (PDF)](docs/Pawan_Pahune_Assignment.pdf)** · [Same content as Markdown](docs/RESPONSES.md)

| | What | Where |
|---|---|---|
| **Assignment 1** | API → SQLite, data processing + chart, CSV → SQLite, plus links to my most complex Python and database code | [`assignment1/`](assignment1) · [answers](docs/RESPONSES.md#assignment-1) |
| **Assignment 2** | Self-rating, LLM chatbot architecture, vector databases and which one I'd pick | [answers](docs/RESPONSES.md#assignment-2) |
| **Assignment 3** | The project I'm proudest of, [ControlPlane.ai](https://github.com/PAWANPAHUNE/ControlPlane_AI), and why it's hard | [answers](docs/RESPONSES.md#assignment-3) |

## Assignment 1 at a glance

| Task | Script | What it does |
|---|---|---|
| 1. Books API → SQLite | [`task1_books_api_to_sqlite.py`](assignment1/task1_books_api_to_sqlite.py) | Fetches books (title, author, year) from the [Open Library API](https://openlibrary.org/dev/docs/api/search), stores them in SQLite without duplicates, prints a table. |
| 2. Scores → average + chart | [`task2_scores_chart.py`](assignment1/task2_scores_chart.py) | Loads student scores from a JSON API, computes the average, draws a bar chart. |
| 3. CSV → SQLite | [`task3_csv_to_sqlite.py`](assignment1/task3_csv_to_sqlite.py) | Imports `name,email` rows, skipping blank, malformed and duplicate rows and reporting counts. |

![Student scores bar chart](docs/scores_chart.png)

> **Note on task 2:** there is no standard public "student scores" API, so by default the script reads [`data/sample_scores.json`](assignment1/data/sample_scores.json) (made-up data, same shape as an API response). Point it at any endpoint returning `[{"name": "...", "score": 80}]` with `python task2_scores_chart.py <url>`.

## Run it

Requires Python 3.9+.

```bash
git clone https://github.com/PAWANPAHUNE/Accuknox_assignment.git
cd Accuknox_assignment
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cd assignment1
python task1_books_api_to_sqlite.py     # needs internet; creates books.db
python task2_scores_chart.py            # writes scores_chart.png
python task3_csv_to_sqlite.py           # reads data/users.csv; creates users.db
```

Example output of task 3 on the bundled CSV (5 rows, 1 malformed, 1 duplicate):

```
(1, 'Asha Rao', 'asha@example.com')
(2, 'Rohan Mehta', 'rohan@example.com')
(3, 'Meera Iyer', 'meera@example.com')

Inserted 3, skipped 2
```

## Tests

```bash
pip install -r requirements-dev.txt
cd assignment1 && pytest tests --cov=. --cov-config=/dev/null
```

22 tests, 98% coverage. Network calls are mocked, so the tests run offline. Writing them caught a real bug in my first version of task 1: SQLite treats `NULL` values as distinct in a `UNIQUE` constraint, so books with no publication year were re-inserted on every run. The fix is a unique index on `COALESCE(publication_year, 0)`.

## Code I'm pointing to for "most complex"

- **Python:** [`controlplane/graph/build.py`](https://github.com/PAWANPAHUNE/ControlPlane_AI/blob/main/controlplane/graph/build.py), a 13-node LangGraph pipeline with parallel audits, bounded retries and human-in-the-loop pause/resume.
- **Database:** [`controlplane/app/store.py`](https://github.com/PAWANPAHUNE/ControlPlane_AI/blob/main/controlplane/app/store.py), per-user persistence that runs on Postgres in production and SQLite locally, with strict tenant isolation and hashed tokens.

## Contact

Pawan Pahune · pawan262.work@gmail.com · [GitHub](https://github.com/PAWANPAHUNE)
