import re
from datetime import datetime
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from bidclarity.schemas.models import Opportunity, Preview


def safe_text(value: str) -> str:
    value = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", value)
    if value.lstrip().startswith(("=", "+", "-", "@")):
        value = "'" + value
    return value


def workbook(headers: list[str], rows: list[list[str]], title: str) -> bytes:
    book = Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = title
    # No internal identifiers in client metadata, hyperlinks, comments or hidden sheets.
    book.properties.creator = "BidClarity synthetic fixture"
    book.properties.lastModifiedBy = "BidClarity"
    book.properties.created = datetime(2026, 1, 1)
    book.properties.modified = datetime(2026, 1, 1)
    for row in [headers, *rows]:
        sheet.append([safe_text(value) for value in row])
    for cells in sheet:
        for cell in cells:
            cell.data_type = "s"
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if cell.row == 1:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="173D39")
    for column_number in range(1, len(headers) + 1):
        sheet.column_dimensions[get_column_letter(column_number)].width = 38
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    data = BytesIO()
    book.save(data)
    return data.getvalue()


def client_workbook(snapshot: Preview) -> bytes:
    return workbook(
        ["Reference", "Question", "RFP reference", "Client response", "Response date"],
        [[row.reference, row.question, row.rfp_reference, "", ""] for row in snapshot.rows],
        "Client clarifications",
    )


def internal_workbook(obj: Opportunity) -> bytes:
    rows = [
        [
            q.id,
            q.question,
            q.rationale,
            q.owner,
            ", ".join(q.contributors),
            q.disposition,
            q.review_state,
            q.freshness,
            q.evidence_digest,
            q.approval.actor if q.approval else "",
            str(q.revision),
        ]
        for q in obj.clarifications
    ]
    rows.extend(
        [
            [
                d.id,
                d.text,
                d.reason or "",
                d.owner,
                "",
                "decision",
                d.status,
                d.freshness,
                "",
                "",
                "",
            ]
            for d in obj.decisions
        ]
    )
    for finding in obj.findings:
        for evidence in finding.evidence:
            rows.append(
                [
                    finding.id,
                    evidence.claim,
                    evidence.excerpt,
                    "",
                    "",
                    "guidance",
                    evidence.review_status,
                    evidence.mode,
                    evidence.url or "",
                    "",
                    finding.rule_version,
                ]
            )
    return workbook(
        [
            "Reference",
            "Content",
            "Internal rationale / evidence",
            "Owner",
            "Contributors",
            "Disposition",
            "Review",
            "Freshness",
            "Evidence / URL",
            "Reviewer",
            "Revision",
        ],
        rows,
        "Internal review",
    )
