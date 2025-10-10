# NewsAgent

## Project Overview

**NewsAgent** is a specialized AI agent designed to fetch, filter, and summarize news articles or blog posts based on user interests. The agent leverages a structured pipeline of tools to ensure relevance, determinism, and concise summaries.

**Chosen Use Case:**
Provide users with a curated list of summaries on topics of interest, e.g., technology or recent news, with control over the number of returned articles. The agent ensures that the output is structured and consistent.

---

## Repository Structure

```
repo/
├─ app/
│  ├─ agent.py
│  ├─ tools.py
   ├─ feeds.py
│  └─ __init__.py
├─ evals/
│  ├─ test_behavior.py
│  ├─ test_tools.py
│  └─ test_regression.py
├─ .env.example
├─ requirements.txt
├─ pyproject.toml
├─ README.md
```

---

## Requirements 

- Python 3.12
- Dependencies listed in `requirements.txt`

## Setup

1. **Clone the repository**

```bash
git clone 
cd repo
```

2. **Create a virtual environment and activate it**

```bash
python -m venv venv 
source venv/bin/activate  
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set environment variables**
   Copy `.env.example` to `.env` and fill in any required API keys.

---

## Run the Agent

```python

python -m app.agent

# Example query
query = "give me some articles about artifical intelligence"

```

The output is a text of the structure Headline,Summary for each article.

```python
        "Headline: Top 10 AI Tools That Will Transform Your Content Creation in 2025\n"
        "Summary: A practical roundup of ten AI-driven content tools creators can use in 2025 — covering language models (ChatGPT), visual/design platforms (Canva Magic Studio, MidJourney), video and avatar tools (RunwayML, Synthesia), audio and voice (Descript, ElevenLabs), and marketing/optimization tools (Tribescaler, Clickable, CopyAI). The article describes each tool’s core strengths, typical use cases, pricing tiers, and how these tools can speed workflows and amplify — not replace — human creativity.\n"
        "Headline: Bank of England warns AI stock bubble rivals 2000 dotcom peakn"
        "Summary: the Bank of England warns that equity market valuations — driven by concentration in a few AI-focused giants (notably Nvidia, Microsoft, Apple, Amazon, Meta) — resemble dotcom-era extremes, raising the risk of a sharp correction. The report highlights high valuation metrics and index concentration (about 30% of S&P value from five firms), explains potential spillovers to the financial system, and frames the concern as whether investor expectations for AI-driven profits are outpacing realistic earnings prospects."
```

---

## Testing

All tests are located in the `evals/` directory. Tests include:

* **LLM-based DeepEval metrics**: relevance and correctness of summaries.
* **Non-LLM deterministic checks**: tool integration and input validation.
* **Regression protection**: ensures outputs remain consistent over time.

Run all tests with:

```bash
pytest -q
```

Or a single file:

```bash
pytest -q eval/test_behavior.py
```

---

## Design 

1. **Tool-based architecture:**

   * Each step of the pipeline (`list_feed_groups`, `rss_handler`, `filter_articles`, `retrive_full_articles`, `summarize_articles`) is modular.
   * Easier testing, debuggable, deterministic where needed, but slightly more complex orchestration code.

2. **Article capping and default behavior:**

   * Defaults to 3 articles if no number is provided; caps at 10 for large requests.
   * Pros: Prevents excessive API calls and ensures manageable output, but users cannot request more than 10 articles

3. **Return structured text data**

   * The agent always returns the output in the same form of Headline,Summary for each article.

---

## Demo Prompts

**Example 1:**

```python
query = "Give me 2 articles about artifical intelligence"
"Headline: Mistral nears $14B valuation after €2B funding round"

"Summary: Mistral AI is reportedly closing a €2 billion funding round that would value the two-year-old French startup at about $14 billion. Founded by former DeepMind and Meta researchers, Mistral builds open-source language models and Le Chat, an AI chatbot tailored for European users. The deal would be its first major raise since a June 2024 valuation of €5.8 billion; prior investors include Andreessen Horowitz and General Catalyst. The raise comes amid a surge in European AI funding, with Dealroom reporting 55% year‑on‑year growth and multiple new unicorns."

"Headline: NotebookLM adds customizable tones and formats for AI podcasts"

"Summary: Google’s NotebookLM now allows users to pick the tone and format of its AI-generated Audio Overviews, offering Deep Dive, Brief, Critique, and Debate styles with adjustable length. Deep Dive features two AI hosts in detailed conversation; Brief gives concise summaries; Critique provides evaluative feedback; Debate presents opposing viewpoints. Google also added new voices for the podcasts and launched Video Overviews, featured notebooks, and standalone Android and iOS apps. The new audio formats will roll out in all languages and should reach users this week."
```

