from io import BytesIO

import pytest
from openpyxl import load_workbook

from bidclarity.core.errors import DomainError
from bidclarity.exports.workbooks import workbook
from bidclarity.integrations.fixtures import load_document
from bidclarity.parsers.markdown import extract


@pytest.mark.parametrize(
    "payload", ['=HYPERLINK("https://invalid.example")', "+CMD", "-1+2", "@SUM(A1)", " \t=1+1"]
)
def test_spreadsheet_payloads_are_literal_text(payload):
    output = workbook(["Value"], [[payload]], "Safe")
    book = load_workbook(BytesIO(output), data_only=False)
    assert book.active["A2"].data_type == "s"
    assert book.active["A2"].value.startswith("'")
    assert book.active["A2"].hyperlink is None


def test_fabricated_anchor_content_rejected():
    doc = load_document("rfp.md")
    doc.content += "fabricated"
    with pytest.raises(DomainError):
        extract(doc)


def test_arbitrary_document_path_rejected():
    with pytest.raises(ValueError):
        load_document("../../.env")
