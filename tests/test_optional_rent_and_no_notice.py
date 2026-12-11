"""Exercise optional worksheet facts and their document/calculation consumers."""

from types import SimpleNamespace

import pytest
from mako.template import Template

from docassemble.MAEvictionDefense.attorney import optional_rent_amount, valid_optional_rent_amount

from tests.test_attorney_fast_path import blocks, browser_expression, field, lookup_scope, rule, worksheet
from tests.test_attorney_hidden_branches import render_answer_section


def test_worksheet_rent_share_is_optional():
    assert field("facts.tenant_rent_share")["required"] is False
    # Native currency fields coerce a blank submission to 0.0 before validation.
    assert field("facts.tenant_rent_share")["datatype"] == "text"


@pytest.mark.parametrize("raw,expected", [(None, None), ("", None), ("  ", None), ("0", 0), (0.0, 0), ("1,250.50", 1250.50)])
def test_optional_rent_submission_preserves_blank_and_zero(raw, expected):
    validator = eval(field("facts.tenant_rent_share")["validate"], {"valid_optional_rent_amount": valid_optional_rent_amount})
    assert validator(raw)
    assert optional_rent_amount(raw) == expected


@pytest.mark.parametrize("raw", ["abc", "NaN", "Infinity", "1.2.3"])
def test_optional_rent_rejects_invalid_amounts(raw):
    assert not valid_optional_rent_amount(raw)


@pytest.mark.parametrize("amount", [None, "", 0, 1250])
def test_answer_omits_unknown_rent_but_preserves_zero(amount):
    answers = {"facts": SimpleNamespace(tenant_rent_share=amount, tenant_rent_frequency="month")}
    scope = lookup_scope(answers)
    scope["currency"] = lambda value: f"${value:,.2f}"
    text = render_answer_section("{%p if showifdef('facts.tenant_rent_share'", scope)
    if amount in (None, ""):
        assert "My rent is" not in text
    else:
        assert f"My rent is ${amount:,.2f} per month." in text


def test_answer_does_not_seek_missing_rent_share():
    text = render_answer_section("{%p if showifdef('facts.tenant_rent_share'", lookup_scope({}))
    assert "My rent is" not in text


@pytest.mark.parametrize("grounds_no_notice,notice_type,visible", [
    (True, "fourteen_day", False), (True, "no_ntq", False),
    (False, "no_ntq", False), (False, "fourteen_day", True),
    (False, "rental_period", True),
])
def test_notice_date_visibility_follows_either_no_notice_selection(grounds_no_notice, notice_type, visible):
    assert browser_expression(field("date_received_ntq")["js show if"], {
        "eviction_all_reasons['nontq']": grounds_no_notice, "notice_type": notice_type,
    }) is visible
    # Receipt remains required when an actual notice was received.
    assert field("date_received_ntq").get("required", True) is True


@pytest.mark.parametrize("grounds,kind,expected", [
    (True, "fourteen_day", "no_ntq"), (False, "no_ntq", "no_ntq"),
    (False, "fourteen_day", "fourteen_day"),
])
@pytest.mark.parametrize("rent", ["", "0", "1,250.50"])
def test_submission_normalizes_no_notice_and_clears_stale_receipt_date(grounds, kind, expected, rent):
    original_date = object()
    answers = {
        "eviction_all_reasons": {"nontq": grounds}, "notice_type": kind,
        "date_received_ntq": original_date,
    }
    scope = {
        **lookup_scope(answers), "ATTORNEY_DERIVED_ANSWERS": [], "undefine": lambda *_: None,
        "optional_rent_amount": optional_rent_amount,
        "court": SimpleNamespace(name="Boston Housing Court"),
        "tenant": SimpleNamespace(is_nonnativespeaker=False, is_discriminated=False, address=SimpleNamespace(city="Boston")),
        "facts": SimpleNamespace(tenant_rent_share=rent, tenant_has_subsidy=False, tenant_address_is_eviction_address=True),
        "discrimination": SimpleNamespace(),
        "occupancy_ordinance_by_city": {"boston": {}}, "bad_conditions": SimpleNamespace(),
        "retaliation": SimpleNamespace(is_retaliated=False), "nav": SimpleNamespace(unhide=lambda: None),
    }
    scope.update(lookup_scope(scope))
    exec(worksheet()["validation code"], scope)
    assert scope["notice_type"] == expected
    assert scope["date_received_ntq"] is (None if expected == "no_ntq" else original_date)
    assert scope["facts"].tenant_rent_share == optional_rent_amount(rent)


@pytest.mark.parametrize("reason", ["nontq", "nonpayment", "nofault"])
def test_no_notice_shared_rules_do_not_seek_or_invent_notice_date(reason):
    scope = {"eviction_reason": reason, "notice_type": "no_ntq", "tenant_type": "renter",
             "tenancy_type": "taw", "initial_defense": SimpleNamespace()}
    code = blocks("eviction.code.yml")
    no_notice = next(b["code"] for b in code if b.get("code", "").startswith("if eviction_reason == 'nontq' or notice_type") and "initial_defense.no_ntq =" in b["code"])
    exec(no_notice, scope)
    assert scope["initial_defense"].no_ntq is True
    exec(rule("eviction.code.yml", ["initial_defense.premature_commencement"]), scope)
    assert scope["initial_defense"].premature_commencement is True
    exec(rule("eviction.code.yml", "initial_defense.cure"), scope)
    assert scope["initial_defense"].cure is False
    date_rule = next(b["code"] for b in code if "date_received_ntq =" in b.get("code", ""))
    exec(date_rule, scope)
    assert scope["date_received_ntq"] is None


@pytest.mark.parametrize("amount", [None, "", 0, 1250])
def test_intake_summary_omits_missing_rent_and_nonexistent_notice_date(amount):
    summary = next(b for b in blocks("eviction.en.yml") if b.get("template") == "case_facts_template")
    # Render the production case-facts fragment without gathering unrelated intake facts.
    content = summary["content"]
    fragment = content[content.index("Type of notice:"):content.index("Money owed:")]
    scope = lookup_scope({"notice_type": "no_ntq", "facts": SimpleNamespace(tenant_rent_share=amount, tenant_has_subsidy=False)})
    text = Template(fragment).render(**scope, currency=lambda v: f"${v:,.2f}")
    assert "Date of Notice to Quit" not in text
    assert ("Tenant's rent amount:" in text) is (amount not in (None, ""))
