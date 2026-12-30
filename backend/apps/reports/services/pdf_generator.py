from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

NAVY = colors.HexColor("#0B1F3A")
BLUE = colors.HexColor("#0F62FE")
TEAL = colors.HexColor("#0D9488")
LIGHT = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")
WARN_BG = colors.HexColor("#FEF3C7")
WARN_BORDER = colors.HexColor("#D97706")


def _safe(value: Any) -> str:
    return escape(str(value if value is not None else ""))


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, hospital_name="HealthSight Enterprise Medical Center", **kwargs):
        super().__init__(*args, **kwargs)
        self._states = []
        self._hospital = hospital_name

    def showPage(self):
        self._states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._states)
        for st in self._states:
            self.__dict__.update(st)
            self.saveState()
            self.setStrokeColor(BORDER)
            self.line(18 * mm, 16 * mm, A4[0] - 18 * mm, 16 * mm)
            self.setFont("Helvetica", 8)
            self.drawString(18 * mm, 11 * mm, f"{self._hospital} | Confidential")
            self.drawRightString(A4[0] - 18 * mm, 11 * mm, f"Page {self._pageNumber} of {total}")
            self.restoreState()
            super().showPage()
        super().save()


class ClinicalPDFGenerator:
    @classmethod
    def generate_pdf(
        cls,
        *,
        output_path,
        title: str,
        subtitle: str,
        hospital_name: str,
        metadata_rows: list[tuple[str, str]],
        sections: list[dict[str, Any]],
        references: list[str] | None = None,
    ) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        styles = getSampleStyleSheet()
        body = ParagraphStyle("B", parent=styles["Normal"], fontSize=9.5, leading=13)
        h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=17, textColor=NAVY)
        h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12, textColor=BLUE, spaceBefore=10)
        sub_style = ParagraphStyle("Sub", parent=styles["Normal"], textColor=TEAL, spaceAfter=8)

        header_tbl = Table(
            [
                [
                    Paragraph("<b>[HOSPITAL LOGO]</b>", body),
                    Paragraph(f"<b>{_safe(hospital_name)}</b><br/>HealthSight AI Platform", body),
                    Paragraph(datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), body),
                ]
            ],
            colWidths=[35 * mm, 95 * mm, 44 * mm],
        )
        header_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                    ("BOX", (0, 0), (-1, -1), 0.75, BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            )
        )
        story = [header_tbl, Spacer(1, 8), Paragraph(_safe(title), h1), Paragraph(_safe(subtitle), sub_style)]

        if metadata_rows:
            mt = Table(
                [[Paragraph(f"<b>{_safe(k)}</b>", body), Paragraph(_safe(v), body)] for k, v in metadata_rows],
                colWidths=[50 * mm, 124 * mm],
            )
            mt.setStyle(
                TableStyle(
                    [
                        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                        ("BACKGROUND", (0, 0), (0, -1), LIGHT),
                    ]
                )
            )
            story.extend([mt, Spacer(1, 8)])

        for sec in sections:
            story.append(Paragraph(_safe(sec.get("heading", "Section")), h2))
            if sec.get("text"):
                story.append(Paragraph(_safe(sec["text"]), body))
            for bullet in sec.get("bullets") or []:
                story.append(Paragraph(f"&bull; {_safe(bullet)}", body))
            if sec.get("table"):
                rows = [
                    [
                        Paragraph(f"<b>{_safe(cell)}</b>" if row_idx == 0 else _safe(cell), body)
                        for cell in row
                    ]
                    for row_idx, row in enumerate(sec["table"])
                ]
                col_count = max(len(rows[0]), 1)
                tbl = Table(rows, colWidths=[174 * mm / col_count] * col_count, repeatRows=1)
                tbl.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                            ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                        ]
                    )
                )
                story.extend([tbl, Spacer(1, 6)])

        if references:
            story.append(Paragraph("References", h2))
            for ref in references:
                story.append(Paragraph(f"&bull; {_safe(ref)}", body))

        disclaimer_box = Table(
            [
                [
                    Paragraph(
                        "<b>CLINICAL DECISION-SUPPORT DISCLAIMER:</b> Informational healthcare analytics only. "
                        "Not an autonomous diagnostic instrument; does not replace qualified clinicians.",
                        body,
                    )
                ]
            ],
            colWidths=[174 * mm],
        )
        disclaimer_box.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), WARN_BG),
                    ("BOX", (0, 0), (-1, -1), 0.8, WARN_BORDER),
                ]
            )
        )
        story.extend([Spacer(1, 10), disclaimer_box])

        doc = SimpleDocTemplate(
            str(out),
            pagesize=A4,
            leftMargin=18 * mm,
            rightMargin=18 * mm,
            topMargin=16 * mm,
            bottomMargin=22 * mm,
            title=title,
        )
        doc.build(story, canvasmaker=lambda *a, **kw: NumberedCanvas(*a, hospital_name=hospital_name, **kw))
        return out
