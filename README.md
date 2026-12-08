# ⚡ BizPulse AI

**The AI-powered business suite for Tunisian SMEs: CRM, data cleaning and e-commerce pricing in one tool.**

BizPulse AI brings three everyday business tools together in a single Streamlit app, with Gemini handling the writing, scoring and SQL. It is built around the Tunisian market: amounts in **TND (DT)**, **+216** phone numbers, Tunisian date formats, **Darija / Arabic / French** output and **WhatsApp** sharing.

🔗 **Live demo:** https://bizpulse-ai-nvzcuhvrahfsgl3k5i9dvt.streamlit.app

<!-- Add a screenshot here: ![BizPulse AI](docs/screenshot-crm.png) -->

---

## Modules

### 🤝 Smart CRM & AI Sales Assistant
- **AI lead scoring (0-100)** from a pasted client message, with a 🔥 Hot / 🟡 Warm / ❄️ Cold label and urgency level
- **Kanban pipeline** (New → Qualified → In discussion → Won) with one-click status changes
- Pipeline metrics, conversion rate, funnel and pipeline-value charts, CSV export
- **Offer and follow-up generator** in French, Arabic, Tunisian Darija or English
- **Send via WhatsApp** in one click (Tunisian numbers handled automatically)

### 📊 Smart Data Cleaner & SQL Assistant
- Upload **CSV or Excel** (handles `;` separators and Latin-1 encoding)
- **Automatic detection** of Tunisian phone numbers, dates and amounts written like `1 250,500 DT`
- Cleaning: duplicates, extra spaces, missing values, `+216 XX XXX XXX` phone format, `YYYY-MM-DD` dates, numeric amounts
- **Before / after report** listing every correction made, with CSV and Excel export
- **Natural language to SQL** (PostgreSQL, MySQL, SQL Server, SQLite) with a plain-language explanation, a warning on destructive queries and a history of recent queries

### 🛒 E-Commerce Catalog & Pricing Hub
- **Profitability simulator** in TND: cost price, shipping, VAT, target margin, **return rate** (cash on delivery) and fixed costs
- **Break-even point**, real margin on selling price and profit-vs-volume / profit-vs-margin charts
- **Product comparator**: find which product actually earns the most
- **AI product sheets** for a website, Facebook / Instagram (with local hashtags) or WhatsApp Business

---

## Tech stack

| Layer | Tools |
|---|---|
| App framework | Python, Streamlit |
| AI | Google Gemini API (`gemini-2.5-flash`) via `google-genai` |
| Data | pandas, NumPy, openpyxl |
| Deployment | Streamlit Community Cloud |

## Project structure

```
BizPulse-AI/
├── app.py                      # Layout, sidebar navigation, global styling
├── modules/
│   ├── crm_module.py           # Smart CRM & AI Sales Assistant
│   ├── data_sql_module.py      # Data Cleaner & SQL Assistant
│   └── ecommerce_module.py     # E-Commerce Pricing Hub
├── requirements.txt
└── README.md
```

## Run it locally

```bash
git clone https://github.com/<your-username>/BizPulse-AI.git
cd BizPulse-AI
pip install -r requirements.txt
```

Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey), then provide it in one of two ways:

**Option 1: environment variable**
```bash
export GEMINI_API_KEY="your-key"        # Windows PowerShell: $env:GEMINI_API_KEY="your-key"
```

**Option 2: Streamlit secrets** (create `.streamlit/secrets.toml`)
```toml
GEMINI_API_KEY = "your-key"
```

Start the app:
```bash
streamlit run app.py
```

> Never commit your API key. Add `.streamlit/secrets.toml` to `.gitignore`.

## Deploy on Streamlit Community Cloud

1. Push the repository to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io), create a new app and select `app.py`.
3. In **Settings → Secrets**, add `GEMINI_API_KEY = "your-key"`.

Without a key the app still runs: lead scoring falls back to a rule-based score, and the pricing simulator and data cleaner work normally. Only the AI text generation needs the key.

## Current limitations

- Data lives in the browser session: it resets when the page is refreshed (database storage is planned).
- No user accounts yet.

## Roadmap

- [ ] Persistent storage (Supabase / SQLite)
- [ ] User login and per-user workspaces
- [ ] PDF export of commercial offers with company logo
- [ ] Follow-up reminders for stalled leads
- [ ] "Chat with my file" mode in the Data Cleaner
- [ ] Dark mode

## Author

Built by **<Your name>** · [LinkedIn](https://www.linkedin.com/in/samira-wannassi-268651371/) · [GitHub](https://github.com/SamiraWannassi)

Feedback and ideas are welcome: open an issue.
