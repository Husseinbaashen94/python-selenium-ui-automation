import pytest

from framework.data import PASSWORD, Users
from framework.pages import InventoryPage

NO_MATCH = "Epic sadface: Username and password do not match any user in this service"


@pytest.mark.smoke
def test_valid_login_opens_the_product_list(login_page):
    inventory = login_page.login_as(Users.STANDARD)
    assert inventory.title() == "Products"
    assert inventory.driver.current_url.endswith("/inventory.html")


def test_slow_account_can_still_log_in(login_page):
    assert login_page.login_as(Users.PERFORMANCE_GLITCH).title() == "Products"


@pytest.mark.negative
@pytest.mark.parametrize(
    ("username", "password", "message"),
    [
        pytest.param(
            Users.LOCKED_OUT,
            PASSWORD,
            "Epic sadface: Sorry, this user has been locked out.",
            id="locked-out",
            marks=pytest.mark.smoke,
        ),
        pytest.param(Users.STANDARD, "wrong", NO_MATCH, id="wrong-password"),
        pytest.param("nobody", PASSWORD, NO_MATCH, id="unknown-user"),
        pytest.param(Users.STANDARD.upper(), PASSWORD, NO_MATCH, id="username-case"),
        pytest.param(Users.STANDARD, PASSWORD.upper(), NO_MATCH, id="password-case"),
        pytest.param(f" {Users.STANDARD}", PASSWORD, NO_MATCH, id="username-space"),
        pytest.param("' OR '1'='1", "' OR '1'='1", NO_MATCH, id="sql-injection"),
        pytest.param("", PASSWORD, "Epic sadface: Username is required", id="no-username"),
        pytest.param(Users.STANDARD, "", "Epic sadface: Password is required", id="no-password"),
        pytest.param("", "", "Epic sadface: Username is required", id="both-empty"),
    ],
)
def test_invalid_login_is_rejected(login_page, username, password, message):
    login_page.submit(username, password)
    assert login_page.error() == message
    # The site may set a session cookie even when it rejects a login, so check access itself.
    InventoryPage(login_page.driver, login_page.settings).visit()
    assert "You can only access '/inventory.html' when you are logged in." in login_page.error()


def test_error_can_be_dismissed(login_page):
    login_page.submit("", "")
    assert login_page.error()
    login_page.dismiss_error()
    assert not login_page.has_error()


def test_user_can_log_in_after_a_failed_attempt(login_page):
    login_page.submit(Users.STANDARD, "wrong")
    assert login_page.error() == NO_MATCH
    assert login_page.login_as(Users.STANDARD).title() == "Products"


def test_password_is_masked(login_page):
    assert login_page.password_field_type() == "password"


@pytest.mark.smoke
def test_logout_ends_the_session(inventory_page):
    login_page = inventory_page.logout()
    assert login_page.driver.get_cookie("session-username") is None
    inventory_page.visit()
    assert "You can only access '/inventory.html' when you are logged in." in login_page.error()
