from __future__ import annotations

from decimal import Decimal

from framework.data import Product
from framework.pages.base_page import parse_price, test_id
from framework.pages.inventory_page import InventoryPage
from framework.pages.shop_page import ShopPage


class ProductPage(ShopPage):
    path = "/inventory-item.html"
    loaded = test_id("back-to-products")

    NAME = test_id("inventory-item-name")
    DESCRIPTION = test_id("inventory-item-desc")
    PRICE = test_id("inventory-item-price")
    ADD = test_id("add-to-cart")
    REMOVE = test_id("remove")
    BACK = test_id("back-to-products")

    def open_product(self, product: Product) -> ProductPage:
        self.driver.get(f"{self.settings.base_url}{self.path}?id={product.id}")
        return self.wait_until_loaded()

    def name(self) -> str:
        return self.text(self.NAME)

    def description(self) -> str:
        return self.text(self.DESCRIPTION)

    def price(self) -> Decimal:
        return parse_price(self.text(self.PRICE))

    def add(self) -> None:
        self.click(self.ADD)

    def remove(self) -> None:
        self.click(self.REMOVE)

    def can_add(self) -> bool:
        return self.is_present(self.ADD)

    def back(self) -> InventoryPage:
        self.click(self.BACK)
        return self.go_to(InventoryPage)
