from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    project_root: Path
    input_dir: Path
    output_dir: Path
    report_dir: Path
    log_level: str
    gemini_api_key: str | None
    gemini_model: str


def load_settings(project_root: Path | None = None) -> Settings:
    root = project_root or Path(__file__).resolve().parents[2]
    load_dotenv(root / ".env")
    return Settings(
        project_root=root,
        input_dir=(root / os.getenv("INPUT_DIR", "input")).resolve(),
        output_dir=(root / os.getenv("OUTPUT_DIR", "output")).resolve(),
        report_dir=(root / os.getenv("REPORT_DIR", "reports")).resolve(),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
    )

