from __future__ import annotations

from pathlib import Path

from src.config.settings import load_settings
from src.llm.gemini_client import GeminiClient
from src.utils.logging import configure_logging
from src.workflows.site_performance_graph import build_workflow


def run() -> dict:
    settings = load_settings(Path(__file__).resolve().parent)
    configure_logging(settings.log_level)
    graph = build_workflow()
    state = {
        "settings": settings,
        "gemini": GeminiClient(settings.gemini_api_key, settings.gemini_model),
    }
    return graph.invoke(state)


if __name__ == "__main__":
    final_state = run()
    print("Pipeline complete.")
    for name, path in final_state.get("artifacts", {}).items():
        print(f"{name}: {path}")

