"""Reproducible PDF forensic investigation report generator using ReportLab."""

from pathlib import Path
from datetime import datetime, timezone
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

from app.config import settings
from app.database.models import Case


def generate_case_pdf_report(case: Case) -> Path:
    """Build a structured, reproducible forensic PDF report for a case."""
    settings.ensure_directories()
    out_path = settings.reports_dir / f"{case.id}_report.pdf"
    doc = SimpleDocTemplate(str(out_path), pagesize=LETTER)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("DEEPSHIELD — DIGITAL FORENSIC INVESTIGATION REPORT", styles["Title"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"<b>Case ID:</b> {case.id}", styles["Normal"]))
    story.append(Paragraph(f"<b>Title:</b> {case.title}", styles["Normal"]))
    story.append(Paragraph(f"<b>Investigator:</b> {case.investigator}", styles["Normal"]))
    story.append(
        Paragraph(
            f"<b>Generated (UTC):</b> {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
            styles["Normal"],
        )
    )
    if case.notes:
        story.append(Paragraph(f"<b>Investigator Notes:</b> {case.notes}", styles["Normal"]))
    story.append(Spacer(1, 14))

    for ev in case.evidence_files:
        story.append(Paragraph(f"Evidence: {ev.id} ({ev.original_filename})", styles["Heading2"]))
        ev_rows = [
            ["Media Type", ev.media_type],
            ["Detected Format", ev.detected_format],
            ["Size (bytes)", str(ev.size_bytes)],
            ["SHA-256", ev.sha256_hash],
            ["C2PA Provenance", ev.provenance_json.get("summary", "N/A")],
        ]
        t = Table(ev_rows, colWidths=[130, 390])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8EEF5")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                ]
            )
        )
        story.append(t)
        story.append(Spacer(1, 10))

        for job in ev.analysis_jobs:
            story.append(
                Paragraph(
                    f"Analysis Job {job.id} [{job.modality.upper()}] — {job.overall_label}",
                    styles["Heading3"],
                )
            )
            story.append(Paragraph(f"<b>Summary:</b> {job.summary}", styles["Normal"]))
            story.append(Paragraph(f"<b>Limitations:</b> {job.limitations}", styles["Normal"]))
            if job.model_runs:
                mr_rows = [["Model", "Version", "Raw", "Calibrated", "Reliability"]]
                for mr in job.model_runs:
                    mr_rows.append(
                        [
                            mr.model_name,
                            mr.model_version,
                            f"{mr.raw_score:.3f}",
                            f"{mr.calibrated_score:.3f}",
                            f"{mr.reliability:.2f}",
                        ]
                    )
                mt = Table(mr_rows, colWidths=[160, 70, 70, 80, 80])
                mt.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F2942")),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                            ("FONTSIZE", (0, 0), (-1, -1), 8),
                        ]
                    )
                )
                story.append(Spacer(1, 6))
                story.append(mt)
            story.append(Spacer(1, 12))

    doc.build(story)
    return out_path
