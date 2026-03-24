# Architecture Diagram

## Mermaid Diagram (paste in mermaid.live or GitHub README)

```mermaid
flowchart TB
    subgraph INPUT["📥 Data Ingestion Layer"]
        A[fa:fa-file-csv CSV Upload] --> B[Column Validation]
        B --> C[Data Cleaning<br/>- Normalize columns<br/>- Handle missing values<br/>- Parse dates]
    end

    subgraph PROCESS["⚙️ Processing Layer"]
        C --> D[Duplicate Detection<br/>vendor + amount + date]
        C --> E[Anomaly Detection<br/>Z-Score > 2.5]
        C --> F[Vendor Analysis<br/>Avg vs Overall]
    end

    subgraph INTELLIGENCE["🧠 Intelligence Layer"]
        D --> G{Issue Classifier}
        E --> G
        F --> G
        G --> H[Financial Impact<br/>Calculator]
        H --> I[Recommendation<br/>Engine]
    end

    subgraph OUTPUT["📊 Output Layer - Streamlit UI"]
        I --> J[Summary Metrics]
        I --> K[Risk Alerts]
        I --> L[Savings Report]
        I --> M[Action Items]
    end

    style INPUT fill:#e1f5fe
    style PROCESS fill:#fff3e0
    style INTELLIGENCE fill:#f3e5f5
    style OUTPUT fill:#e8f5e9
```

## Simple Text Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    SPEND INTELLIGENCE AGENT                          │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────┐
│  DATA INGESTION │
│  ─────────────  │
│  CSV Upload     │──────┐
│  Validation     │      │
│  Cleaning       │      │
└─────────────────┘      │
                         ▼
         ┌───────────────────────────────┐
         │      PROCESSING LAYER         │
         │  ───────────────────────────  │
         │                               │
         │  ┌─────────┐ ┌─────────┐ ┌─────────┐
         │  │Duplicate│ │Anomaly  │ │Vendor   │
         │  │Detection│ │Detection│ │Analysis │
         │  └────┬────┘ └────┬────┘ └────┬────┘
         │       │           │           │
         └───────┼───────────┼───────────┼───┘
                 │           │           │
                 ▼           ▼           ▼
         ┌───────────────────────────────┐
         │     INTELLIGENCE LAYER        │
         │  ───────────────────────────  │
         │                               │
         │  Issue Classification         │
         │         │                     │
         │         ▼                     │
         │  Savings Calculator           │
         │         │                     │
         │         ▼                     │
         │  Recommendation Engine        │
         │                               │
         └───────────────┬───────────────┘
                         │
                         ▼
         ┌───────────────────────────────┐
         │       OUTPUT LAYER            │
         │     (Streamlit UI)            │
         │  ───────────────────────────  │
         │                               │
         │  ┌─────────┐  ┌─────────────┐ │
         │  │Summary  │  │Risk Alerts  │ │
         │  │Metrics  │  │             │ │
         │  └─────────┘  └─────────────┘ │
         │                               │
         │  ┌─────────┐  ┌─────────────┐ │
         │  │Savings  │  │Recommend-   │ │
         │  │Report   │  │ations       │ │
         │  └─────────┘  └─────────────┘ │
         │                               │
         └───────────────────────────────┘
```

## Component Details

| Layer | Components | Technology |
|-------|------------|------------|
| Data Ingestion | CSV Upload, Validation, Cleaning | Pandas |
| Processing | Duplicate Detection, Anomaly Detection, Vendor Analysis | Pandas, SciPy |
| Intelligence | Issue Classification, Savings Calculator, Recommendations | Python |
| Output | Dashboard, Alerts, Reports | Streamlit |

## Data Flow

1. User uploads CSV via Streamlit file uploader
2. `utils.py` validates required columns exist
3. `utils.py` cleans data (normalize columns, parse dates)
4. `analyzer.py` runs three detection algorithms in parallel:
   - Duplicate: exact match on (vendor, amount, date)
   - Anomaly: Z-score calculation, flag if > 2.5
   - Vendor: average comparison, flag if > 50% above overall
5. Results compiled into savings report
6. Recommendations generated based on findings
7. Streamlit renders interactive dashboard
