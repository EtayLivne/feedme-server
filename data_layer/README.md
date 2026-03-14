# AI Engineering News Tracker — High‑Level Design (Python, Free‑Tier)

*Last updated: Nov 23, 2025*

## 1) Purpose & Scope

A tiny, self‑hostable Python tool that:

* **Finds** credible, *free* sources about AI software engineering (tools, versions, repos, papers, benchmarks).
* **Summarizes weekly** into a concise digest with links.
* Uses a **remote LLM** (e.g., OpenAI) *only for text extraction/ranking/summarization*; everything else is deterministic.


---

## 2) Core User Flow

1. Configure topics & sources in YAML.
2. Daily ingestion: fetch updates from free endpoints → normalize → store.
3. Weekly job: de‑dup, rank, summarize → render to Markdown → deliver via email/file.
4. Optional feedback (thumbs up/down) influences source weighting.

---

## 3) Architecture (Minimal)

* **Adapters (free sources)** → **Normalizer** → **Store (SQLite + optional FAISS)** → **Ranker** → **Summarizer (remote LLM)** → **Digest (Markdown)**.
* Orchestrated by CLI (Typer) and APScheduler/cron.

**Components**

* `sources/` (RSS, GitHub Releases, PyPI JSON, arXiv API, Papers With Code RSS, vendor blog RSS).
* `extract.py` → calls remote LLM for short summaries and tags.
* `rank.py` → lightweight heuristics (freshness, source reputation, novelty).
* `summarize.py` → map‑reduce weekly summary with citations.
* `store.py` → SQLite tables for items/sources/feedback; optional FAISS for semantic de‑dup.

---

## 4) Free Data Sources (Phase 1)

* **RSS/Atom**: official blogs & release notes (PyTorch, JAX, NVIDIA, HF, vLLM, ONNX Runtime, LangChain, etc.).
* **GitHub**: Releases & tags via public API/HTML (unauthenticated rate limits acceptable for MVP).
* **PyPI**: `https://pypi.org/p/<pkg>/json` for versions/release dates.
* **arXiv**: Atom API for cs.LG/cs.CL/cs.AI queries.
* **Papers With Code**: RSS feeds for new papers/SOTA tables (where available).
* **YouTube** (optional): video page → transcript (only if publicly accessible, cached).

> No scraping that violates robots.txt; prefer cached RSS first.

---

## 5) LLM Usage (Remote Only) & Cost Guardrails

* **Calls**: (a) item summarization (≤40 words), (b) tag extraction, (c) weekly digest rewrite.
* **Budgets**: cap total tokens/day; batch items; truncate inputs (title + first N chars); stop if weekly budget exceeded.
* **Caching**: hash(page_url + version) → reuse summaries; store raw text snapshots.
* **Fallbacks**: if LLM budget hit, skip enrichment but still include links.

---

## 6) Output

* **Weekly Markdown** with: Top Highlights, By Category (Tools/Releases, Benchmarks/Evals, Engineering Deep‑dives, Practical Papers), and “What Changed for Practitioners.”
* All items include source links and dates; no invented metrics.

---

## 7) Configuration (example)

```yaml
topics: ["inference", "serving", "optimizations", "evals", "tooling"]
sources:
  rss: [
    "https://pytorch.org/blog/rss/",
    "https://huggingface.co/blog/rss",
    "https://jax.readthedocs.io/en/latest/whatsnew/rss.xml"
  ]
  # Non RSS sources: maybe TBD later
  # github: ["vllm-project/vllm", "microsoft/onnxruntime", "pytorch/pytorch"]
  # pypi: ["vllm", "transformers", "flash-attn"]
  # arxiv_queries: ["LLM inference optimization", "quantization serving"]
ingest_schedule: daily
digest_schedule: weekly
limits:
  per_source_per_week: 5
  max_weekly_items: 50
llm:
  provider: "openai"
  model: "gpt-4o-mini"  # cost‑efficient
  max_tokens_per_day: 8000
```

---

## 8) MVP Deliverables

* CLI: `ainow ingest`, `ainow weekly`, `ainow search`, `ainow vote`.
* SQLite schema + minimal FAISS (optional).
* Source adapters (RSS, GitHub, PyPI, arXiv).
* LLM prompts for item summaries and weekly digest.
* Markdown exporter (email/file).

---

## 9) Risks & Mitigations

* **API limits** → throttle + cache + RSS‑first.
* **Token costs** → strict caps + batching + caching + truncation.
* **Low‑signal sources** → reputation scores + per‑source caps.
* **Hallucination** → citations required; no metric fabrication; link validation.

---

## 10) 1‑Week Build Plan (Python)

* **Days 1–2**: Repo scaffolding; config; RSS/GitHub/PyPI adapters; SQLite.
* **Day 3**: Ingest pipeline + LLM item summarizer (cached).
* **Day 4**: Ranking + de‑dup + link validator.
* **Day 5**: Weekly digest generator + Markdown export.
* **Day 6**: Feedback loop + token budgeting.
* **Day 7**: Source list polish; dry‑run; tune prompts.
