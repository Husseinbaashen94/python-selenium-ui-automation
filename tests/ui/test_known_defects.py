"""Bugs that exist in the site today.

Each test asserts the CORRECT behaviour and is marked as a strict expected failure. While the bug
exists the test is reported as xfailed. When it is fixed the test fails with XPASS(strict): move it
to the regular suite. Only an AssertionError counts, so a broken test cannot pass as a known bug.
"""

import re
import time

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from framework.data import BACKPACK, CATALOGUE, CUSTOMER, Customer, Users
from framework.pages import CheckoutInfoPage, CheckoutOverviewPage, Sort

pytestmark = pytest.mark.known_defect


def defect(reason):
    return pytest.mark.xfail(reason=reason, raises=AssertionError, strict=True)


# -- standard user ----------------------------------------------------------


@defect("checkout starts with an empty cart")
def test_empty_cart_cannot_be_checked_out(inventory_page):
    cart = inventory_page.open_cart()
    cart.press_checkout()
    assert not CheckoutInfoPage(cart.driver, cart.settings).appears()


@defect("customer fields accept only spaces")
def test_blank_customer_details_are_rejected(inventory_page):
    info = inventory_page.add(BACKPACK).open_cart().checkout()
    info.submit(Customer(" ", " ", " "))
    assert not CheckoutOverviewPage(info.driver, info.settings).appears()


@defect("subtotal is an unrounded float, e.g. $99.94999999999999")
def test_subtotal_has_two_decimals(inventory_page):
    others = [p for p in CATALOGUE if p != BACKPACK]
    overview = inventory_page.add(*others).open_cart().checkout().continue_as(CUSTOMER)
    assert re.fullmatch(r"Item total: \$\d+\.\d{2}", overview.subtotal_text())


@defect("reset empties the cart but leaves the Remove button")
def test_reset_restores_the_add_buttons(inventory_page):
    inventory_page.add(BACKPACK)
    inventory_page.reset_app_state()
    assert inventory_page.can_add(BACKPACK)


# -- accounts the site breaks on purpose ------------------------------------


@defect("every product shows the same image")
def test_problem_user_images_are_distinct(login_page):
    inventory = login_page.login_as(Users.PROBLEM)
    assert len(set(inventory.image_sources())) == len(CATALOGUE)


@defect("sorting has no effect")
def test_problem_user_can_sort(login_page):
    inventory = login_page.login_as(Users.PROBLEM)
    inventory.sort_by(Sort.NAME_DESC)
    assert inventory.names() == sorted((p.name for p in CATALOGUE), reverse=True)


@defect("product links open the wrong product")
def test_problem_user_opens_the_right_product(login_page):
    assert login_page.login_as(Users.PROBLEM).open_product(BACKPACK).name() == BACKPACK.name


@defect("typing the last name overwrites the first name")
def test_problem_user_can_enter_details(login_page):
    info = login_page.login_as(Users.PROBLEM).add(BACKPACK).open_cart().checkout()
    info.fill(CUSTOMER)
    assert info.entered() == CUSTOMER


@pytest.mark.parametrize("user", [Users.PROBLEM, Users.ERROR])
@defect("half of the products cannot be added")
def test_every_product_can_be_added(login_page, user):
    inventory = login_page.login_as(user)
    inventory.add(*CATALOGUE)
    assert inventory.cart_count() == len(CATALOGUE)


@pytest.mark.parametrize("user", [Users.PROBLEM, Users.ERROR])
@defect("products cannot be removed from the list")
def test_product_can_be_removed(login_page, user):
    inventory = login_page.login_as(user).add(BACKPACK)
    inventory.remove(BACKPACK)
    assert inventory.cart_count() == 0


@defect("sorting shows an error alert")
def test_error_user_can_sort(login_page):
    inventory = login_page.login_as(Users.ERROR)
    inventory.sort_by(Sort.NAME_DESC)
    try:
        alert = WebDriverWait(inventory.driver, 3).until(EC.alert_is_present())
    except TimeoutException:
        return
    message = alert.text
    alert.accept()
    raise AssertionError(f"sorting raised an alert: {message}")


@defect("the last name field cannot be filled in")
def test_error_user_can_enter_details(login_page):
    info = login_page.login_as(Users.ERROR).add(BACKPACK).open_cart().checkout()
    info.fill(CUSTOMER)
    assert info.entered() == CUSTOMER


@defect("list prices are random")
def test_visual_user_sees_the_right_prices(login_page):
    assert login_page.login_as(Users.VISUAL).prices() == [p.price for p in CATALOGUE]


@defect("login takes about 5 seconds")
def test_performance_glitch_user_logs_in_quickly(login_page):
    start = time.monotonic()
    login_page.login_as(Users.PERFORMANCE_GLITCH)
    assert time.monotonic() - start < 3
