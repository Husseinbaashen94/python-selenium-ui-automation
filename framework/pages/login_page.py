from __future__ import annotations

from selenium.webdriver.common.by import By

from framework.data import PASSWORD
from framework.pages.base_page import BasePage, test_id
from framework.pages.inventory_page import InventoryPage


class LoginPage(BasePage):
    path = "/"
    loaded = test_id("login-button")

    USERNAME_FIELD = test_id("username")
    PASSWORD_FIELD = test_id("password")
    SUBMIT = test_id("login-button")
    ERROR = test_id("error")
    DISMISS_ERROR = (By.CSS_SELECTOR, "button.error-button")

    def submit(self, username: str, password: str) -> None:
        """Submit the form without assuming the outcome."""
        self.type(self.USERNAME_FIELD, username)
        self.type(self.PASSWORD_FIELD, password)
        self.click(self.SUBMIT)

    def login_as(self, username: str, password: str = PASSWORD) -> InventoryPage:
        self.submit(username, password)
        return self.go_to(InventoryPage)

    def error(self) -> str:
        return self.text(self.ERROR)

    def has_error(self) -> bool:
        return self.is_present(self.ERROR)

    def dismiss_error(self) -> None:
        self.click(self.DISMISS_ERROR)

    def password_field_type(self) -> str | None:
        return self.visible(self.PASSWORD_FIELD).get_attribute("type")
