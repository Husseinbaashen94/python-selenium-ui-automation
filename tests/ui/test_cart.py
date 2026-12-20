import pytest

from framework.data import BACKPACK, BIKE_LIGHT, CATALOGUE, FLEECE_JACKET, ONESIE


def test_cart_starts_empty(inventory_page):
    assert inventory_page.cart_count() == 0
    assert inventory_page.open_cart().names() == []


@pytest.mark.smoke
def test_added_products_appear_in_the_cart(inventory_page):
    cart = inventory_page.add(BACKPACK, BIKE_LIGHT).open_cart()
    assert cart.cart_count() == 2
    assert cart.names() == [BACKPACK.name, BIKE_LIGHT.name]
    assert cart.prices() == [BACKPACK.price, BIKE_LIGHT.price]
    assert cart.quantities() == [1, 1]


def test_every_product_can_be_added(inventory_page):
    cart = inventory_page.add(*CATALOGUE).open_cart()
    assert cart.names() == [p.name for p in CATALOGUE]


def test_button_toggles_when_a_product_is_added_and_removed(inventory_page):
    inventory_page.add(BACKPACK)
    assert inventory_page.can_remove(BACKPACK)
    assert not inventory_page.can_add(BACKPACK)
    inventory_page.remove(BACKPACK)
    assert inventory_page.can_add(BACKPACK)
    assert inventory_page.cart_count() == 0


def test_remove_from_the_cart(inventory_page):
    cart = inventory_page.add(BACKPACK, ONESIE).open_cart()
    cart.remove(BACKPACK)
    assert cart.names() == [ONESIE.name]
    assert cart.cart_count() == 1
    assert cart.continue_shopping().can_add(BACKPACK)


def test_cart_survives_a_refresh(inventory_page):
    cart = inventory_page.add(FLEECE_JACKET).open_cart()
    cart.driver.refresh()
    cart.wait_until_loaded()
    assert cart.names() == [FLEECE_JACKET.name]
    assert cart.cart_count() == 1


def test_cart_survives_logging_out_and_in(inventory_page):
    inventory_page.add(BACKPACK)
    again = inventory_page.logout().login_as("standard_user")
    assert again.open_cart().names() == [BACKPACK.name]


def test_continue_shopping_returns_to_the_list(inventory_page):
    assert inventory_page.open_cart().continue_shopping().title() == "Products"
