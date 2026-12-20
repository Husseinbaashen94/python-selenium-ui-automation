from unittest import mock

import pytest

from framework import driver_factory
from framework.config import load_settings
from framework.driver_factory import build_options, create_driver


@pytest.mark.parametrize(
    ("browser", "flag"), [("chrome", "--headless=new"), ("edge", "--headless=new"), ("firefox", "-headless")]
)
def test_headless_flag_follows_the_setting(browser, flag, tmp_path):
    on = build_options(load_settings({"BROWSER": browser}), tmp_path)
    off = build_options(load_settings({"BROWSER": browser, "HEADLESS": "false"}), tmp_path)
    assert flag in on.arguments
    assert flag not in off.arguments


def test_local_downloads_go_to_the_test_folder(tmp_path):
    chrome = build_options(load_settings(), tmp_path)
    firefox = build_options(load_settings({"BROWSER": "firefox"}), tmp_path)
    assert chrome.experimental_options["prefs"]["download.default_directory"] == str(tmp_path)
    assert firefox.preferences["browser.download.dir"] == str(tmp_path)


def test_grid_is_used_when_remote_url_is_set(tmp_path):
    with mock.patch.object(driver_factory.webdriver, "Remote") as remote:
        create_driver(load_settings({"REMOTE_URL": "http://grid:4444"}), tmp_path)
    assert remote.call_args.kwargs["command_executor"] == "http://grid:4444"


def test_browser_is_closed_if_setup_fails(tmp_path):
    with mock.patch.object(driver_factory.webdriver, "Chrome") as chrome:
        chrome.return_value.set_window_size.side_effect = RuntimeError("boom")
        with pytest.raises(RuntimeError, match="boom"):
            create_driver(load_settings(), tmp_path)
    chrome.return_value.quit.assert_called_once()
