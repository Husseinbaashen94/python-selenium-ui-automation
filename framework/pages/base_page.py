"""Shared page behaviour. Every interaction waits explicitly; nothing sleeps."""

from __future__ import annotations

import re
from decimal import Decimal
from typing import TypeVar

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    ElementNotInteractableException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from framework.config import Settings

Locator = tuple[str, str]
PageT = TypeVar("PageT", bound="BasePage")


def test_id(value: str) -> Locator:
    """Locate by the site's data-test attribute, its stable hook for tests."""
    return By.CSS_SELECTOR, f'[data-test="{value}"]'


test_id.__test__ = False  # the name starts with "test"; stop pytest collecting it


def parse_price(text: str) -> Decimal:
    """'Item total: $45.98' -> Decimal('45.98')"""
    match = re.search(r"\$(\d+(?:\.\d+)?)", text)
    if not match:
        raise ValueError(f"No price found in '{text}'")
    return Decimal(match.group(1))


class BasePage:
    path: str = "/"
    #: An element that exists only on this page. Seeing it means the page has rendered.
    loaded: Locator

    def __init__(self, driver: WebDriver, settings: Settings):
        self.driver = driver
        self.settings = settings
        self.wait = WebDriverWait(
            driver,
            settings.timeout,
            poll_frequency=0.2,
            ignored_exceptions=(
                StaleElementReferenceException,
                ElementClickInterceptedException,
                ElementNotInteractableException,
            ),
        )

    # -- navigation ---------------------------------------------------------

    def visit(self) -> None:
        """Request this page's URL without assuming access is granted."""
        self.driver.get(self.settings.base_url + self.path)

    def open(self: PageT) -> PageT:
        self.visit()
        return self.wait_until_loaded()

    def wait_until_loaded(self: PageT) -> PageT:
        self.wait.until(
            EC.visibility_of_element_located(self.loaded),
            f"{type(self).__name__} did not load; the browser is at {self.driver.current_url}",
        )
        return self

    def is_loaded(self) -> bool:
        try:
            return any(e.is_displayed() for e in self.driver.find_elements(*self.loaded))
        except StaleElementReferenceException:  # removed while being checked: the page is going away
            return False

    def appears(self, within: float = 3) -> bool:
        """Whether this page shows up in time. Use it to check that a page does NOT open."""
        try:
            WebDriverWait(self.driver, within, poll_frequency=0.1).until(lambda _: self.is_loaded())
        except TimeoutException:
            return False
        return True

    def go_to(self, page: type[PageT]) -> PageT:
        """Wrap the page the last action led to, once it has rendered."""
        return page(self.driver, self.settings).wait_until_loaded()

    # -- interactions -------------------------------------------------------

    def visible(self, locator: Locator) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator), f"Not visible: {locator}")

    def click(self, locator: Locator) -> None:
        def attempt(driver: WebDriver) -> bool:
            element = EC.element_to_be_clickable(locator)(driver)
            if not element:
                return False
            element.click()
            return True

        self.wait.until(attempt, f"Not clickable: {locator}")

    def type(self, locator: Locator, value: str) -> None:
        field = self.visible(locator)
        field.clear()
        if value:
            field.send_keys(value)

    def text(self, locator: Locator) -> str:
        def read(driver: WebDriver) -> str | bool:
            element = EC.visibility_of_element_located(locator)(driver)
            return element and element.text

        return self.wait.until(read, f"No text: {locator}")

    def texts(self, locator: Locator) -> list[str]:
        """Text of every match now, or an empty list. Re-reads if the page re-renders mid-read."""
        return self.wait.until(lambda d: ([e.text for e in d.find_elements(*locator)],))[0]

    def is_present(self, locator: Locator) -> bool:
        return bool(self.driver.find_elements(*locator))
