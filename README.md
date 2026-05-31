# Bull AI — Equity Research Report Generator

AI-powered web app that converts raw financial documents (earnings PDFs, investor presentations, CSVs) into professional **Geojit-style equity research reports** in PDF format.

## Quick Start

```bash
pip install -r requirements.txt
python main.py
```

Open [http://localhost:8000](http://localhost:8000).

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI + Uvicorn |
| AI Extraction | GPT-4.1 Mini via OpenRouter |
| PDF Generation | ReportLab (Platypus) |
| Charts | Matplotlib |
| Document Parsing | pdfminer.six (PDF), pandas (CSV) |
| Frontend | Vanilla HTML/CSS/JS |

## Project Structure

```
.
├── main.py              # FastAPI app — upload endpoint + server entry
├── extractor.py         # Two-phase LLM extraction (numbers → narrative)
├── chart_generator.py   # Matplotlib charts (Revenue, EBITDA, PAT, Segment)
├── report_generator.py  # ReportLab 3-page PDF builder
├── requirements.txt
├── static/
│   └── index.html       # Frontend UI
└── README.md
```

## Report Structure (3 Pages)

| Page | Content |
|------|---------|
| **1** | Header · Sidebar (stock metadata, shareholding, price performance) · Headline · Highlights · Outlook & Valuation · Summary Financials · Quarterly Financials |
| **2** | Extended Highlights · 4 Charts (Revenue / EBITDA / PAT / Segment) · Change in Estimates |
| **3** | P&L (5-year) · Balance Sheet · Cashflow · Key Ratios · Disclaimer |

## Where Fields Are Defined

- **`extractor.py`** — `_NUMBERS_SCHEMA` dict defines every field the LLM extracts
- **`report_generator.py`** — `_build_sidebar`, `_build_main`, `_build_page2`, `_build_page3` map fields to PDF layout

## Supported Input Formats

- **PDF** — earnings reports, investor presentations, quarterly results
- **CSV** — financial data tables
- **TXT** — plain text financial summaries

## API Key

OpenRouter key is set in `extractor.py`:
```python
OPENROUTER_API_KEY = "your-key-here"
```
