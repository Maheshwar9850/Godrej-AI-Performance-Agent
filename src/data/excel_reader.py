from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RawSheet:
    workbook: str
    sheet: str
    dataframe: pd.DataFrame


def _clean_header(value: object) -> str:
    text = "" if value is None else str(value).strip()
    return " ".join(text.split())


def detect_header_row(path: Path, sheet_name: str, max_scan_rows: int = 15) -> int | None:
    workbook = load_workbook(path, read_only=True, data_only=True)
    worksheet = workbook[sheet_name]
    best_index: int | None = None
    best_score = -1
    header_keywords = {
        "project", "month", "tower", "unit", "customer", "milestone", "activity",
        "target", "amount", "date", "owner", "delay", "cost",
    }
    for index, row in enumerate(worksheet.iter_rows(values_only=True), start=0):
        if index >= max_scan_rows:
            break
        values = [_clean_header(cell) for cell in row if _clean_header(cell)]
        if len(values) < 3:
            continue
        keyword_score = sum(
            any(keyword in value.lower() for keyword in header_keywords)
            for value in values
        )
        score = len(values) + (keyword_score * 3)
        if score > best_score:
            best_index = index
            best_score = score
    return best_index


def read_workbook(path: Path) -> list[RawSheet]:
    sheets: list[RawSheet] = []
    workbook = load_workbook(path, read_only=True, data_only=True)
    for sheet_name in workbook.sheetnames:
        if sheet_name.lower().startswith("readme") or sheet_name.lower() == "lookup":
            continue
        header_row = detect_header_row(path, sheet_name)
        if header_row is None:
            logger.warning("No tabular header detected in %s / %s", path.name, sheet_name)
            continue
        df = pd.read_excel(path, sheet_name=sheet_name, header=header_row, engine="openpyxl")
        df = df.dropna(how="all")
        df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]
        df.columns = [_clean_header(column) for column in df.columns]
        df = df.dropna(axis=1, how="all")
        if df.empty:
            logger.warning("Empty sheet skipped: %s / %s", path.name, sheet_name)
            continue
        sheets.append(RawSheet(workbook=path.name, sheet=sheet_name, dataframe=df))
        logger.info("Loaded %s / %s with %s rows", path.name, sheet_name, len(df))
    return sheets


def read_input_directory(input_dir: Path) -> list[RawSheet]:
    excel_files = sorted(input_dir.glob("*.xlsx"))
    if not excel_files:
        raise FileNotFoundError(f"No .xlsx files found in {input_dir}")
    sheets: list[RawSheet] = []
    for path in excel_files:
        sheets.extend(read_workbook(path))
    return sheets

