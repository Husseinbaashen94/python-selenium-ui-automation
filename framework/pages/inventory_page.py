from __future__ import annotations

from decimal import Decimal
from enum import Enum
from typing import TYPE_CHECKING

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from framework.data import Product
from framework.pages.base_page import parse_price, test_id
from framework.pages.shop_page import ShopPage

if TYPE_CHECKING:
    from framework.pages.product_page import ProductPage


class Sort(Enum):
    NAME_ASC = "az"
    NAME_DESC = "za"
    PRICE_ASC = "lohi"
    PRICE_DESC = "hilo"


class InventoryPage(ShopPage):
    path = "/inventory.html"
    loaded = test_id("inventory-list")

    NAME = test_id("inventory-item-name")
    PRICE = test_id("inventory-item-price")
    IMAGE = (By.CSS_SELECTOR, "img.inventory_item_img")
    SORT = test_id("product-sort-container")

    def names(self) -> list[str]:
        return self.texts(self.NAME)

    def prices(self) -> list[Decimal]:
        return [parse_price(t) for t in self.texts(self.PRICE)]

    def sort_by(self, order: Sort) -> None:
        Select(self.visible(self.SORT)).select_by_value(order.value)

    def selected_sort(self) -> Sort:
        return Sort(Select(self.visible(self.SORT)).first_selected_option.get_attribute("value"))

    def add(self, *products: Product) -> InventoryPage:
        for product in products:
            self.click(test_id(f"add-to-cart-{product.slug}"))
        return self

    def remove(self, product: Product) -> InventoryPage:
        self.click(test_id(f"remove-{product.slug}"))
        return self

    def can_add(self, product: Product) -> bool:
        return self.is_present(test_id(f"add-to-cart-{product.slug}"))

    def can_remove(self, product: Product) -> bool:
        return self.is_present(test_id(f"remove-{product.slug}"))

    def open_product(self, product: Product) -> ProductPage:
        return self._open_product_via(f'[data-test="item-{product.id}-title-link"] {self.NAME[1]}')

    def open_product_by_image(self, product: Product) -> ProductPage:
        return self._open_product_via(f'[data-test="item-{product.id}-img-link"] {self.IMAGE[1]}')

    def _open_product_via(self, selector: str) -> ProductPage:
        # Click the content, not the link: in Firefox the inline link has no clickable area of its own.
        from framework.pages.product_page import ProductPage

        self.click((By.CSS_SELECTOR, selector))
        return self.go_to(ProductPage)

    def image_sources(self) -> list[str | None]:
        return [e.get_attribute("src") for e in self.driver.find_elements(*self.IMAGE)]

    def image_alt_texts(self) -> list[str | None]:
        return [e.get_attribute("alt") for e in self.driver.find_elements(*self.IMAGE)]

    def wait_for_images(self) -> None:
        """Wait until every image has downloaded and decoded."""
        self.wait.until(
            lambda d: d.execute_script(
                "const i=[...document.querySelectorAll(arguments[0])];"
                "return i.length > 0 && i.every(x => x.complete && x.naturalWidth > 0)",
                self.IMAGE[1],
            ),
            "Some product images did not load",
        )
