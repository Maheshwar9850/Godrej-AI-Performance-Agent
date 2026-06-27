from __future__ import annotations

from pathlib import Path


def write_architecture_docs(path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        """# Architecture And Workflow Diagrams

## Architecture Slide

```mermaid
flowchart LR
    Input["Excel Inputs"] --> Ingestion["Dynamic Excel Ingestion"]
    Ingestion --> Validation["Schema And Data Quality Validation"]
    Validation --> Cleaning["Cleaning And Normalization"]
    Cleaning --> KPIs["Deterministic KPI Services"]
    KPIs --> Rules["Configurable Business Rule Engine"]
    Rules --> Graph["LangGraph Multi-Agent Workflow"]
    Graph --> Gemini["Gemini For Narrative Only"]
    Graph --> Reports["Excel, PDF, Markdown Reports"]
    Reports --> Dashboard["Streamlit Dashboard"]
```

## LangGraph Workflow

```mermaid
flowchart TD
    A["Data Validation Agent"] --> B["Business Rule Agent"]
    B --> C["Risk Detection Agent"]
    C --> D["Cash Flow Agent"]
    D --> E["Data Quality Agent"]
    E -->|"Human review required"| I["Report Generator Agent"]
    E -->|"Clean enough for AI narrative"| F["Leadership Summary Agent"]
    F --> G["Email Generator Agent"]
    G --> H["Owner Action Agent"]
    H --> I
```

## Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant ExcelReader
    participant KPIService
    participant RuleEngine
    participant LangGraph
    participant Gemini
    participant Reports
    User->>CLI: python main.py
    CLI->>ExcelReader: read input/*.xlsx
    ExcelReader->>KPIService: prepared dataframes
    KPIService->>RuleEngine: KPI tables
    RuleEngine->>LangGraph: risks and actions
    LangGraph->>Gemini: summaries and emails only
    LangGraph->>Reports: write deliverables
```

## Component Diagram

```mermaid
flowchart TB
    subgraph Data
        Reader["excel_reader.py"]
        Cleaner["cleaning.py"]
        Validator["validation.py"]
    end
    subgraph Domain
        KPI["services/kpis.py"]
        Rules["business_rules/engine.py"]
    end
    subgraph AI
        Prompts["llm/prompts.py"]
        GeminiClient["llm/gemini_client.py"]
        Workflow["workflows/site_performance_graph.py"]
    end
    subgraph Output
        Excel["reports/excel_report.py"]
        PDF["reports/pdf_report.py"]
        Streamlit["dashboard/app.py"]
    end
    Data --> Domain --> AI --> Output
```
""",
        encoding="utf-8",
    )
    return str(path)

