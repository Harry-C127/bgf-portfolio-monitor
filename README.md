[BGF_README.md](https://github.com/user-attachments/files/29898301/BGF_README.md)
# BGF Portfolio Health Monitor

An AI-powered dashboard that monitors the financial health of BGF's 400+ portfolio companies using real-time Companies House data, with natural language annual report analysis via OCR and RAG.

**Live Demo**: [bgf-portfolio-monitor.streamlit.app](https://bgf-portfolio-monitor.streamlit.app)

---

## What it does

- Automatically scrapes BGF's portfolio from their website (WordPress REST API)
- Matches each company to Companies House registration data
- Pulls financial health indicators for all matched companies
- Calculates a 0-100 health score based on 6 risk factors
- Displays everything in an interactive dashboard with filters and alerts
- Analyses annual report PDFs using OCR + RAG for deep-dive investigation

---

## The Problem it Solves

BGF has 400+ active portfolio companies across 15 UK offices. Investment managers cannot manually monitor every company's filing status, director changes, and debt position simultaneously. This tool provides an automated early warning system — flagging companies showing distress signals before problems escalate.

---

## Health Score Methodology

Each company is scored 0-100 based on six indicators:

| Indicator | Weight | Source |
|---|---|---|
| Company status (dissolved/closed) | -40 to -50 pts | Companies House |
| Accounts overdue | -25 pts | Companies House |
| Confirmation statement overdue | -15 pts | Companies House |
| Last accounts filing age | -10 to -20 pts | Companies House |
| Director resignations (12 months) | -10 to -20 pts | Companies House Officers API |
| Outstanding charges/debt | -5 to -15 pts | Companies House Charges API |

**Risk categories:**
- 🟢 Low Risk: score ≥ 75
- 🟡 Medium Risk: score 50-74
- 🔴 High Risk: score < 50

---

## Annual Report RAG Analysis

For flagged companies, the system downloads their latest annual accounts from Companies House, runs OCR (Tesseract) on scanned PDF filings, and builds a FAISS vector index for natural language Q&A via GPT-3.5-turbo.

**Example — OrganOx 2024 Annual Report:**
- "What is OrganOx's revenue?" → £55.2 million
- "Who are the directors?" → Full board list extracted
- "What did management say about the future?" → Going concern commentary

---

## Tech Stack

| Component | Technology |
|---|---|
| Data collection | WordPress REST API, Companies House REST API |
| Company matching | Python difflib SequenceMatcher |
| OCR | Tesseract 5.5 + pdf2image + poppler |
| RAG pipeline | LangChain + OpenAI embeddings + FAISS |
| Answer generation | GPT-3.5-turbo |
| Dashboard | Streamlit + Plotly |
| Deployment | Streamlit Cloud |

---

## Key Findings

- 399 BGF portfolio companies identified from public website
- 343 matched to Companies House with high confidence (86%)
- 320 active, 20 dissolved, 1 closed
- 11 companies with overdue accounts
- 15 companies with overdue confirmation statements
- 27 high risk, 50 medium risk, 266 low risk
- Average portfolio health score: 77.2/100

---

## Limitations

- **Overseas companies**: BR-prefix companies (overseas branch registrations) may incorrectly show as "closed" — the UK branch may be closed while the parent company trades actively
- **Dissolved ≠ failed**: Many dissolved companies are successful BGF exits where the acquired entity was wound down post-acquisition
- **Data reliability**: Company matching uses fuzzy string matching — 37 medium confidence and 7 low confidence matches may be incorrect
- **OCR quality**: Scanned annual report PDFs produce imperfect text extraction, affecting RAG answer quality
- **Production RAG**: OCR processing time (10-15 mins per document) makes real-time deployment impractical without GPU infrastructure

---

## Project Structure

```
├── app.py                          # Streamlit dashboard
├── requirements.txt
├── data/
│   ├── bgf_portfolio.csv           # 399 BGF companies
│   ├── bgf_companies_matched.csv   # Companies House matches
│   └── bgf_health_scores.csv       # Health scores + flags
└── notebooks/
    ├── 01_data_collection.ipynb    # BGF scraping + CH matching
    └── 02_financial_data.ipynb     # Health scoring + RAG pipeline
```

---

## Author

Harry Canning — BSc Mathematics & Physics, University of Manchester
