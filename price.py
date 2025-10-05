import random

COINS_BASE_PRICE = {
    'USD': (5.0, 6.0),
    'EUR': (5.5, 6.5),
    'ARS': (0.005, 0.01),
    'CNY': (0.7, 0.9),
}

def get_price(original_coin):

    original_coin = original_coin.upper()

    if original_coin in COINS_BASE_PRICE:
        min_val, max_val = COINS_BASE_PRICE[original_coin]
        quote = random.uniform(min_val, max_val)
        return round(quote, 2) 
    else:
        return None
    
def convert_coin(value, original_coin):
    quote = get_price(original_coin=original_coin)

    if quote:
        new_value = value * quote
        return new_value, quote
    else:
        return None, None