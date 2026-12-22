"""Bounded text extraction. Uploaded content is data, never executable instructions."""

from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from docx import Document as WordDocument
from openpyxl import load_workbook
from pypdf import PdfReader

from bidclarity.core.errors import DomainError

MAX_FILE = 8 * 1024 * 1024
MAX_EXTRACTED = 500_000
MAX_ARCHIVE = 32 * 1024 * 1024
ALLOWED = {".pdf", ".docx", ".xlsx"}


def _bounded_archive(data: bytes, extension: str) -> None:
    try:
        with ZipFile(BytesIO(data)) as archive:
            members = archive.infolist()
            if len(members) > 500 or sum(item.file_size for item in members) > MAX_ARCHIVE:
                raise DomainError("Document archive exceeds extraction limits", 422)
            if any(item.file_size > MAX_FILE or item.file_size > max(item.compress_size, 1) * 100 for item in members):
                raise DomainError("Document archive exceeds extraction limits", 422)
            names = {item.filename for item in members}
            needed = "word/document.xml" if extension == ".docx" else "xl/workbook.xml"
            if needed not in names or any(name.endswith("vbaProject.bin") for name in names):
                raise DomainError("Invalid or macro-enabled document", 422)
    except BadZipFile as exc:
        raise DomainError("Invalid document archive", 422) from exc


def extract_private(name: str, data: bytes) -> tuple[str, str, list[str]]:
    extension = Path(name).suffix.lower()
    if extension not in ALLOWED or not data or len(data) > MAX_FILE:
        raise DomainError("Use a PDF, DOCX or XLSX file under 8 MB", 422)
    if extension == ".pdf" and not data.startswith(b"%PDF-"):
        raise DomainError("File content does not match PDF type", 422)
    if extension != ".pdf":
        _bounded_archive(data, extension)
    parts: list[str] = []
    unprocessed: list[str] = []
    try:
        if extension == ".pdf":
            pdf = PdfReader(BytesIO(data), strict=True)
            if len(pdf.pages) > 100:
                raise DomainError("PDF exceeds 100 pages", 422)
            for index, page in enumerate(pdf.pages, 1):
                text = page.extract_text() or ""
                if not text.strip():
                    unprocessed.append(f"Page {index}: no extractable text; OCR is unavailable")
                else:
                    parts.append(f"[Page {index}]\n{text}")
        elif extension == ".docx":
            doc = WordDocument(BytesIO(data))
            for index, paragraph in enumerate(doc.paragraphs, 1):
                if paragraph.text.strip():
                    parts.append(f"[Paragraph {index}] {paragraph.text}")
            for table_index, table in enumerate(doc.tables, 1):
                for row_index, row in enumerate(table.rows, 1):
                    parts.append(f"[Table {table_index} row {row_index}] " + " | ".join(cell.text for cell in row.cells))
        else:
            workbook = load_workbook(BytesIO(data), read_only=True, data_only=False, keep_links=False)
            try:
                if len(workbook.worksheets) > 30:
                    raise DomainError("Workbook exceeds 30 sheets", 422)
                for sheet in workbook.worksheets:
                    for row_index, row in enumerate(sheet.iter_rows(max_row=2000, max_col=80), 1):
                        values = []
                        for cell in row:
                            if cell.data_type == "f":
                                unprocessed.append(f"Sheet {sheet.title} cell {cell.coordinate}: formula not processed")
                            elif cell.value is not None:
                                values.append(f"{cell.coordinate}={cell.value}")
                        if values:
                            parts.append(f"[Sheet {sheet.title} row {row_index}] " + " | ".join(values))
                    if sheet.max_row > 2000 or sheet.max_column > 80:
                        unprocessed.append(f"Sheet {sheet.title}: content beyond 2000 rows or 80 columns")
            finally:
                workbook.close()
    except DomainError:
        raise
    except Exception as exc:
        raise DomainError("Document could not be extracted safely", 422) from exc
    text = "\n".join(parts)
    if len(text) > MAX_EXTRACTED:
        text = text[:MAX_EXTRACTED]
        unprocessed.append("Extracted text truncated at 500,000 characters")
    if not text.strip():
        unprocessed.append("No text extracted; manual review required")
    return text, "partial" if unprocessed else "completed", unprocessed
