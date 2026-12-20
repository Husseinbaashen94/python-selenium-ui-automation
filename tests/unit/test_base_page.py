from unittest import mock

import pytest
from selenium.common.exceptions import StaleElementReferenceException

from framework.config import load_settings
from framework.pages import LoginPage


@pytest.fixture
def driver():
    return mock.Mock()


@pytest.fixture
def page(driver):
    return LoginPage(driver, load_settings({"TIMEOUT_SECONDS": "2"}))


def test_page_that_disappears_while_checked_is_not_loaded(driver, page):
    element = mock.Mock()
    element.is_displayed.side_effect = StaleElementReferenceException()
    driver.find_elements.return_value = [element]
    assert page.is_loaded() is False


def test_text_waits_for_a_hidden_element(driver, page):
    hidden = mock.Mock(text="")
    hidden.is_displayed.return_value = False
    shown = mock.Mock(text="hello")
    shown.is_displayed.return_value = True
    driver.find_element.side_effect = [hidden, shown]
    assert page.text(page.ERROR) == "hello"


def test_texts_reads_again_after_a_re_render(driver, page):
    class Stale:
        @property
        def text(self):
            raise StaleElementReferenceException()

    driver.find_elements.side_effect = [[Stale()], [mock.Mock(text="new")]]
    assert page.texts(page.ERROR) == ["new"]


def test_texts_is_empty_when_nothing_matches(driver, page):
    driver.find_elements.return_value = []
    assert page.texts(page.ERROR) == []
