from __future__ import annotations

from decimal import Decimal

from framework.data import Product
from framework.pages.base_page import parse_price, test_id
from framework.pages.checkout_pages import CheckoutInfoPage
from framework.pages.inventory_page import InventoryPage
from framework.pages.shop_page import ShopPage


class CartPage(ShopPage):
    path = "/cart.html"
    loaded = test_id("cart-contents-container")

    NAME = test_id("inventory-item-name")
    PRICE = test_id("inventory-item-price")
    QUANTITY = test_id("item-quantity")
    CHECKOUT = test_id("checkout")
    CONTINUE_SHOPPING = test_id("continue-shopping")

    def names(self) -> list[str]:
        return self.texts(self.NAME)

    def prices(self) -> list[Decimal]:
        return [parse_price(t) for t in self.texts(self.PRICE)]

    def quantities(self) -> list[int]:
        return [int(t) for t in self.texts(self.QUANTITY)]

    def remove(self, product: Product) -> None:
        self.click(test_id(f"remove-{product.slug}"))

    def continue_shopping(self) -> InventoryPage:
        self.click(self.CONTINUE_SHOPPING)
        return self.go_to(InventoryPage)

    def press_checkout(self) -> None:
        """Press the button without assuming checkout starts."""
        self.click(self.CHECKOUT)

    def checkout(self) -> CheckoutInfoPage:
        self.press_checkout()
        return self.go_to(CheckoutInfoPage)
