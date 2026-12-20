"""Creates WebDriver instances. Selenium Manager finds the matching driver automatically."""

from __future__ import annotations

from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.options import ArgOptions
from selenium.webdriver.remote.webdriver import WebDriver

from framework.config import Settings

WINDOW_SIZE = (1440, 1000)
PAGE_LOAD_TIMEOUT = 30


def build_options(settings: Settings, download_dir: Path) -> ArgOptions:
    if settings.browser == "firefox":
        return _firefox_options(settings, download_dir)
    options = webdriver.ChromeOptions() if settings.browser == "chrome" else webdriver.EdgeOptions()
    return _chromium_options(options, settings, download_dir)


def _chromium_options(options, settings: Settings, download_dir: Path):
    if settings.headless:
        options.add_argument("--headless=new")
    options.add_argument("--disable-search-engine-choice-screen")
    options.add_argument("--disable-dev-shm-usage")
    prefs = {
        # The demo password is in Chrome's leaked-password list; the warning would block the page.
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    }
    if not settings.remote_url:
        prefs["download.default_directory"] = str(download_dir)
    options.add_experimental_option("prefs", prefs)
    return options


def _firefox_options(settings: Settings, download_dir: Path):
    options = webdriver.FirefoxOptions()
    if settings.headless:
        options.add_argument("-headless")
    if not settings.remote_url:
        options.set_preference("browser.download.folderList", 2)
        options.set_preference("browser.download.dir", str(download_dir))
        options.set_preference("pdfjs.disabled", True)
        options.set_preference("browser.helperApps.neverAsk.saveToDisk", "application/pdf")
    return options


def create_driver(settings: Settings, download_dir: Path) -> WebDriver:
    options = build_options(settings, download_dir)
    if settings.remote_url:
        driver = webdriver.Remote(command_executor=settings.remote_url, options=options)
    else:
        local = {"chrome": webdriver.Chrome, "firefox": webdriver.Firefox, "edge": webdriver.Edge}
        driver = local[settings.browser](options=options)
    try:
        driver.set_window_size(*WINDOW_SIZE)
        driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
    except Exception:
        driver.quit()
        raise
    return driver
