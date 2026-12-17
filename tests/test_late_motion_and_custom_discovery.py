"""Run the production worksheet flow, discovery validation, and document loops."""

from io import BytesIO
from types import SimpleNamespace

import pytest
from docx import Document
from docxtpl import DocxTemplate
from jinja2 import Environment, StrictUndefined

from docassemble.MAEvictionDefense.attorney import (
    custom_discovery_requests, custom_discovery_text, save_custom_discovery,
)
from tests.test_attorney_fast_path import DATA, blocks, rule
from tests.test_court_calendar import court_business_days_before, late_answer_motion_needed
from tests.test_discovery_numbering import Requests, top_level_questions


def worksheet_motion(case, current_date, requested=False):
    scope = {
        "case": case, "today": lambda: current_date,
        "late_answer_motion_needed": late_answer_motion_needed,
        "showifdef": lambda name, default=False: requested,
        "nav": SimpleNamespace(set_section=lambda *_: None),
        "attorney_intake_complete": True, "prepared_with_aoc": True,
        "common_answer_variables": True, "firstdatepassed": True,
    }
    exec(rule("interview-attorney.yml", "attorney_answer_variables"), scope)
    return scope["include_late_answer_motion"]


@pytest.mark.parametrize("today,expected", [
    ("2026-12-21", False), ("2026-12-22", False),
    ("2026-12-23", True), ("2026-12-24", True),
    ("2026-12-25", True), ("2026-12-26", True),
    ("2026-12-28", True), ("2026-12-29", False),
])
def test_worksheet_automatically_includes_motion_after_shared_deadline(today, expected):
    # Christmas and the weekend are excluded from the three court business days.
    case = SimpleNamespace(status="summons", answer_deadline_known=True,
        first_event="2026-12-28", answer_date=court_business_days_before("2026-12-28", 3))
    assert case.answer_date.format("yyyy-MM-dd") == "2026-12-22"
    assert worksheet_motion(case, today) is expected


@pytest.mark.parametrize("requested", [False, True])
def test_unknown_event_does_not_seek_missing_dates_and_allows_explicit_request(requested):
    case = SimpleNamespace(status="summons", answer_deadline_known=False)
    assert worksheet_motion(case, "2026-12-23", requested) is requested


def test_date_edit_clears_automatic_motion_but_preserves_manual_request():
    case = SimpleNamespace(status="late", answer_deadline_known=True,
        first_event="2026-12-28", answer_date=court_business_days_before("2026-12-28", 3))
    assert worksheet_motion(case, "2026-12-23") is True
    case.first_event = "2027-01-08"
    case.answer_date = court_business_days_before(case.first_event, 3)
    assert worksheet_motion(case, "2026-12-23") is False
    assert worksheet_motion(case, "2026-12-23", requested=True) is True


@pytest.mark.parametrize("include", [False, True])
def test_fast_path_bundle_and_titles_use_current_selection_despite_stale_late_status(include):
    scope = {
        "case": SimpleNamespace(status="late"), "person_answering": "attorney", "attorney_workflow": "fast",
        "include_late_answer_motion": include, "defined": lambda *_: True,
        "reconsider": lambda *_: None, "instructions": "instructions", "cover_letter": "cover",
        "answer": "answer", "discovery": "discovery", "late_answer": "late motion",
        "court_is_housing_court": True, "tenant": SimpleNamespace(name_different_on_summons=False, is_nonnativespeaker=False),
        "pdf_concatenate": lambda *a, **kw: None, "zip_file": lambda *a, **kw: None,
        "safe_filename": "test", "space_to_underscore": str,
    }
    # Match the attachment object's PDF/DOCX API with simple stand-ins.
    class Attachment(str):
        pdf = "pdf"
        docx = "docx"
    for name in ("instructions", "cover_letter", "answer", "discovery", "late_answer"):
        scope[name] = Attachment(scope[name])
    for block in blocks("eviction.attachments.yml"):
        if "include_late_motion =" in block.get("code", ""):
            exec(block["code"], scope)
    assert (scope["late_answer"] in scope["downloads"]) is include
    assert ("Motion to File Late Answer" in scope["download_titles"]) is include


class CustomList:
    def __init__(self):
        self.elements = []

    def appendObject(self, **kwargs):
        self.elements.append(SimpleNamespace(**kwargs))

    def __iter__(self):
        return iter(self.elements)


