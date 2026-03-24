# Spend Intelligence Agent

An AI-powered tool that analyzes enterprise procurement data to find cost leakage, detect anomalies, and recommend corrective actions with quantifiable savings.

## What does it do?

Most enterprise dashboards just show you numbers. This tool goes further - it actively hunts for problems in your spend data and tells you exactly how much money you can save.

It catches three types of issues:

1. **Duplicate Payments** - Same vendor, same amount, same date = probably paid twice
2. **Spending Anomalies** - Unusually high transactions that need investigation
3. **Overpriced Vendors** - Vendors charging significantly more than average

## How it works

```mermaid
flowchart TB
    subgraph INPUT["Data Ingestion"]
        A[CSV Upload] --> B[Data Validation]
        B --> C[Data Cleaning]
    end

    subgraph PROCESS["Processing Layer"]
        C --> D[Duplicate Detection]
        C --> E[Anomaly Detection<br/>Z-Score Method]
        C --> F[Vendor Price Analysis]
    end

    subgraph INTELLIGENCE["Intelligence Layer"]
        D --> G[Issue Classification]
        E --> G
        F --> G
        G --> H[Savings Calculator]
        H --> I[Recommendation Engine]
    end

    subgraph OUTPUT["Output Layer"]
        I --> J[Risk Alerts]
        I --> K[Savings Report]
        I --> L[Action Items]
        J --> M[Streamlit Dashboard]
        K --> M
        L --> M
    end
```

## Features

- **File Upload**: Drag and drop CSV files or use the sample dataset
- **Instant Analysis**: All detection runs automatically once you upload
- **Clear Alerts**: Color-coded risk indicators (red/orange/green)
- **Savings Breakdown**: See exactly where money is being lost
- **Actionable Recommendations**: Not just "there's a problem" but "here's what to do"

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Streamlit |
| Data Processing | Pandas |
| Statistical Analysis | NumPy, SciPy |
| Anomaly Detection | Z-Score method |

## Project Structure

```
spend-intelligence-agent/
├── app.py                 # Streamlit dashboard
├── analyzer.py            # Core detection logic
├── utils.py               # Helper functions
├── data/
│   └── enterprise_spend.csv   # Sample dataset
├── requirements.txt
└── README.md
```

## Installation

1. Clone or download this folder

2. Create a virtual environment (optional but recommended)
```bash
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Run the app
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## CSV Format

Your CSV file needs these columns:

| Column | Type | Example |
|--------|------|---------|
| invoice_id | string | INV001 |
| vendor | string | TechSupplies Co |
| category | string | IT Equipment |
| amount | number | 45000 |
| date | date | 2024-01-15 |

## Sample Output

When you run the analysis, you'll see:

**Summary Metrics**
- Total Transactions: 40
- Total Spend: ₹21,43,500
- Issues Found: 6

**Risk Alerts**
- 3 Duplicate Invoices (₹99,500 at risk)
- 3 Spending Anomalies (₹9,20,000 flagged)

**Estimated Savings: ₹3,75,500**

## How the Detection Works

### Duplicate Detection
Finds rows where vendor name + amount + date are exactly the same. Simple but effective - catches accidental double payments.

### Anomaly Detection
Uses Z-score (standard deviation method). If a transaction is more than 2.5 standard deviations above the mean, it gets flagged. No black-box ML here - straightforward statistics.

### Vendor Analysis
Calculates average spend per vendor and compares to overall average. Vendors charging 50%+ more get flagged for contract renegotiation.

## Demo Flow (2-3 minutes)

1. **Upload** - Show the file upload and use sample data
2. **Overview** - Walk through summary metrics and date range
3. **Alerts** - Highlight the red/orange alerts, explain what each means
4. **Deep Dive** - Click through tabs to show duplicate invoices and anomalies
5. **Savings** - Show the total savings opportunity with breakdown
6. **Recommendations** - Read through the action items

## Limitations

- Works with CSV only (no Excel or database connections yet)
- Duplicate detection is exact match (doesn't catch "almost duplicates")
- Anomaly threshold is fixed at 2.5 std devs (might need tuning for your data)
- No historical trend analysis (single snapshot only)

## Future Improvements

- [ ] Add Excel file support
- [ ] Connect to databases directly
- [ ] Fuzzy matching for "near-duplicate" detection
- [ ] Category-wise anomaly detection (separate thresholds per category)
- [ ] Historical trend charts
- [ ] Export findings to PDF report
- [ ] Email alerts for critical issues

## License

MIT - use it however you want.

---

Built for enterprise cost optimization. Questions? Open an issue.
