"""Check rendered discovery numbering against the production DOCX template."""

from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest
from docx import Document
from docxtpl import DocxTemplate
from jinja2 import Environment, StrictUndefined


TEMPLATE = Path(__file__).resolve().parents[1] / "docassemble/MAEvictionDefense/data/templates/SummaryProcessDiscovery.docx"


class Requests(dict):
    def any_in_category(self, category):
        return True


def render_discovery(rental_value, following_request):
    template = DocxTemplate(TEMPLATE)
    template.render({
        "ints": Requests(rental_value=SimpleNamespace(checked=rental_value),
                         condo_or_coop=SimpleNamespace(checked=following_request)),
        "drq": Requests(), "other_ints": [], "other_drq": [],
        "DAEmpty": lambda: SimpleNamespace(checked=False),
        "prepared_with_aoc": True,
        "include_docx_template": lambda *args, **kwargs: "",
    }, jinja_env=Environment(undefined=StrictUndefined, autoescape=True))
    output = BytesIO()
    template.save(output)
    output.seek(0)
    return Document(output)


def top_level_questions(document):
    return [p for p in document.paragraphs if p._p.xpath("./w:pPr/w:numPr/w:ilvl[@w:val='0']")]


@pytest.mark.parametrize("following_request", [False, True])
def test_rental_value_is_one_complete_numbered_interrogatory(following_request):
    selected = render_discovery(True, following_request)
    omitted = render_discovery(False, following_request)
    questions = top_level_questions(selected)
    without = top_level_questions(omitted)
    # Selecting one request must consume exactly one number, including when the
    # next optional request is also selected. This fails for the old split text.
    assert len(questions) == len(without) + 1
    rental = [p for p in questions if "fair market monthly rental value" in p.text]
    assert len(rental) == 1
    assert "(i.e., for how much you could rent the apartment in good condition)" in rental[0].text
    assert "for each year" in rental[0].text
    assert rental[0].text.endswith("and describe in detail the basis for your opinion.")
    assert not any(p.text.startswith("(i.e., for how much") for p in selected.paragraphs)
    assert not any("fair market monthly rental value" in p.text or
                   p.text.startswith("(i.e., for how much") for p in omitted.paragraphs)
    if following_request:
        next_question = next(p for p in questions if p.text.startswith("If the building or"))
        assert questions.index(next_question) == questions.index(rental[0]) + 1
        # Both continue the same numbered list at the same level.
        assert next_question._p.xpath("./w:pPr/w:numPr/w:numId/@w:val") == rental[0]._p.xpath("./w:pPr/w:numPr/w:numId/@w:val")
