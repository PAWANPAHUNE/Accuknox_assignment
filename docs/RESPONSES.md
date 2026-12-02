# Pawan Pahune: Assignment Responses

**Email:** pawan262.work@gmail.com · **GitHub:** [github.com/PAWANPAHUNE](https://github.com/PAWANPAHUNE) · **Resume:** attached (Pawan_AI_ML_CV.pdf) · **Repo:** [Accuknox_assignment](https://github.com/PAWANPAHUNE/Accuknox_assignment)

Hi, and thanks for the chance to work through these. I've tried to answer the way I'd explain things to a teammate: what I did, why, and where I'm still learning. All code for Assignment 1 is in the [`assignment1/`](../assignment1) folder of this repo, with 22 automated tests (98% coverage) that you can run yourself.

---

# Assignment 1

## 1. API data retrieval and storage (books → SQLite)

**What I built:** a script that calls the free [Open Library search API](https://openlibrary.org/dev/docs/api/search), pulls title, author and first-publish year for each book, saves them to SQLite and prints them as a table.

**Choices worth mentioning**
- A unique index on `(title, author, COALESCE(year, 0))` with `INSERT OR IGNORE`, so running the script twice never creates duplicates. (My first version used a plain `UNIQUE` constraint; a test caught that SQLite treats NULL years as distinct, so books with no year were re-inserted on every run. The `COALESCE` fixes that.)
- `raise_for_status()` plus a request timeout, so a bad API response fails loudly instead of silently storing nothing.
- Missing fields (some books have no author or year) fall back to defaults instead of crashing.

Code: [`assignment1/task1_books_api_to_sqlite.py`](../assignment1/task1_books_api_to_sqlite.py)

```python
def fetch_books(query="python", limit=20):
    resp = requests.get(API, params={"q": query, "limit": limit,
                        "fields": "title,author_name,first_publish_year"}, timeout=15)
    resp.raise_for_status()
    return [(d.get("title", "Unknown"),
             ", ".join(d.get("author_name", ["Unknown"])),
             d.get("first_publish_year")) for d in resp.json().get("docs", [])]

def save_books(books, db="books.db"):
    with sqlite3.connect(db) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
            author TEXT NOT NULL, publication_year INTEGER)""")
        conn.execute("""CREATE UNIQUE INDEX IF NOT EXISTS ux_books
            ON books (title, author, COALESCE(publication_year, 0))""")
        conn.executemany("INSERT OR IGNORE INTO books (title, author, publication_year) "
                         "VALUES (?, ?, ?)", books)
```

**Output from my run:**

```
Title                                         Author                         Year
-------------------------------------------------------------------------------------
Programming Python                            Mark Lutz                      1996
Python                                        Mark Lutz                      1998
Learning Python                               Mark Lutz, David Ascher        1999
Python Cookbook                               Alex Martelli, David Ascher,   2002
Python For Data Analysis                      Wes McKinney                   2012
```

## 2. Data processing and visualization (student scores → average + bar chart)

**What I built:** a script that loads student scores as JSON, computes the average, and draws a bar chart with the average as a dashed line. It saves `scores_chart.png`.

**One honest note:** there isn't a standard public "student test scores" API, so the script accepts any URL that returns `[{"name": ..., "score": ...}]` (`python task2_scores_chart.py <url>`). With no URL it reads `data/sample_scores.json`, which has the same shape and holds sample data I made up. Pointing it at your real endpoint is a one-argument change.

Code: [`assignment1/task2_scores_chart.py`](../assignment1/task2_scores_chart.py)

```python
avg = sum(scores) / len(scores)
fig, ax = plt.subplots(figsize=(8, 4.5))
bars = ax.bar(names, scores, color="#4c78a8")
ax.axhline(avg, color="#e45756", linestyle="--", label=f"Average = {avg:.1f}")
ax.bar_label(bars, padding=2)
ax.set(title="Student test scores", ylabel="Score", ylim=(0, 100))
```

Result on the sample data: 8 students, **average 78.38**. 

![Student scores bar chart](scores_chart.png)


## 3. CSV import to a database (users → SQLite)

**What I built:** a script that reads `name,email` rows from a CSV and inserts them into a `users` table.

**Choices worth mentioning**
- Email is `UNIQUE` and lower-cased first, so `ASHA@example.com` and `asha@example.com` count as the same person.
- Blank names and invalid emails are skipped and counted, not allowed to crash the whole import.
- It reports how many rows went in and how many were skipped.

Code: [`assignment1/task3_csv_to_sqlite.py`](../assignment1/task3_csv_to_sqlite.py). On my test file (5 rows, 1 malformed, 1 duplicate) it printed `Inserted 3, skipped 2`.

## 4. Most complex Python code I've written

**ControlPlane.ai, the LangGraph pipeline:** [github.com/PAWANPAHUNE/ControlPlane_AI](https://github.com/PAWANPAHUNE/ControlPlane_AI)

The best single file to read is the graph definition: [`controlplane/graph/build.py`](https://github.com/PAWANPAHUNE/ControlPlane_AI/blob/main/controlplane/graph/build.py). It wires 13 nodes into a state machine with a cache short-circuit, two audits running in parallel, a bounded retry loop and a human-in-the-loop pause that re-enters the pipeline from the start. The nodes behind it are in `controlplane/performance/` (RAGAS + XGBoost hallucination classifier + entity drift) and `controlplane/responsibility/` (3-model toxicity ensemble + compliance retrieval).

## 5. Most complex database code I've written

**The per-user persistence layer in ControlPlane:** [`controlplane/app/store.py`](https://github.com/PAWANPAHUNE/ControlPlane_AI/blob/main/controlplane/app/store.py)

It stores users, sessions, email one-time codes, chat threads and messages. Highlights:
- One SQLAlchemy schema that runs on **Postgres (Neon) in production and SQLite locally**, switched by a single `DATABASE_URL`.
- **Strict tenant isolation:** every thread and message query is filtered by `user_id` and checks ownership, so guessing another user's thread id returns nothing.
- Sign-in codes and session tokens are stored as **SHA-256 hashes**, never in plain text, and OTPs have attempt limits and a consumed flag.
- Composite indexes (`user_id, updated_at` and `thread_id, id`) so loading a user's history stays fast as data grows.

---

# Assignment 2

## 1. Self-rating

| Area | Rating | Why I'd say that |
|---|---|---|
| **LLM** | **A** | I've built and shipped LLM systems end to end: hybrid RAG, GraphRAG, agent orchestration with LangGraph and MCP, guardrails, evaluation with RAGAS, and LoRA/QLoRA fine-tuning of SmolVLM2 and LLaVA-7B. |
| **Deep Learning** | **A** | I implemented a ViT-based NanoVLM, a Stable Diffusion pipeline and a speech-to-text transformer (CNN downsampling, attention, RVQ, CTC loss) from scratch in PyTorch, and built a TensorFlow classification and segmentation pipeline. |
| **AI (agents and systems)** | **A** | Multi-agent systems with tool use (FINBUZZ.AI, ControlPlane) and an agentic dispatch design that combines OR-Tools optimisation with LLM orchestration. |
| **ML** | **A** | XGBoost and LightGBM models, stratified cross-validation across 15+ models, SHAP explainability, MLflow/DVC tracking. |

I'm still a student and there is a lot I haven't seen at very large scale, such as multi-GPU training of big models. In day-to-day coding I work independently in all four areas, which is why I picked A, but I learn fastest working next to people who've shipped at scale.

## 2. Key architectural components of an LLM-based chatbot

Here is the high-level shape I'd use. I'll describe it as a request's journey.

```
User → [Frontend] → [API / Auth] → [Guardrails in] → [Cache] → [Router]
        → [Retrieval] → [Prompt builder + LLM] → [Guardrails out / Evaluation]
        → streamed answer → [Memory + Logging]
```

1. **Frontend and streaming.** A chat UI that streams tokens (Server-Sent Events or WebSockets). Streaming makes a 4-second answer feel immediate.
2. **API layer with authentication.** FastAPI or similar. It identifies the user, rate-limits, and makes sure every later lookup is scoped to that user.
3. **Input guardrails.** Cheap, deterministic checks first: prompt-injection and jailbreak patterns, PII masking, topic limits. No LLM call is needed for most of this, which keeps it fast and cheap.
4. **Semantic cache.** Embed the question and compare to previous ones. If a near-identical question was answered, return that instantly and skip the model.
5. **Router.** If there are several knowledge sources, decide which one to query (keyword rules, a small classifier, or an LLM tool call).
6. **Knowledge and retrieval (RAG).** Documents are cleaned, chunked, embedded and stored in a vector database. At query time I use **hybrid retrieval**: vector search for meaning plus BM25 for exact terms, fused with Reciprocal Rank Fusion, optionally re-ranked with a cross-encoder or ColBERT.
7. **Prompt construction and the LLM.** The system prompt, conversation history and retrieved passages are assembled with a token budget. The model is asked to answer only from the sources and to cite them. A gateway such as LiteLLM gives fallbacks across models and providers.
8. **Conversation memory.** Short-term memory is the recent turns. Long-term memory is summaries or facts stored per user in a database.
9. **Output checks and evaluation.** Check that the answer is grounded (faithfulness), non-toxic and compliant. If it isn't grounded, rewrite the search and try once more. If the question is too vague, ask the user a clarifying question.
10. **Observability and feedback.** Trace every step (LangSmith or similar), log latency, cost and failures, and collect thumbs up/down to improve prompts and retrieval.
11. **Deployment.** Stateless API containers, a managed database, secrets in environment variables, CI/CD and monitoring.

I built exactly this in ControlPlane, with the difference that the two final checks (hallucination and safety/compliance) run in parallel to keep answers at about 3 to 6 seconds.

## 3. Vector databases, and which I'd choose

**What a vector database is.** A normal database finds rows that *match* a value. A vector database finds items that are *similar in meaning*. An embedding model turns text, images or audio into a list of numbers (a vector), and similar content lands close together in that space. The database stores these vectors and, given a query vector, returns the nearest ones quickly.

**How it stays fast.** Comparing a query against millions of vectors one by one is too slow, so these systems use *approximate nearest neighbour* (ANN) indexes:

| Index | Idea | Trade-off |
|---|---|---|
| **HNSW** | A layered graph you hop through toward the nearest point | Very fast and accurate, uses more memory |
| **IVF** | Cluster vectors, search only the closest clusters | Less memory, needs tuning |
| **PQ (product quantization)** | Compress vectors into small codes | Much less memory, small accuracy loss |

Similarity is measured with cosine similarity, dot product or Euclidean distance. A good vector database also does **metadata filtering** (for example "only this tenant's documents from 2025"), supports updates and deletes, and increasingly supports **hybrid search** (vectors plus keywords).

**Hypothetical problem.** An internal support assistant for a SaaS company with **about 5 million document chunks** (help articles, past tickets, product docs) across **200 customer tenants**. It needs hybrid keyword + semantic search, strict per-tenant filtering, documents updated hourly, and answers in under a second.

**My choice: Qdrant.**

| Option | Verdict for this problem |
|---|---|
| **FAISS** | A search *library*, not a database. It has no built-in metadata filtering, persistence or updates, so I'd have to build all of that. It's what I used in my projects, where the data was small and static, and it's excellent for that. |
| **pgvector** | My pick if the data were under about 1M vectors and already in Postgres, because it's one system to run. At 5M vectors with heavy filtering it gets harder to tune. |
| **Pinecone** | Fully managed and easy, but costly at scale and less control over data location. |
| **Qdrant** | Open source, HNSW with **filtering applied during the search**, payload (metadata) indexes, built-in sparse vector support for hybrid search, quantization to cut memory, and simple self-hosting or a managed cloud. |

Why Qdrant wins here: the hard requirement is *fast search under tenant filters*, and Qdrant is built around that. It also covers hybrid search and frequent updates without extra infrastructure. If the problem were smaller, I'd happily choose pgvector for its simplicity. Matching the tool to the scale is the point.

---

# Assignment 3

## Project I'm proud of

**ControlPlane.ai:** [github.com/PAWANPAHUNE/ControlPlane_AI](https://github.com/PAWANPAHUNE/ControlPlane_AI) · [Live demo](https://controlplane-ai-gold.vercel.app)

*Every answer is audited before you see it.* It is a governance layer for LLM apps. Each question passes guardrails, a semantic cache, a router across five knowledge bases and hybrid retrieval. Then two audits run in parallel, one for hallucination and one for safety and compliance, and the answer returns stamped SAFE, EDIT, HUMAN IN THE LOOP or BLOCK with the evidence behind it. It has 52 backend tests and 9 web tests, and it runs on free-tier infrastructure (Vercel, Hugging Face Space, Neon Postgres).

## Why it's hard (3 lines)

1. Four things can fail on every request (injection, hallucination, harmful content, slowness), so I had to run two LLM-based audits **in parallel** and still return in about 3 to 6 seconds.
2. The pipeline is a stateful graph with bounded retry and human-in-the-loop pause/resume, where a clarification re-runs the whole flow and every cache, thread and paused state must stay **isolated per user**.
3. Retrieval, a 3-model toxicity ensemble, a trained XGBoost hallucination classifier and a Neo4j compliance graph (EU AI Act, NIST) all had to be wired together and kept reliable on free hosting.

---

*Thank you for your time. Happy to walk through any of this live.*

**Pawan Pahune** · +91-7385995168 · pawan262.work@gmail.com
