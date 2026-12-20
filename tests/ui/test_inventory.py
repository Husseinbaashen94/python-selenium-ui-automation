import pytest

from framework.data import BACKPACK, CATALOGUE
from framework.pages import Sort


@pytest.mark.smoke
def test_all_products_are_listed_with_their_prices(inventory_page):
    listed = list(zip(inventory_page.names(), inventory_page.prices()))
    assert listed == [(p.name, p.price) for p in CATALOGUE]


def test_default_order_is_name_a_to_z(inventory_page):
    assert inventory_page.selected_sort() is Sort.NAME_ASC


@pytest.mark.parametrize(
    ("order", "reverse"), [(Sort.NAME_ASC, False), (Sort.NAME_DESC, True)], ids=["a-to-z", "z-to-a"]
)
def test_sort_by_name(inventory_page, order, reverse):
    # Start from a different order, so that sorting has to change something.
    inventory_page.sort_by(Sort.PRICE_DESC)
    inventory_page.sort_by(order)
    assert inventory_page.names() == sorted((p.name for p in CATALOGUE), reverse=reverse)


@pytest.mark.parametrize(
    ("order", "reverse"),
    [(Sort.PRICE_ASC, False), (Sort.PRICE_DESC, True)],
    ids=["low-to-high", "high-to-low"],
)
def test_sort_by_price(inventory_page, order, reverse):
    inventory_page.sort_by(order)
    assert inventory_page.prices() == sorted((p.price for p in CATALOGUE), reverse=reverse)


def test_sorting_keeps_each_price_with_its_product(inventory_page):
    inventory_page.sort_by(Sort.PRICE_DESC)
    listed = dict(zip(inventory_page.names(), inventory_page.prices()))
    assert listed == {p.name: p.price for p in CATALOGUE}


def test_sorting_keeps_the_cart(inventory_page):
    inventory_page.add(BACKPACK)
    inventory_page.sort_by(Sort.NAME_DESC)
    assert inventory_page.cart_count() == 1
    assert inventory_page.can_remove(BACKPACK)


def test_product_images_load_and_are_distinct(inventory_page):
    inventory_page.wait_for_images()
    assert len(set(inventory_page.image_sources())) == len(CATALOGUE)


def test_product_images_have_alt_text(inventory_page):
    alts = inventory_page.image_alt_texts()
    assert len(alts) == len(CATALOGUE)
    assert all(alt and alt.strip() for alt in alts)
