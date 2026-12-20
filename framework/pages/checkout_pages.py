"""The three checkout steps: information, overview, complete."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from framework.data import Customer
from framework.pages.base_page import parse_price, test_id
from framework.pages.inventory_page import InventoryPage
from framework.pages.shop_page import ShopPage

if TYPE_CHECKING:
    from framework.pages.cart_page import CartPage


class CheckoutInfoPage(ShopPage):
    path = "/checkout-step-one.html"
    loaded = test_id("checkout-info-container")

    FIRST_NAME = test_id("firstName")
    LAST_NAME = test_id("lastName")
    POSTAL_CODE = test_id("postalCode")
    CONTINUE = test_id("continue")
    CANCEL = test_id("cancel")
    ERROR = test_id("error")

    def fill(self, customer: Customer) -> None:
        self.type(self.FIRST_NAME, customer.first_name)
        self.type(self.LAST_NAME, customer.last_name)
        self.type(self.POSTAL_CODE, customer.postal_code)

    def entered(self) -> Customer:
        """What the form currently holds."""
        values = (
            self.visible(field).get_attribute("value") or ""
            for field in (self.FIRST_NAME, self.LAST_NAME, self.POSTAL_CODE)
        )
        return Customer(*values)

    def submit(self, customer: Customer) -> None:
        """Submit the form without assuming the outcome."""
        self.fill(customer)
        self.click(self.CONTINUE)

    def continue_as(self, customer: Customer) -> CheckoutOverviewPage:
        self.submit(customer)
        return self.go_to(CheckoutOverviewPage)

    def error(self) -> str:
        return self.text(self.ERROR)

    def cancel(self) -> CartPage:
        from framework.pages.cart_page import CartPage

        self.click(self.CANCEL)
        return self.go_to(CartPage)


class CheckoutOverviewPage(ShopPage):
    path = "/checkout-step-two.html"
    loaded = test_id("checkout-summary-container")

    NAME = test_id("inventory-item-name")
    PRICE = test_id("inventory-item-price")
    SUBTOTAL = test_id("subtotal-label")
    TAX = test_id("tax-label")
    TOTAL = test_id("total-label")
    PAYMENT = test_id("payment-info-value")
    SHIPPING = test_id("shipping-info-value")
    FINISH = test_id("finish")
    CANCEL = test_id("cancel")

    def names(self) -> list[str]:
        return self.texts(self.NAME)

    def prices(self) -> list[Decimal]:
        return [parse_price(t) for t in self.texts(self.PRICE)]

    def subtotal_text(self) -> str:
        return self.text(self.SUBTOTAL)

    def subtotal(self) -> Decimal:
        return parse_price(self.subtotal_text())

    def tax(self) -> Decimal:
        return parse_price(self.text(self.TAX))

    def total(self) -> Decimal:
        return parse_price(self.text(self.TOTAL))

    def payment(self) -> str:
        return self.text(self.PAYMENT)

    def shipping(self) -> str:
        return self.text(self.SHIPPING)

    def finish(self) -> CheckoutCompletePage:
        self.click(self.FINISH)
        return self.go_to(CheckoutCompletePage)

    def cancel(self) -> InventoryPage:
        self.click(self.CANCEL)
        return self.go_to(InventoryPage)


class CheckoutCompletePage(ShopPage):
    path = "/checkout-complete.html"
    loaded = test_id("checkout-complete-container")

    HEADER = test_id("complete-header")
    BACK_HOME = test_id("back-to-products")
    GENERATE_PDF = test_id("generate-pdf-order")

    def header(self) -> str:
        return self.text(self.HEADER)

    def generate_pdf(self) -> None:
        self.click(self.GENERATE_PDF)

    def back_home(self) -> InventoryPage:
        self.click(self.BACK_HOME)
        return self.go_to(InventoryPage)
