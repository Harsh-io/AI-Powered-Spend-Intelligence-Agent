# Spend Intelligence Agent

An AI-powered tool that analyzes enterprise procurement data to find cost leakage, detect anomalies, and recommend corrective actions with quantifiable savings.

---

## 🎯 What Does It Do?

Most enterprise dashboards merely display numbers. This tool goes further—actively hunting for financial issues within your spend data and calculating precise potential savings.

It catches three core types of procurement issues:

1. **Duplicate Payments** — Identifies identical vendor names, amounts, and dates indicating potential accidental double-payouts.
2. **Spending Anomalies** — Pinpoints unusually high transactions requiring immediate internal audits.
3. **Overpriced Vendors** — Flags suppliers charging significantly higher than category averages for renegotiation.

---

## 🏗️ Architecture & Processing Pipeline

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

---

## ✨ Key Features

* **Drag-and-Drop Ingestion**: Upload custom CSV files or instantly test with the pre-loaded sample dataset.
* **Instant Automated Analysis**: Executes detection algorithms immediately upon file upload.
* **Visual Risk Indicators**: Intuitive color-coded alerts (Red, Orange, Green) based on severity.
* **Granular Savings Breakdown**: Clear metrics revealing precisely where funds leak.
* **Actionable Recommendations**: Clear strategic insights outlining direct steps for financial recovery.

---

## 🛠️ Tech Stack

| Component | Technology |
| --- | --- |
| **Frontend Dashboard** | Streamlit |
| **Data Manipulation** | Pandas |
| **Statistical Analysis** | NumPy, SciPy |
| **Anomaly Engine** | Z-Score Statistical Method |

---

## 📂 Project Structure

```text
spend-intelligence-agent/
├── app.py                   # Streamlit interactive dashboard
├── analyzer.py              # Core detection logic & algorithms
├── utils.py                 # Helper functions & data validators
├── data/
│   └── enterprise_spend.csv # Sample enterprise dataset
├── requirements.txt         # Project dependencies
└── README.md                # Documentation

```

---

## 🚀 Getting Started

### Prerequisites

* Python 3.8+ installed on your system.

### Installation Steps

1. **Clone or download** the repository folder.
2. **Create a virtual environment** (recommended):
```bash
python -m venv venv
source venv/bin/activate    # On Windows: venv\Scripts\activate

```


3. **Install dependencies**:
```bash
pip install -r requirements.txt

```


4. **Run the application**:
```bash
streamlit run app.py

```


*The application will automatically open in your browser at `http://localhost:8501`.*

---

## 📊 Required CSV Format

Ensure your uploaded CSV contains the following exact column structures:

| Column Name | Data Type | Example Value |
| --- | --- | --- |
| `invoice_id` | String | `INV001` |
| `vendor` | String | `TechSupplies Co` |
| `category` | String | `IT Equipment` |
| `amount` | Number | `45000` |
| `date` | Date (YYYY-MM-DD) | `2024-01-15` |

---

## 📈 Sample Output Overview

Running the analysis renders clean analytical metrics:

* **Summary Metrics**: Total Transactions (`40`), Total Spend (`₹21,43,500`), Issues Found (`6`)
* **Risk Alerts**: 3 Duplicate Invoices (`₹99,500` at risk) & 3 Spending Anomalies (`₹9,20,000` flagged)
* **Estimated Savings Potential**: **`₹3,75,500`**

---

## 🔍 How the Detection Engine Works

* **Duplicate Detection**: Performs exact-match evaluations querying rows where `vendor name + amount + date` match identically.
* **Anomaly Detection**: Leverages the **Z-score standard deviation method**. Transactions exceeding 2.5 standard deviations above the population mean are automatically flagged.
* **Vendor Price Analysis**: Computes average spends per vendor and contrasts them against overall portfolio averages, flagging deviations greater than 50%.

---

## ⏱️ Quick Demo Flow (2–3 Minutes)

1. **Upload**: Demonstrate file uploading or load the built-in sample dataset.
2. **Overview**: Walk stakeholders through top-level summary metrics and date parameters.
3. **Alerts**: Highlight high-priority red/orange indicators.
4. **Deep Dive**: Navigate tabs to show specific duplicate invoices and anomalies.
5. **Impact**: Point directly to the aggregate savings opportunity.
6. **Action Items**: Read through generated operational recommendations.

---

## ⚠️ Limitations

* Supports CSV inputs only (Direct database and Excel workbook connectors are not yet active).
* Duplicate detection requires strict exact-match attributes (fuzzy/near-duplicate string matches are excluded in this version).
* Anomaly threshold is statically configured at a 2.5 standard deviation cutoff.

---

## 🔮 Future Improvements

* [ ] Add direct Microsoft Excel (`.xlsx`) file support
* [ ] Direct database connection adapters (PostgreSQL / Snowflake)
* [ ] Implement fuzzy matching algorithms for near-duplicate invoice discovery
* [ ] Category-specific dynamic anomaly threshold tuning
* [ ] Historical trend tracking visualizations
* [ ] One-click PDF audit report export functionality
* [ ] Automated email alerting for critical risk discoveries

---

## 📄 License

Distributed under the **MIT License**. Feel free to modify and use it for enterprise cost optimization. Questions or suggestions? Feel free to open an issue!

Feel free to contribute !!