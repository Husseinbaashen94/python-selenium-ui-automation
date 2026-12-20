"""Complete shopper journeys through the real login form."""

import pytest

from framework.data import BACKPACK, BIKE_LIGHT, CUSTOMER, FLEECE_JACKET, ONESIE, Users
from framework.pages import Sort

pytestmark = pytest.mark.e2e


@pytest.mark.smoke
def test_log_in_buy_and_log_out(login_page):
    inventory = login_page.login_as(Users.STANDARD)
    overview = inventory.add(BACKPACK, BIKE_LIGHT).open_cart().checkout().continue_as(CUSTOMER)
    assert overview.names() == [BACKPACK.name, BIKE_LIGHT.name]
    complete = overview.finish()
    assert complete.header() == "Thank you for your order!"
    assert complete.logout().is_loaded()


def test_buy_the_cheapest_product_from_its_details_page(login_page):
    inventory = login_page.login_as(Users.STANDARD)
    inventory.sort_by(Sort.PRICE_ASC)
    assert inventory.names()[0] == ONESIE.name
    details = inventory.open_product(ONESIE)
    details.add()
    overview = details.open_cart().checkout().continue_as(CUSTOMER)
    assert overview.subtotal() == ONESIE.price
    assert overview.finish().header() == "Thank you for your order!"


def test_change_of_mind_during_checkout(login_page):
    inventory = login_page.login_as(Users.STANDARD)
    cart = inventory.add(BACKPACK, FLEECE_JACKET).open_cart().checkout().cancel()
    cart.remove(FLEECE_JACKET)
    inventory = cart.continue_shopping().add(ONESIE)
    overview = inventory.open_cart().checkout().continue_as(CUSTOMER)
    assert overview.names() == [BACKPACK.name, ONESIE.name]
    assert overview.subtotal() == BACKPACK.price + ONESIE.price
    assert overview.finish().cart_count() == 0


def test_two_orders_in_one_session(login_page):
    inventory = login_page.login_as(Users.STANDARD)
    for product in (BACKPACK, ONESIE):
        overview = inventory.add(product).open_cart().checkout().continue_as(CUSTOMER)
        assert overview.names() == [product.name]
        inventory = overview.finish().back_home()
