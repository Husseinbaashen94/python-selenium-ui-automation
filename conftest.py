"""Command-line options, shared fixtures and failure evidence."""

from __future__ import annotations

import base64
import os
import re
from pathlib import Path

import pytest
import pytest_html
from dotenv import dotenv_values
from selenium.common.exceptions import WebDriverException

from framework.config import BROWSERS, Settings, load_settings
from framework.data import Users
from framework.driver_factory import create_driver
from framework.pages import InventoryPage, LoginPage

ROOT = Path(__file__).parent
EVIDENCE_DIR = ROOT / "reports" / "failures"
SETTINGS = pytest.StashKey[Settings]()


def pytest_addoption(parser):
    group = parser.getgroup("ui", "UI automation")
    group.addoption("--base-url", help="site under test")
    group.addoption("--browser", choices=BROWSERS, help="browser to use")
    group.addoption("--headed", action="store_true", help="show the browser window")
    group.addoption("--ui-timeout", help="max seconds to wait for an element")
    group.addoption("--remote-url", help="Selenium Grid address")


def pytest_configure(config):
    flags = {
        "BASE_URL": config.getoption("--base-url"),
        "BROWSER": config.getoption("--browser"),
        "HEADLESS": "false" if config.getoption("--headed") else None,
        "TIMEOUT_SECONDS": config.getoption("--ui-timeout"),
        "REMOTE_URL": config.getoption("--remote-url"),
    }
    try:
        config.stash[SETTINGS] = load_settings(flags, os.environ, dotenv_values(ROOT / ".env"))
    except ValueError as error:
        raise pytest.UsageError(str(error)) from error


def pytest_report_header(config):
    s = config.stash[SETTINGS]
    where = f"grid {s.remote_url}" if s.remote_url else "local"
    return f"site: {s.base_url} | browser: {s.browser} ({'headless' if s.headless else 'headed'}, {where})"


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items):
    for item in items:
        if ROOT / "tests" / "unit" in item.path.parents:
            item.add_marker("unit")
        elif ROOT / "tests" / "ui" in item.path.parents:
            item.add_marker("ui")
            if not item.get_closest_marker("known_defect"):
                item.add_marker("regression")


@pytest.fixture(scope="session")
def settings(pytestconfig) -> Settings:
    return pytestconfig.stash[SETTINGS]


@pytest.fixture
def download_dir(tmp_path) -> Path:
    path = tmp_path / "downloads"
    path.mkdir()
    return path


@pytest.fixture
def driver(settings, download_dir):
    """A fresh browser for every test, so tests never share state and can run in parallel."""
    driver = create_driver(settings, download_dir)
    yield driver
    driver.quit()


@pytest.fixture
def login_page(driver, settings) -> LoginPage:
    return LoginPage(driver, settings).open()


@pytest.fixture
def inventory_page(driver, settings) -> InventoryPage:
    """The product list, signed in as the standard user.

    Sets the session cookie directly: faster than the login form, which has its own suite.
    """
    LoginPage(driver, settings).open()
    driver.add_cookie({"name": "session-username", "value": Users.STANDARD})
    return InventoryPage(driver, settings).open()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """On failure, save a screenshot, the page source and the URL, and add them to the report."""
    outcome = yield
    report = outcome.get_result()
    driver = item.funcargs.get("driver") if hasattr(item, "funcargs") else None
    if driver is None or not report.failed or report.when == "teardown":
        return
    try:
        url, png, source = driver.current_url, driver.get_screenshot_as_base64(), driver.page_source
    except WebDriverException as error:  # never let evidence collection hide the real failure
        report.sections.append(("failure evidence", f"Could not capture: {error.msg}"))
        return
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    stem = EVIDENCE_DIR / re.sub(r"[^\w.-]+", "_", item.nodeid)[-150:]
    Path(f"{stem}.png").write_bytes(base64.b64decode(png))
    Path(f"{stem}.html").write_text(source, encoding="utf-8")
    report.sections.append(("failure evidence", f"URL: {url}\nFiles: {stem}.png, {stem}.html"))
    report.extras = [
        *getattr(report, "extras", []),
        pytest_html.extras.png(png, "Screenshot"),
        pytest_html.extras.url(url, "URL at failure"),
    ]
