import pytest

from framework.config import load_settings


def test_defaults():
    s = load_settings()
    assert s.base_url == "https://www.saucedemo.com"
    assert (s.browser, s.headless, s.timeout, s.remote_url) == ("chrome", True, 10, None)


def test_earlier_sources_win():
    assert load_settings({"BROWSER": "edge"}, {"BROWSER": "firefox"}).browser == "edge"


@pytest.mark.parametrize("blank", ["", "  ", None])
def test_blank_values_fall_through(blank):
    assert load_settings({"BROWSER": blank}, {"BROWSER": "firefox"}).browser == "firefox"


def test_values_are_normalised():
    s = load_settings({"BROWSER": " FireFox ", "HEADLESS": "FALSE", "BASE_URL": "http://x.test/"})
    assert (s.browser, s.headless, s.base_url) == ("firefox", False, "http://x.test")


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("BROWSER", "netscape"),
        ("HEADLESS", "yes"),
        ("TIMEOUT_SECONDS", "soon"),
        ("TIMEOUT_SECONDS", "0"),
        ("TIMEOUT_SECONDS", "-1"),
        ("TIMEOUT_SECONDS", "nan"),
        ("TIMEOUT_SECONDS", "inf"),
    ],
)
def test_invalid_values_are_rejected_by_name(name, value):
    with pytest.raises(ValueError, match=name):
        load_settings({name: value})
