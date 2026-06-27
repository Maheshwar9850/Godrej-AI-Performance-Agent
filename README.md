<div align="center">
  
# 🏢 Godrej AI Site Performance Agent

[![Python](https://img.shields.io/badge/Python-3.13+-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-2.2+-150458.svg?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.36+-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Agentic%20AI-000000.svg)](https://python.langchain.com/docs/langgraph)
[![Gemini](https://img.shields.io/badge/Gemini-1.5%20Flash-4285F4.svg?logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/)
[![Pytest](https://img.shields.io/badge/Pytest-Passing-brightgreen.svg?logo=pytest&logoColor=white)](https://pytest.org/)

An enterprise-grade, multi-agent AI system designed to automate month-end site performance reviews, cash-flow analysis, and leadership reporting.

</div>

---

## 🌟 Overview

The **Godrej AI Site Performance Agent** is a robust workflow designed to ingest raw operational Excel files, deterministically calculate critical KPIs (Sales, Collections, Construction, Cash Flow), apply strict business rules, and leverage **LangGraph & Google Gemini** to generate leadership-ready narratives and draft action-oriented communications.

### Key Features
- **Deterministic Math:** All financial and percentage calculations are handled by Pandas, ensuring 100% accuracy without AI hallucinations.
- **Agentic Workflow:** Utilizes a Pydantic-typed LangGraph state machine with specialized agents (`data_validation_agent`, `cash_flow_agent`, etc.).
- **Human-in-the-Loop (HITL):** Automatically pauses execution to request CLI approval from a human operator if high-severity data anomalies are detected.
- **Multi-Format Output:** Generates a Master Excel workbook, polished PDF summaries, Markdown notes, and an interactive Streamlit dashboard.

---

## 🚀 Quick Start

### 1. Installation
Clone the repository and install the dependencies:
```bash
git clone https://github.com/YourUsername/Godrej-AI-Performance-Agent.git
cd Godrej-AI-Performance-Agent
pip install -r requirements.txt
```

### 2. Configuration
Copy the example environment file and add your Gemini API key (optional for demo fallback):
```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here
```

### 3. Run the Core Pipeline
To execute the data ingestion, business rules, and AI narrative generation:
```bash
python main.py
```
*(Note: If the agent detects missing or conflicting data, it will pause and prompt you to type `approve` before generating final outputs).*

### 4. Launch the Dashboard
To visualize the generated risks, cash flow, and actions interactively:
```bash
streamlit run dashboard/app.py
```

---

## 📂 Architecture & Folder Structure

```text
├── input/                  # Place raw Excel files here
├── output/                 # Master Excel reports generated here
├── reports/                # PDF and Markdown leadership summaries
├── docs/                   # Contains the HTML Architecture Slide presentation
├── dashboard/              # Streamlit interactive web application
├── src/
│   ├── agents/             # LangGraph nodes and HITL routing logic
│   ├── business_rules/     # Configurable business logic engine
│   ├── data/               # Ingestion, cleaning, and Pydantic validation
│   ├── llm/                # Gemini client and prompt templates
│   ├── models/             # Pydantic schemas (State, RiskRecord)
│   ├── reports/            # Excel, PDF, and Markdown generators
│   ├── services/           # KPI calculation services (Master Dataframe)
│   └── workflows/          # LangGraph state machine compilation
└── tests/                  # Pytest unit tests for business rules & cleaning
```

---

## 📊 Generated Deliverables

After running `main.py`, the system generates all deliverables required by leadership:
1. **`output/site_performance_reports.xlsx`**: Master workbook containing the combined Master Dataframe, Cash Flow Report, and Owner Action Plans.
2. **`reports/month_end_summary.pdf`**: A formatted, polished PDF document containing the Key Metrics Overview and AI Narrative.
3. **`reports/leadership_summary.md`**: A quick-read Markdown version of the summary.
4. **`docs/Architecture_Slide.html`**: A 1-slide interactive presentation explaining the process flow and AI usage via Mermaid diagrams.

---

## 📝 Process Note (Assumptions, Limitations & Dependencies)

### Assumptions
- **Input Data Format:** The system assumes the input Excel files will maintain the same schema and column names (e.g., `project_name`, `customer_code`, `milestone`) as provided in the sample dataset.
- **Deterministic Math:** We assume that all numerical tracking and percentage calculations must be 100% accurate, which is why AI is only used for narrative synthesis and never for calculation.
- **LLM Fallback:** The workflow assumes that business must proceed even if the AI API is down, utilizing a deterministic fallback string for the narrative if no API key is provided.

### Limitations
- **File Types:** The ingestion pipeline is currently hardcoded to process `.xlsx` files. Other formats (like `.csv` or `.xls`) would require a minor tweak in `excel_reader.py`.
- **Streamlit Deployment:** The dashboard is currently set up to run locally. If the leadership team wants a hosted version, it must be deployed to a cloud provider (e.g., Streamlit Community Cloud or AWS).

### Dependencies
This project relies on several key external libraries (listed in `requirements.txt`):
- `pandas` and `numpy` for data ingestion, cleaning, and metric calculations.
- `langchain` and `langgraph` for orchestrating the multi-agent AI workflow.
- `google-genai` for the Gemini LLM integration.
- `streamlit` and `plotly` for the interactive dashboard and visualizations.
- `pydantic` for strict typing and enterprise-grade state management.
- `pytest` for automated unit testing.
