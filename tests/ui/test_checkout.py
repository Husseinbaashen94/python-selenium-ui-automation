from dataclasses import replace
from decimal import ROUND_HALF_UP, Decimal

import pytest

from framework.data import BACKPACK, BOLT_SHIRT, CUSTOMER, ONESIE, RED_SHIRT, TAX_RATE


@pytest.fixture
def checkout(inventory_page):
    return inventory_page.add(BACKPACK, BOLT_SHIRT).open_cart().checkout()


@pytest.mark.smoke
def test_order_can_be_placed(checkout):
    complete = checkout.continue_as(CUSTOMER).finish()
    assert complete.header() == "Thank you for your order!"
    assert complete.cart_count() == 0


def test_overview_lists_the_order(checkout):
    overview = checkout.continue_as(CUSTOMER)
    assert overview.names() == [BACKPACK.name, BOLT_SHIRT.name]
    assert overview.payment() == "SauceCard #31337"
    assert overview.shipping() == "Free Pony Express Delivery!"


@pytest.mark.parametrize(
    "products",
    [(ONESIE,), (BACKPACK, BOLT_SHIRT), (BOLT_SHIRT, RED_SHIRT)],
    ids=["one-item", "two-items", "same-price"],
)
def test_totals(inventory_page, products):
    overview = inventory_page.add(*products).open_cart().checkout().continue_as(CUSTOMER)
    subtotal = sum(p.price for p in products)
    tax = (subtotal * TAX_RATE).quantize(Decimal("0.01"), ROUND_HALF_UP)
    assert overview.prices() == [p.price for p in products]
    assert overview.subtotal() == subtotal
    assert overview.tax() == tax
    assert overview.total() == subtotal + tax


@pytest.mark.negative
@pytest.mark.parametrize(
    ("field", "message"),
    [
        ("first_name", "Error: First Name is required"),
        ("last_name", "Error: Last Name is required"),
        ("postal_code", "Error: Postal Code is required"),
    ],
)
def test_customer_details_are_required(checkout, field, message):
    checkout.submit(replace(CUSTOMER, **{field: ""}))
    assert checkout.error() == message
    assert checkout.is_loaded()


def test_cancel_details_returns_to_the_cart(checkout):
    assert checkout.cancel().names() == [BACKPACK.name, BOLT_SHIRT.name]


def test_cancel_overview_keeps_the_cart(checkout):
    assert checkout.continue_as(CUSTOMER).cancel().cart_count() == 2


def test_back_home_after_ordering(checkout):
    inventory = checkout.continue_as(CUSTOMER).finish().back_home()
    assert inventory.can_add(BACKPACK)
    assert inventory.open_cart().names() == []


def test_order_pdf_downloads(checkout, settings, download_dir):
    if settings.remote_url:
        pytest.skip("the file is saved on the grid machine, not here")
    complete = checkout.continue_as(CUSTOMER).finish()
    complete.generate_pdf()

    def finished(_):
        return [
            f
            for f in download_dir.glob("*.pdf")
            if f.stat().st_size and not list(download_dir.glob("*.part"))
        ]

    pdf = complete.wait.until(finished, "No PDF was downloaded")[0]
    assert pdf.name.startswith("swag-labs-order-")
    assert pdf.read_bytes().startswith(b"%PDF-")
