import pytest

from framework.pages import (
    CartPage,
    CheckoutCompletePage,
    CheckoutInfoPage,
    CheckoutOverviewPage,
    InventoryPage,
    LoginPage,
    ProductPage,
)

PROTECTED = [
    InventoryPage,
    ProductPage,
    CartPage,
    CheckoutInfoPage,
    CheckoutOverviewPage,
    CheckoutCompletePage,
]


@pytest.mark.negative
@pytest.mark.parametrize("page", PROTECTED, ids=lambda p: p.__name__)
def test_page_requires_login(driver, settings, page):
    page(driver, settings).visit()
    login = LoginPage(driver, settings).wait_until_loaded()
    assert login.error() == f"Epic sadface: You can only access '{page.path}' when you are logged in."


@pytest.mark.negative
def test_back_button_does_not_reopen_the_shop_after_logout(inventory_page):
    login = inventory_page.logout()
    inventory_page.driver.back()
    assert not inventory_page.appears()
    assert login.is_loaded()
