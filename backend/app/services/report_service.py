"""JSON and PDF report generation."""

import json
from io import BytesIO
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _pdf_cell(text: str, max_len: int = 500) -> str:
    """Escape XML/HTML for ReportLab Paragraph and bound length."""
    s = str(text or "")
    if len(s) > max_len:
        s = s[: max_len - 3] + "..."
    return escape(s, entities={'"': "&quot;", "'": "&apos;"})


def build_json_report(scan_payload: dict[str, Any]) -> bytes:
    """Serialize scan result as UTF-8 JSON bytes."""
    return json.dumps(scan_payload, indent=2, default=str).encode("utf-8")


def build_pdf_report(scan_payload: dict[str, Any]) -> bytes:
    """Build a simple PDF report using ReportLab."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, title="SecureDeploy Scan Report")
    styles = getSampleStyleSheet()
    story: list[Any] = []

    story.append(Paragraph("<b>SecureDeploy — DevSecOps Security Report</b>", styles["Title"]))
    story.append(Spacer(1, 12))

    repo_url = scan_payload.get("repo_url", "")
    repo_name = scan_payload.get("repo_name", "")
    score = scan_payload.get("security_score", 0)
    created = scan_payload.get("created_at", "")
    story.append(Paragraph(f"<b>Repository:</b> {_pdf_cell(repo_name, 200)}", styles["Normal"]))
    story.append(Paragraph(f"<b>URL:</b> {_pdf_cell(repo_url, 500)}", styles["Normal"]))
    story.append(Paragraph(f"<b>Scan date:</b> {_pdf_cell(str(created), 80)}", styles["Normal"]))
    story.append(Paragraph(f"<b>Security score:</b> {_pdf_cell(str(score), 20)}", styles["Normal"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph("<b>Severity summary</b>", styles["Heading2"]))
    summary_data = [
        ["Critical", str(scan_payload.get("critical_count", 0))],
        ["High", str(scan_payload.get("high_count", 0))],
        ["Medium", str(scan_payload.get("medium_count", 0))],
        ["Low", str(scan_payload.get("low_count", 0))],
        ["Total findings", str(scan_payload.get("total_findings", 0))],
    ]
    t1 = Table(summary_data, colWidths=[200, 80])
    t1.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f5f5f5")),
            ]
        )
    )
    story.append(t1)
    story.append(Spacer(1, 16))

    story.append(Paragraph("<b>Findings</b>", styles["Heading2"]))
    findings = scan_payload.get("findings") or []
    table_data = [["Severity", "Tool", "Title", "File", "Line", "Description", "Recommendation"]]
    for f in findings:
        table_data.append(
            [
                _pdf_cell(f.get("severity", ""), 12),
                _pdf_cell(f.get("tool", ""), 18),
                _pdf_cell(f.get("title", ""), 80),
                _pdf_cell(f.get("file_path", ""), 60),
                _pdf_cell(str(f.get("line_number") or ""), 8),
                _pdf_cell(f.get("description", ""), 220),
                _pdf_cell(f.get("recommendation", ""), 120),
            ]
        )

    if len(table_data) == 1:
        story.append(Paragraph("No findings recorded.", styles["Normal"]))
    else:
        ft = Table(
            table_data,
            repeatRows=1,
            colWidths=[48, 42, 72, 58, 22, 115, 78],
        )
        ft.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("FONTSIZE", (0, 0), (-1, -1), 6),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )
        story.append(ft)

    story.append(Spacer(1, 16))
    story.append(
        Paragraph(
            "<i>Recommendations: remediate critical and high items first; "
            "re-scan after changes. This report is generated from static analysis only.</i>",
            styles["Normal"],
        )
    )

    doc.build(story)
    return buffer.getvalue()


def scan_to_public_dict(scan_orm, findings_orm) -> dict[str, Any]:
    """Map ORM models to JSON-serializable report dict."""
    ordered = sorted(findings_orm, key=lambda f: f.id)
    return {
        "id": scan_orm.id,
        "repo_url": scan_orm.repo_url,
        "repo_name": scan_orm.repo_name,
        "security_score": scan_orm.security_score,
        "total_findings": scan_orm.total_findings,
        "critical_count": scan_orm.critical_count,
        "high_count": scan_orm.high_count,
        "medium_count": scan_orm.medium_count,
        "low_count": scan_orm.low_count,
        "created_at": scan_orm.created_at.isoformat() if scan_orm.created_at else "",
        "findings": [
            {
                "id": f"finding-{f.id}",
                "tool": f.tool,
                "severity": f.severity,
                "title": f.title,
                "description": f.description,
                "file_path": f.file_path,
                "line_number": f.line_number,
                "recommendation": f.recommendation,
            }
            for f in ordered
        ],
    }
