import pytest

from framework.data import BACKPACK, CATALOGUE, ONESIE
from framework.pages import ProductPage


@pytest.mark.parametrize("product", CATALOGUE, ids=lambda p: p.slug)
def test_details_match_the_product(inventory_page, product):
    details = inventory_page.open_product(product)
    assert details.name() == product.name
    assert details.price() == product.price
    assert details.description()


def test_image_opens_the_product(inventory_page):
    assert inventory_page.open_product_by_image(ONESIE).name() == ONESIE.name


@pytest.mark.smoke
def test_add_and_remove_from_details(inventory_page):
    details = inventory_page.open_product(BACKPACK)
    details.add()
    assert details.cart_count() == 1
    assert not details.can_add()
    details.remove()
    assert details.cart_count() == 0
    assert details.can_add()


def test_product_added_on_the_list_shows_as_added_on_details(inventory_page):
    details = inventory_page.add(BACKPACK).open_product(BACKPACK)
    assert not details.can_add()


def test_back_returns_to_the_list(inventory_page):
    assert inventory_page.open_product(BACKPACK).back().title() == "Products"


def test_details_can_be_opened_by_link(inventory_page, driver, settings):
    assert ProductPage(driver, settings).open_product(ONESIE).name() == ONESIE.name


@pytest.mark.negative
def test_unknown_product_shows_not_found(inventory_page, driver, settings):
    page = ProductPage(driver, settings)
    driver.get(f"{settings.base_url}{page.path}?id=99")
    assert page.wait_until_loaded().name() == "ITEM NOT FOUND"
