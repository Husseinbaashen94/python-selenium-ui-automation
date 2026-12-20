"""Test data for Sauce Demo. The credentials are public and shown on its login page."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

PASSWORD = "secret_sauce"


class Users:
    STANDARD = "standard_user"
    LOCKED_OUT = "locked_out_user"
    PROBLEM = "problem_user"
    PERFORMANCE_GLITCH = "performance_glitch_user"
    ERROR = "error_user"
    VISUAL = "visual_user"


@dataclass(frozen=True)
class Product:
    id: int
    name: str
    price: Decimal

    @property
    def slug(self) -> str:
        """The name as used in the site's button ids. Only spaces are replaced; '.()' are kept."""
        return self.name.lower().replace(" ", "-")


BACKPACK = Product(4, "Sauce Labs Backpack", Decimal("29.99"))
BIKE_LIGHT = Product(0, "Sauce Labs Bike Light", Decimal("9.99"))
BOLT_SHIRT = Product(1, "Sauce Labs Bolt T-Shirt", Decimal("15.99"))
FLEECE_JACKET = Product(5, "Sauce Labs Fleece Jacket", Decimal("49.99"))
ONESIE = Product(2, "Sauce Labs Onesie", Decimal("7.99"))
RED_SHIRT = Product(3, "Test.allTheThings() T-Shirt (Red)", Decimal("15.99"))

# In the site's default order (name, A to Z).
CATALOGUE = (BACKPACK, BIKE_LIGHT, BOLT_SHIRT, FLEECE_JACKET, ONESIE, RED_SHIRT)

TAX_RATE = Decimal("0.08")


@dataclass(frozen=True)
class Customer:
    first_name: str = "Test"
    last_name: str = "Shopper"
    postal_code: str = "50450"


CUSTOMER = Customer()
