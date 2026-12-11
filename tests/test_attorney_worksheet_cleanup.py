"""Regressions for worksheet cleanup and its service/document dependencies."""

from copy import deepcopy
from io import BytesIO
from types import SimpleNamespace

import pytest
from docx import Document
from docxtpl import DocxTemplate
from jinja2 import Environment, StrictUndefined
from mako.template import Template

from tests.test_attorney_fast_path import DATA, blocks, browser_expression, field, field_name, worksheet


@pytest.mark.parametrize("variable", ["tenants_attorney.bbo", "tenants_attorney.email"])
def test_appearance_contact_fields_are_required_only_when_visible(variable):
    contact = field(variable)
    assert contact.get("required", True) is True
    for representation, visible in [("entering_appearance", True), ("ghostwriting", False)]:
        assert browser_expression(contact["js show if"], {"representation_type": representation}) is visible


def test_removed_contact_fields_have_on_demand_transfer_sources():
    names = {field_name(f) for f in worksheet()["fields"]}
    assert not any(n and (n.startswith("landlord.address.") or n.startswith("landlords_attorney.")) for n in names)
    assert "landlord.has_attorney" in names  # Needed for service routing and defenses.
    guided = [f for b in blocks("eviction.en.yml") for f in b.get("fields", []) if isinstance(f, dict)]
    for name in ("landlord.address.address", "landlords_attorney.name.text", "landlords_attorney.address.address"):
        assert any(name in f.values() for f in guided)


def test_legalserver_is_only_requested_in_the_existing_clinic_flow():
    assert "ls_case_id" not in {field_name(f) for f in worksheet()["fields"]}
    flow = (DATA / "questions/eviction.yml").read_text(encoding="utf-8")
    assert "if url_args.get('clinic', '').lower() == 'gbls':\n    ls_case_id" in flow


def render_paragraphs(filename, matches, context):
    """Run production paragraph XML through docxtpl, preserving its Jinja handling."""
    document = Document()
    selected = [p for p in Document(DATA / "templates" / filename).paragraphs if any(m in p.text for m in matches)]
    assert selected
    for paragraph in selected:
        document.element.body.insert(-1, deepcopy(paragraph._p))
    source = BytesIO()
    document.save(source)
    source.seek(0)
    template = DocxTemplate(source)
    template.render(context, jinja_env=Environment(undefined=StrictUndefined, autoescape=True))
    output = BytesIO()
    template.save(output)
    output.seek(0)
    return "\n".join(p.text for p in Document(output).paragraphs)


@pytest.mark.parametrize("filename", ["include_CaseCaption.docx", "TransferNotice.docx"])
@pytest.mark.parametrize("docket", ["26H84SP001234", ""])
def test_court_caption_uses_optional_docket_without_seeking_it(filename, docket):
    text = render_paragraphs(filename, ["DOCKET NO:"], {
        "showifdef": lambda name: docket if name == "case.docket_number" else "",
    })
    assert text == "DOCKET NO: " + docket
    assert field("case.docket_number")["required"] is False


class MissingContact:
    def __getattr__(self, name):
        pytest.fail(f"Ordinary service must not gather removed contact field: {name}")

    def __str__(self):
        pytest.fail("Ordinary service must not gather the removed counsel name")


@pytest.mark.parametrize("represented", [False, True])
@pytest.mark.parametrize("saved_name", ["", "Jordan Example"])
def test_instructions_and_cover_letter_work_without_opposing_contact_fields(represented, saved_name):
    class Landlord:
        has_attorney = represented
        name = "Example Housing LLC"

        def __str__(self):
            return self.name

    recipient = "the landlord's attorney" if represented else "the landlord"
    context = {
        "landlord": Landlord(), "landlords_attorney": MissingContact(),
        "showifdef": lambda name: saved_name if name == "landlords_attorney.name.text" else "",
        "defined": lambda name: False, "case": SimpleNamespace(answer_deadline_known=False),
        "court": "Boston Housing Court", "service_recipient_description": recipient,
    }
    for filename, marker in [("CoverLetter.docx", "cc:"), ("NextSteps.docx", "File the Answer")]:
        text = render_paragraphs(filename, [marker], context)
        if filename == "CoverLetter.docx":
            assert "Example Housing LLC" in text
        assert ("Jordan Example" in text) is (represented and bool(saved_name))
        assert ("landlord's attorney" in text) is represented
        if not saved_name:
            assert "attorney," not in text

    screens = blocks("eviction.en.yml")
    service = next(b for b in screens if b.get("id") == "method of service")
    recipient_field = next(f for f in service["fields"] if "service_recipient" in f.values())
    labels = " ".join(Template(label).render(**context) for choice in recipient_field["choices"] for label in choice)
    assert ("Jordan Example" in labels) is (represented and bool(saved_name))
    download = next(b for b in screens if b.get("id") == "download screen")
    delivery = download["subquestion"].split("Deliver one copy to", 1)[1].split("% if case.answer_deadline_known:", 1)[0]
    assert recipient in Template(delivery).render(**context)
    for name in ("compel_discovery_email", "case_facts_template"):
        content = next(b["content"] for b in screens if b.get("template") == name)
        # Keep the changed recipient line in its actual represented conditional.
        branch = content.split("% if landlord.has_attorney:", 1)[1].split("% else:", 1)[0]
        Template(branch).render(**context)


@pytest.mark.parametrize("represented", [False, True])
def test_transfer_notice_keeps_the_actual_recipient_address(represented):
    class Party:
        def __init__(self, name, address):
            self.name, self.mailing_address = name, address

        def __str__(self):
            return self.name

        def address_block(self):
            return self.name + "\n" + self.mailing_address

    landlord = Party("Example Housing LLC", "456 Example Street")
    landlord.has_attorney = represented
    attorney = Party("Jordan Example", "789 Example Street")
    template = DocxTemplate(DATA / "templates/TransferNotice.docx")
    template.render({
        "court": SimpleNamespace(name="District Court", address=SimpleNamespace(county="Suffolk")),
        "landlord": landlord, "landlords_attorney": attorney if represented else MissingContact(),
        "tenant": Party("Taylor Example", "123 Example Street"),
        "transfer_court_name": "Boston Housing Court", "signature_choice": "paper",
        "defined": lambda name: True, "today": lambda: "December 8, 2026",
        "showifdef": lambda name: "26H84SP001234" if name == "case.docket_number" else "",
    }, jinja_env=Environment(undefined=StrictUndefined, autoescape=True))
    output = BytesIO()
    template.save(output)
    output.seek(0)
    text = "\n".join(p.text for p in Document(output).paragraphs)
    assert ("789 Example Street" in text) is represented
    assert ("456 Example Street" in text) is not represented
    assert "26H84SP001234" in text
