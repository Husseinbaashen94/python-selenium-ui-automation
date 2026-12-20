from decimal import Decimal

import pytest

from framework.data import BOLT_SHIRT, RED_SHIRT
from framework.pages.base_page import parse_price


@pytest.mark.parametrize(
    ("text", "expected"),
    [("$29.99", "29.99"), ("Item total: $45.98", "45.98"), ("$25", "25"), ("Total: $0.00", "0.00")],
)
def test_parse_price(text, expected):
    assert parse_price(text) == Decimal(expected)


@pytest.mark.parametrize("text", ["", "free", "$", "29.99"])
def test_parse_price_rejects_text_without_a_price(text):
    with pytest.raises(ValueError, match="No price"):
        parse_price(text)


def test_slugs_match_the_site():
    assert BOLT_SHIRT.slug == "sauce-labs-bolt-t-shirt"
    assert RED_SHIRT.slug == "test.allthethings()-t-shirt-(red)"
