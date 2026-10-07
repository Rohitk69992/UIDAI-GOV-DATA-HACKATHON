# National Aadhaar Governance Risk Dashboard (UIDAI Data Hackathon)

> An end-to-end policy analytics and operational decision-support system analyzing 1,006,029 Aadhaar activity records to detect demographic anomalies, quantify policy stress, and automate intervention queues across Indian states and districts.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-Express-3F4F75?style=flat&logo=plotly&logoColor=white)](https://plotly.com/)
[![Pandas](https://img.shields.io/badge/Pandas-DataAnalysis-150458?style=flat&logo=pandas&logoColor=white)](https://pandas.pydata.org/)

[Repository](https://github.com/Rohitk69992/UIDAI-GOV-DATA-HACKATHON) • [Architecture](#system-architecture) • [Analytics Pipeline](#data--analytics-pipeline) • [Dashboard Features](#dashboard-capabilities) • [Quickstart](#installation--execution)

---

## Overview

The Unique Identification Authority of India (UIDAI) manages the world's largest biometric identity system. Ensuring continuous service delivery across 750+ districts requires monitoring millions of enrolments and mandatory demographic/biometric updates (such as childhood mandatory updates at ages 5 and 15). Disproportionate surges or localized deficits in specific age demographics can indicate center supply bottlenecks, sudden migration shifts, or procedural backlog.

This project was developed for the **UIDAI Government Data Hackathon**. It establishes a systematic, data-driven governance framework that:
1. Ingests and processes **1,006,029 transaction records** across multiple demographic layers.
2. Identifies statistical anomalies in age-cohort distributions (infants `0–5`, school-age `5–17`, and adults `18+`).
3. Formulates a continuous **Policy Stress Score ($0.0 \to 1.0$)** combining total activity volume, demographic share skewness, and anomaly severity.
4. Generates an automated **Operational Execution Queue** mapping high-stress regions to concrete administrative actions (e.g., Central Task Force deployment, weekly audit cycles, and infrastructure staffing surges).
5. Serves an interactive **National Governance Dashboard** via Streamlit and Plotly with interactive choropleth GIS mapping.

---

## Key Features

- **1M+ Cohort Ingestion & Batch Processing:** Scalable analysis of 1,006,029 records structured across chunked execution notebooks (`0–500k`, `500k–1M`, `1M–1.006M`, and consolidated analysis).
- **Demographic Disproportionality Scoring:** Feature engineering measuring child share (`(age_0_5 + age_5_17) / total`) vs. adult share to flag extreme child-dominant anomalies.
- **Hierarchical Governance Risk Taxonomy:**
  - **State Level:** Categorization into *Critical State*, *Preventive Intervention*, and *Routine Monitoring* based on aggregated policy stress metrics.
  - **District Level:** Action classification into *Immediate Intervention*, *Preventive Intervention*, and *Routine Monitoring*.
- **Interactive Choropleth GIS Mapping:** Real-time India geospatial visualization powered by GeoJSON boundary data and Plotly Express.
- **Actionable Execution Queue:** Converts statistical findings into concrete administrative directives with assigned review horizons, target reduction percentages, and resource load indices.

---

## System Architecture

```mermaid
flowchart TD
    subgraph DataIngestion["Data Ingestion & Batching"]
        A["UIDAI Public Data Cohort\n(1,006,029 Records)"]
        B["Chunked Processing Notebooks\n(adhaar_0_5lakhs / 5lakhs_10lakhs / 10lakhs_1006029)"]
        A --> B
    end

    subgraph FeaturePipeline["Feature Engineering & Anomaly Detection"]
        C["Consolidated Pipeline\nadhaar_0_1006029.ipynb"]
        D["Demographic Share Calculation\n(child_share, adult_share, log_activity)"]
        E["Anomaly Scoring Engine\n(Skew detection & risk probability)"]
        B --> C
        C --> D
        D --> E
    end

    subgraph OutputDatasets["Analytical Data Artifacts"]
        F[("district_strategy.csv\nDistrict stress & intervention tier")]
        G[("state_strategy.csv\nState aggregation & critical status")]
        H[("execution_queue.csv\nTask force & policy action directives")]
        E --> F
        E --> G
        E --> H
    end

    subgraph PresentationLayer["National Governance Dashboard"]
        I["dashboard.py\n(Streamlit Application)"]
        J["Interactive India Choropleth\n(Plotly Express + GeoJSON)"]
        K["Executive KPI Metrics &\nAction Queue Tables"]
        F --> I
        G --> I
        H --> I
        I --> J
        I --> K
    end
```

---

## Data & Analytics Pipeline

### 1. Ingestion & Preprocessing
The primary raw dataset captures transaction activity partitioned by state, district, and age brackets:
- `age_0_5`: Initial infant enrolments.
- `age_5_17`: Mandatory biometric updates for minors (mandated at age 5 and age 15).
- `age_18_greater`: Adult updates, address modifications, and enrolments.

### 2. Feature Engineering
- **Activity Scale Normalization:** $\text{log\_total\_activity} = \ln(\text{total\_activity} + 1)$ to normalize extreme variations between rural and dense metropolitan districts.
- **Child Activity Ratio:** $\text{child\_share} = \frac{\text{age\_0\_5} + \text{age\_5\_17}}{\text{total\_activity}}$
- **Adult Activity Ratio:** $\text{adult\_share} = \frac{\text{age\_18\_greater}}{\text{total\_activity}}$
- **Demographic Discrepancy Flagging:** Detecting extreme deviation where child updates exceed 95% of district throughput, exposing severe backlogs or center-level irregularities.

### 3. Policy Stress Formulation
The composite policy stress score is calculated by combining normalized log volume with extreme demographic variance:
$$\text{Policy Stress} \in [0.0, 1.0]$$
Districts exceeding critical stress thresholds are labeled for **Immediate Intervention**, while moderate outliers are flagged for **Preventive Intervention**.

---

## Strategy & Execution Queue Schema

The pipeline produces three core analytical outputs ingested by the executive dashboard:

### 1. `district_strategy.csv`
Contains granular metrics across all analyzed districts:
- `total_activity`, `child_share`, `adult_share`
- `anomaly_score`, `anomaly_type` (e.g. *Extreme child-dominant anomaly*)
- `risk_probability`, `policy_stress_score`
- `intervention_category` (*Immediate Intervention*, *Preventive Intervention*, *Routine Monitoring*)

### 2. `state_strategy.csv`
State-level rollups aggregating district interventions:
- `total_districts`, `immediate_interventions`, `preventive_interventions`, `routine_monitoring`
- `avg_policy_stress`, `max_policy_stress`
- `state_risk_category` (*Critical State*, etc.)

### 3. `execution_queue.csv`
Actionable administrative directives for high-risk jurisdictions:
- `execution_mode`: e.g. *Central Task Force*, *State Directorate Oversight*
- `audit_frequency`: e.g. *Weekly*, *Bi-weekly*, *Monthly*
- `policy_action`: e.g. *Immediate infra + staffing surge*, *Targeted mobile enrolment vans*
- `resource_load_index`: Relative capacity demand ($0 \to 100$)
- `target_reduction_pct`: Target percentage reduction in critical stress (e.g. 30%)
- `review_horizon_days`: Scheduled re-evaluation window (e.g. 30 days)

---

## Dashboard Capabilities

The dashboard ([`dashboard.py`](dashboard.py)) provides administrative decision-makers with a real-time, interactive interface:

- **Executive KPI Row:** Immediate visibility into Total States, Critical States, High-Risk Districts, and Required Escalations.
- **Interactive Geospatial Visualization:** Choropleth map mapping state policy stress with automated name normalization matching official GeoJSON state boundaries.
- **District Triage Breakdown:** Searchable and filterable views showing the top districts by policy stress score and demographic skew.
- **Operational Action Matrix:** Direct oversight of the execution queue specifying audit schedules and intervention modes.

---

## Project Structure

```bash
UIDAI-GOV-DATA-HACKATHON/
├── adhaar_0_5lakhs.ipynb          # Batch analysis: records 0 to 500,000
├── adhaar_5lakhs_10lakhs.ipynb    # Batch analysis: records 500,000 to 1,000,000
├── adhaar_10lakhs_1006029.ipynb   # Batch analysis: records 1,000,000 to 1,006,029
├── adhaar_0_1006029.ipynb        # Consolidated 1.006M cohort pipeline & feature engineering
├── dashboard.py                   # Streamlit + Plotly interactive governance dashboard
├── district_strategy.csv          # District-level risk indicators and intervention tiers
├── state_strategy.csv             # State-level aggregations and policy stress classifications
├── execution_queue.csv            # Operational dispatch, audit frequencies, and action directives
├── state_activity_summary.csv     # Total volume rollups per state
└── state_activity_percentage.csv  # Demographic percentage distributions per state
```

---

## Installation & Execution

### Prerequisites
- Python 3.10 or higher
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/Rohitk69992/UIDAI-GOV-DATA-HACKATHON.git
cd UIDAI-GOV-DATA-HACKATHON
```

### 2. Create and Activate Virtual Environment
```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install streamlit plotly pandas requests
```

### 4. Launch the Dashboard
```bash
streamlit run dashboard.py
```
Access the application in your browser at `http://localhost:8501`.

---

## Technical Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Primary analytics and application runtime |
| **Interactive Dashboard** | Streamlit | Web application layout and dynamic reactive controls |
| **Geospatial & Visualization** | Plotly Express | Interactive India choropleth and data charts |
| **Data Processing** | Pandas, NumPy | Large tabular cohort ingestion, transformations, and aggregation |
| **Boundary Resolution** | Requests, GeoJSON | External fetching of official India state boundary polygons |
| **Exploratory Analytics** | Jupyter Notebooks | Multi-phase chunked EDA and anomaly modeling |

---

## Limitations & Future Scope

- **Aggregated Data Granularity:** The dataset reflects time-aggregated update volumes without fine-grained temporal timestamps, limiting time-series forecasting.
- **Policy Threshold Tuning:** Policy stress scores are heuristic-driven based on observed distribution skews; future iterations can incorporate supervised feedback from field audit outcomes.
- **Live API Integration:** The dashboard currently reads precomputed analytical CSVs generated by the notebook pipeline; a production deployment would link directly to UIDAI data warehouse pipelines via automated scheduled jobs.

---

## Author

**Rohit K.**  
*AI & Data Science Student*  
GitHub: [@Rohitk69992](https://github.com/Rohitk69992)
