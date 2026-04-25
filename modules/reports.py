"""
Report exports: CSV, Excel, and optional PDF summary.
"""

import pandas as pd
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

def export_csv(df: pd.DataFrame, filepath: str):
    df.to_csv(filepath, index=False)

def export_excel(df: pd.DataFrame, filepath: str):
    with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Logs", index=False)
        # Add a summary sheet
        summary = pd.DataFrame({
            "Metric": ["Total Logs", "Errors", "Warnings"],
            "Value": [
                len(df),
                (df["level"] == "ERROR").sum(),
                (df["level"] == "WARNING").sum(),
            ]
        })
        summary.to_excel(writer, sheet_name="Summary", index=False)

def export_pdf_summary(kpis: dict, filepath: str):
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    title = Paragraph("Log Analysis Summary Report", styles["Title"])
    elements.append(title)
    elements.append(Spacer(1, 12))

    data = [["Metric", "Value"]]
    for key, value in kpis.items():
        data.append([key.replace("_", " ").title(), str(value)])

    table = Table(data, colWidths=[200, 200])
    table.setStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
    ])
    elements.append(table)
    doc.build(elements)