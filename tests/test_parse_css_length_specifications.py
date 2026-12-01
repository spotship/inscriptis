#!/usr/bin/env python

"""
Tests HtmlElement and the parsing of CSS length specifications.
"""

import time
from contextlib import suppress

import pytest

from inscriptis.model.canvas import Display
from inscriptis.model.css import MAX_CSS_LEN, MAX_EM_LEN, CssParse
from inscriptis.model.html_element import HtmlElement


@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        "0",
        "-",
        ".",
        "...",
        "-.em",
        "px",
        "auto",
        "garbage",
        "." * 10_000,
        "1" * (MAX_CSS_LEN + 1),
    ],
)
def test_unreadable_css_lengths_are_rejected(value):
    with pytest.raises(ValueError):
        CssParse._get_em(value)


@pytest.mark.parametrize(
    "value,expected",
    [
        ("0px", 0),
        ("0em", 0),
        ("10px", 1),
        ("16px", 2),
        ("10pt", 1),
        ("10em", 10),
        ("10rem", 10),
        ("0.5em", 0),
        ("1.5em", 2),
        ("-1.5em", -2),
        ("12px !important", 2),
        ("999999999em", MAX_EM_LEN),
    ],
)
def test_valid_css_lengths(value, expected):
    result = CssParse._get_em(value)
    assert isinstance(result, int)
    assert result == expected


@pytest.mark.parametrize("value", ["." * MAX_CSS_LEN, "1" * MAX_CSS_LEN, "9." * 75])
def test_longest_css_length_matches_in_bounded_time(value):
    started = time.perf_counter()
    with suppress(ValueError):
        CssParse._get_em(value)
    assert time.perf_counter() - started < 0.1


def test_attr_style_skips_a_length_without_a_unit():
    el = HtmlElement()
    el.margin_before = 1
    el.margin_after = 1
    CssParse.attr_style("margin-top: 0; margin-bottom: auto", el)
    assert el.margin_before == 1
    assert el.margin_after == 1


def test_attr_style_integration():
    el = HtmlElement()
    el.margin_before = 1
    CssParse.attr_style(
        "margin-top: 0px; MARGIN-BOTTOM: 16px; padding-left: px; display: block",
        el,
    )
    assert el.margin_before == 0
    assert el.margin_after == 2
    assert el.padding_inline == 0
    assert el.display == Display.block
