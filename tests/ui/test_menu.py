from framework.data import BACKPACK


def test_menu_opens_and_closes(inventory_page):
    assert not inventory_page.is_menu_open()
    inventory_page.open_menu()
    assert inventory_page.is_menu_open()
    inventory_page.close_menu()
    assert not inventory_page.is_menu_open()


def test_all_items_returns_to_the_list(inventory_page):
    assert inventory_page.open_cart().show_all_items().title() == "Products"


def test_about_links_to_sauce_labs(inventory_page):
    assert inventory_page.about_url() == "https://saucelabs.com/"


def test_reset_empties_the_cart(inventory_page):
    inventory_page.add(BACKPACK)
    inventory_page.reset_app_state()
    assert inventory_page.cart_count() == 0
    assert inventory_page.open_cart().names() == []
