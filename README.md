# Selenium + Python UI Automation

![Selenium Python UI Tests](https://github.com/Husseinbaashen94/python-selenium-ui-automation/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python)
![Selenium](https://img.shields.io/badge/Selenium-4-43B02A?logo=selenium)
![pytest](https://img.shields.io/badge/pytest-8-0A9EDC?logo=pytest)

UI test framework for [Sauce Demo](https://www.saucedemo.com), a public e-commerce practice site, built with **Python, Selenium 4 and pytest**. It uses page objects, explicit waits and a fresh browser per test, so tests run in parallel.

> Part of a series that tests the same app with different stacks:
> [Cypress](https://github.com/Husseinbaashen94/cypress-ui-automation) ·
> [Playwright](https://github.com/Husseinbaashen94/playwright-ui-automation) ·
> [Java + Cucumber](https://github.com/Husseinbaashen94/java-cucumber-ui-automation)

## Getting started

You need Python 3.9 or newer and Chrome, Firefox or Edge. Selenium finds the matching driver itself.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -n 4
```

## Test suites

| Suite | Command | Purpose |
|-------|---------|---------|
| Smoke | `pytest -m smoke` | critical path, for every change |
| Regression | `pytest -m regression -n 4` | every browser test except known defects |
| End to end | `pytest -m e2e` | complete shopper journeys |
| Negative | `pytest -m negative` | invalid input and blocked access |
| Known defects | `pytest -m known_defect` | bugs in the site, expected to fail |
| Unit | `pytest -m unit` | the framework itself, no browser |

Suites overlap: a test can be in both smoke and regression. To run one feature, pass its file, e.g. `pytest tests/ui/test_cart.py`.

### Known defects

Tests in `tests/ui/test_known_defects.py` assert the **correct** behaviour and are strict expected failures. They show as `xfailed` while the bug exists. When a bug is fixed the test fails with `XPASS(strict)`, telling you to move it to the regular suite.

Four of them affect the standard user: an empty cart can be checked out, customer details accept only spaces, the subtotal can show `$99.94999999999999`, and Reset App State leaves stale Remove buttons. The others cover accounts the site breaks on purpose.

## Configuration

| Variable | Flag | Default |
|----------|------|---------|
| `BASE_URL` | `--base-url` | `https://www.saucedemo.com` |
| `BROWSER` | `--browser` | `chrome` (or `firefox`, `edge`) |
| `HEADLESS` | `--headed` | `true` |
| `TIMEOUT_SECONDS` | `--ui-timeout` | `10` |
| `REMOTE_URL` | `--remote-url` | none (local browser) |

Priority: flag, environment variable, `.env` (copy `.env.example`), default.

### Running on a Selenium Grid

Useful for a browser you do not have installed:

```bash
docker run -d --rm --name sel-ff -p 127.0.0.1:4445:4444 --shm-size 2g \
  -e SE_NODE_MAX_SESSIONS=3 -e SE_NODE_OVERRIDE_MAX_SESSIONS=true \
  selenium/standalone-firefox:4.36.0
pytest -m smoke -n 3 --browser firefox --remote-url http://localhost:4445
docker stop sel-ff
```

## Reports

`reports/report.html` and `reports/junit.xml` are written on every run. When a browser test fails, its screenshot, page source and URL are saved in `reports/failures/`, and the screenshot and URL are added to the HTML report.

On a laptop, keep the machine awake during a run: sleep drops browser connections.

## Structure

```
conftest.py              options, fixtures, failure evidence
framework/
  config.py              settings
  driver_factory.py      browser creation, local or grid
  data.py                users, products, customer
  pages/                 page objects
tests/
  unit/                  framework checks
  ui/                    browser suites
```

### Adding a test

1. Put new locators and actions in a page object. Methods that change page return the next page.
2. Use the `inventory_page` fixture to start signed in, or `login_page` to go through the form.
3. To check that a page does **not** open, use `assert not Page(...).appears()`, which waits. An instant check can pass before the site has reacted.

`regression` is applied automatically to tests in `tests/ui`; add `smoke`, `negative` or `e2e` by hand.

## CI

GitHub Actions lints, runs the unit tests on Python 3.9 and 3.13, then runs smoke and all UI suites on Chrome and Firefox, on pushes to main, on pull requests and weekly.
