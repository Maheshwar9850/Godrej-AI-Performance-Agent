from __future__ import annotations

from pathlib import Path
from textwrap import wrap


def write_pdf_summary(path: Path, state: dict) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    risk_summary = state.get("risk_summary", {})
    cash = state.get("cash_flow_summary", {})
    
    stream_lines = [
        "0.2 0.2 0.2 RG 1 w 30 30 535 782 re S",  # Page border
        "0.92 0.95 0.98 rg",                      # Light blue header fill
        "30 740 535 72 re f",                     # Header box
        "0 0 0 rg",                               # Text color black
        "BT",
        "/F2 20 Tf",
        "45 770 Td",
        "(Month-End Site Performance & Cash Flow Review) Tj",
        "ET",
        "BT",
        "/F1 12 Tf",
        "45 710 Td",
        "18 TL",
    ]
    
    lines = [
        f"Key Metrics Overview",
        f"----------------------------------------",
        f"Total risks: {risk_summary.get('total_risks', 0)}",
        f"Red risks: {risk_summary.get('red_risks', 0)}",
        f"Amber risks: {risk_summary.get('amber_risks', 0)}",
        f"Net cash flow: {cash.get('net_cash_flow_cr', 0):.2f} Cr",
        f"Variance vs AOP: {cash.get('variance_vs_aop_cr', 0):.2f} Cr",
        "",
        "Leadership Narrative",
        "----------------------------------------",
    ]
    
    for paragraph in str(state.get("leadership_summary", "Pending human review.")).splitlines():
        lines.extend(wrap(paragraph, width=90) or [""])
        
    escaped_lines = [
        line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        for line in lines[:45]
    ]
    
    for index, line in enumerate(escaped_lines):
        if "Key Metrics" in line or "Leadership Narrative" in line:
            stream_lines.append("/F2 14 Tf")
        elif "---" in line:
            stream_lines.append("/F1 12 Tf")
            
        command = f"({line}) Tj" if index == 0 else f"T* ({line}) Tj"
        stream_lines.append(command)
        
        if "---" in line:
            stream_lines.append("/F1 11 Tf") # switch to smaller text after separator

    stream_lines.append("ET")
    stream = "\n".join(stream_lines).encode("latin-1", errors="replace")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n".encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")
    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    path.write_bytes(bytes(pdf))
    return str(path)
