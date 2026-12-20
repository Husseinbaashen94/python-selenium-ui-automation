"""The header and side menu shared by every page behind the login."""

from __future__ import annotations

from typing import TYPE_CHECKING

from selenium.webdriver.common.by import By

from framework.pages.base_page import BasePage, test_id

if TYPE_CHECKING:
    from framework.pages.cart_page import CartPage
    from framework.pages.inventory_page import InventoryPage
    from framework.pages.login_page import LoginPage


class ShopPage(BasePage):
    TITLE = test_id("title")
    CART_LINK = test_id("shopping-cart-link")
    CART_BADGE = test_id("shopping-cart-badge")
    OPEN_MENU = (By.ID, "react-burger-menu-btn")
    CLOSE_MENU = (By.ID, "react-burger-cross-btn")
    MENU = (By.CSS_SELECTOR, ".bm-menu-wrap")
    ALL_ITEMS = test_id("inventory-sidebar-link")
    ABOUT = test_id("about-sidebar-link")
    LOGOUT = test_id("logout-sidebar-link")
    RESET = test_id("reset-sidebar-link")

    def title(self) -> str:
        return self.text(self.TITLE)

    def cart_count(self) -> int:
        badge = self.texts(self.CART_BADGE)
        return int(badge[0]) if badge else 0

    def open_cart(self) -> CartPage:
        from framework.pages.cart_page import CartPage

        self.click(self.CART_LINK)
        return self.go_to(CartPage)

    def open_menu(self) -> None:
        self.click(self.OPEN_MENU)
        # The menu slides in from the left; it has settled once its left edge reaches 0.
        self.wait.until(lambda d: d.find_element(*self.MENU).rect["x"] == 0, "The menu did not open")

    def close_menu(self) -> None:
        self.click(self.CLOSE_MENU)
        self.wait.until(lambda d: not self.is_menu_open(), "The menu did not close")

    def is_menu_open(self) -> bool:
        return self.driver.find_element(*self.MENU).get_attribute("aria-hidden") != "true"

    def about_url(self) -> str | None:
        return self.driver.find_element(*self.ABOUT).get_attribute("href")

    def show_all_items(self) -> InventoryPage:
        from framework.pages.inventory_page import InventoryPage

        self.open_menu()
        self.click(self.ALL_ITEMS)
        return self.go_to(InventoryPage)

    def reset_app_state(self) -> None:
        self.open_menu()
        self.click(self.RESET)
        self.close_menu()

    def logout(self) -> LoginPage:
        from framework.pages.login_page import LoginPage

        self.open_menu()
        self.click(self.LOGOUT)
        return self.go_to(LoginPage)