def discovery_validation(kind, text, selected=0, existing=None, person="attorney"):
    requests = existing if existing is not None else CustomList()
    def invalid(message):
        raise ValueError(message)
    scope = {
        "person_answering": person, "ints": SimpleNamespace(count_checked=lambda: selected),
        "other_ints": requests, "other_drq": requests,
        "showifdef": lambda *_: text, "custom_discovery_requests": custom_discovery_requests,
        "save_custom_discovery": save_custom_discovery, "validation_error": invalid,
        "undefine": lambda *_: None,
    }
    screen = next(b for b in blocks("eviction.en.yml") if b.get("id") == kind)
    exec(screen["validation code"], scope)
    return requests


@pytest.mark.parametrize("kind", ["interrogatories", "document requests"])
def test_custom_requests_round_trip_edit_and_clear(kind):
    original = 'Describe the allegation on "X".\r\nInclude dates & witnesses.\r\n \r\nProduce the lease <including addenda>.'
    requests = discovery_validation(kind, original)
    assert [item.content for item in requests] == [
        'Describe the allegation on "X".\nInclude dates & witnesses.',
        'Produce the lease <including addenda>.',
    ]
    assert requests.there_are_any and requests.gathered
    assert not requests.there_is_another
    assert custom_discovery_requests(custom_discovery_text(requests)) == [item.content for item in requests]
    discovery_validation(kind, "Revised request", existing=requests)
    assert [item.content for item in requests] == ["Revised request"]
    discovery_validation(kind, " \n\n ", existing=requests)
    assert requests.elements == [] and requests.there_are_any is False


def test_custom_interrogatories_share_limit_and_invalid_submission_preserves_saved_requests():
    requests = discovery_validation("interrogatories", "Old request")
    with pytest.raises(ValueError, match="31 questions"):
        discovery_validation("interrogatories", "First\n\nSecond", selected=29, existing=requests)
    assert [item.content for item in requests] == ["Old request"]
    discovery_validation("interrogatories", "First\n\nSecond", selected=28, existing=requests)
    assert len(requests.elements) == 2
    # Blank text consumes no question; invalid standard-only selections still fail.
    discovery_validation("interrogatories", "", selected=30)
    with pytest.raises(ValueError, match="31 questions"):
        discovery_validation("interrogatories", "", selected=31)


def test_saved_custom_questions_still_count_when_person_answering_changes():
    requests = discovery_validation("interrogatories", "Saved custom question")
    with pytest.raises(ValueError, match="31 questions"):
        discovery_validation("interrogatories", "", selected=30, existing=requests, person="tenant")


def test_document_requests_do_not_have_an_interrogatory_limit():
    requests = discovery_validation("document requests", "\n\n".join(f"Produce item {i}." for i in range(35)))
    assert len(requests.elements) == 35


def test_custom_discovery_renders_in_correct_numbered_sections_with_literal_wording():
    interrogatories = discovery_validation("interrogatories", 'State dates & witnesses for "X".\n\nExplain <the allegation>.')
    documents = discovery_validation("document requests", "Produce the original lease.\n\nProduce all notices & attachments.")
    template = DocxTemplate(DATA / "templates/SummaryProcessDiscovery.docx")
    template.render({
        "ints": Requests(), "drq": Requests(), "other_ints": interrogatories, "other_drq": documents,
        "DAEmpty": lambda: SimpleNamespace(checked=False), "prepared_with_aoc": True,
        "include_docx_template": lambda *a, **kw: "",
    }, jinja_env=Environment(undefined=StrictUndefined, autoescape=True))
    output = BytesIO()
    template.save(output)
    output.seek(0)
    document = Document(output)
    paragraphs = [p.text for p in document.paragraphs]
    numbered = [p.text for p in top_level_questions(document)]
    for request in list(interrogatories) + list(documents):
        assert paragraphs.count(request.content) == 1
        assert request.content in numbered
        paragraph = next(p for p in document.paragraphs if p.text == request.content)
        assert paragraph._p.xpath('./w:pPr/w:numPr/w:numId/@w:val') == ["8" if request in interrogatories.elements else "9"]
    assert paragraphs.index(interrogatories.elements[-1].content) < paragraphs.index(documents.elements[0].content)
