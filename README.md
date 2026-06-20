# 🎯 JobFit AI — Multi-Agent Career Match Engine

A **LangGraph-orchestrated** multi-agent system that analyses your resume against a live job posting and produces a structured **Fit Report** with a semantic fit score, gap analysis, and tailored cover letter — all in under 45 seconds.

---

## Architecture

```
Resume (PDF/DOCX)        Job URL / Pasted Text
       │                         │
       ▼                         ▼
┌─────────────────┐    ┌──────────────────────┐
│  Profile        │    │  Job Scraper Agent   │
│  Extractor      │    │  (Firecrawl → BS4)   │
│  Agent (LLM)    │    │                      │
└────────┬────────┘    └──────────┬───────────┘
         │                        │
         └─────────┬──────────────┘
                   ▼
        ┌──────────────────────┐
        │  Matcher & Analyst   │
        │  Agent (Semantic)    │
        └──────────┬───────────┘
                   ▼
             Fit Report
    (Score · Gaps · Cover Letter)
```

## Technology Stack

| Component | Technology |
|---|---|
| **UI** | Streamlit |
| **Agent Orchestration** | LangGraph |
| **LLM** | OpenAI GPT-4o (or Claude 3.5) |
| **Scraping** | Firecrawl (primary) + BeautifulSoup (fallback) |
| **Schema Validation** | Pydantic v2 |
| **Resume Parsing** | pdfplumber + python-docx |

---

## Quick Start

### 1. Clone & Install

```bash
cd "job fit"
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
copy .env.example .env
# Then edit .env and add your keys
```

**Required:**
- `OPENAI_API_KEY` — [Get here](https://platform.openai.com/api-keys)

**Optional (for better scraping):**
- `FIRECRAWL_API_KEY` — [Get here](https://firecrawl.dev) (free tier available)
- Without it, the app uses BeautifulSoup fallback

### 3. Run

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Usage

1. **Upload** your resume (PDF or DOCX)
2. **Paste** a job URL (LinkedIn, Indeed, Greenhouse, Lever, etc.) **or** paste the job description text directly
3. Click **Analyse My Fit**
4. Review results across four tabs:
   - ✅ **Matched Skills** — What you already have
   - ⚠️ **Gap Analysis** — What's missing and how to close it
   - ✉️ **Cover Letter** — A tailored draft referencing your projects
   - 🧬 **Resume Profile** — The extracted JSON profile

---

## Project Structure

```
job fit/
├── app.py                  # Streamlit UI
├── graph.py                # LangGraph pipeline
├── schemas.py              # Pydantic v2 models
├── agents/
│   ├── extractor.py        # Profile Extractor Agent
│   ├── scraper.py          # Job Scraper Agent
│   └── matcher.py          # Matcher & Analyst Agent
├── utils/
│   ├── resume_parser.py    # PDF + DOCX text extraction
│   └── llm_factory.py      # Unified LLM factory
├── requirements.txt
└── .env.example
```

---

## Switching LLM Provider

In your `.env`:

```
# Use OpenAI GPT-4o (default)
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...

# OR use Anthropic Claude 3.5
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
```

---

## Non-Functional Guarantees

- ⏱️ End-to-end pipeline completes in **< 45 seconds**
- ⏰ Web scraping **times out at 15 seconds**
- 🚫 Matcher agent **cannot hallucinate** — it only references data from the extractor's JSON output
- ✅ All agent outputs are validated by **Pydantic v2** schemas
