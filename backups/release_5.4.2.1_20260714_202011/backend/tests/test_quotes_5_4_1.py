from app.modules.quotes.service import QuoteService


def test_item_total_never_negative():
    assert QuoteService._item_total(2, 1000, 3000) == 0


def test_item_total_calculation():
    assert QuoteService._item_total(2, 1000, 500) == 1500
