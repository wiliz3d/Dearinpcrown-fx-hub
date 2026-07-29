"""
Currency conversion service layer.

Rules (Bureau De Change logic):
- Converting FOREIGN -> NGN uses the BUY rate (company is buying the FX from the customer).
- Converting NGN -> FOREIGN uses the SELL rate (company is selling FX to the customer).

Rate source can be either:
- 'company' -> currencies.models.ExchangeRate (the company's own published rate)
- 'market'  -> market.services.market_service.get_market_rate() (reference rate)
"""

from decimal import Decimal, ROUND_HALF_UP

from currencies.models import Currency, ExchangeRate
from market.services.market_service import get_market_rate

NGN_CODE = 'NGN'


class ConversionError(Exception):
    """Raised when a conversion cannot be completed (missing rate, bad currency, etc)."""
    pass


def convert(amount: Decimal, from_code: str, to_code: str, rate_source: str = 'company') -> dict:
    """
    Converts `amount` from from_code to to_code.
    Exactly one side must be NGN — this system only quotes FX-vs-NGN, not
    FX-vs-FX cross rates, consistent with the BDC's own rate structure.

    Returns a dict with the result and which rate/direction was used,
    so the UI can clearly explain "which rate is being used" (spec requirement).
    """
    from_code = from_code.upper()
    to_code = to_code.upper()

    if from_code == to_code:
        raise ConversionError("Cannot convert a currency to itself.")

    if from_code != NGN_CODE and to_code != NGN_CODE:
        raise ConversionError("Conversion must be between NGN and a foreign currency.")

    foreign_code = to_code if from_code == NGN_CODE else from_code
    direction = 'ngn_to_foreign' if from_code == NGN_CODE else 'foreign_to_ngn'
    rate_type_used = 'sell' if direction == 'ngn_to_foreign' else 'buy'

    rate_value, last_updated = _get_rate(foreign_code, rate_type_used, rate_source)

    if rate_value is None:
        raise ConversionError(f"No {rate_source} rate is currently available for {foreign_code}.")

    if direction == 'foreign_to_ngn':
        result = amount * rate_value
    else:
        result = amount / rate_value

    result = result.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    return {
        'amount': amount,
        'from_code': from_code,
        'to_code': to_code,
        'result': result,
        'rate_used': rate_value,
        'rate_type_used': rate_type_used,   # 'buy' or 'sell'
        'rate_source': rate_source,          # 'company' or 'market'
        'last_updated': last_updated,
    }


def _get_rate(foreign_code: str, rate_type: str, rate_source: str):
    """Returns (Decimal rate_value, datetime last_updated) or (None, None) if unavailable."""
    if rate_source == 'company':
        try:
            currency = Currency.objects.get(code=foreign_code, is_active=True)
            rate_obj = ExchangeRate.objects.get(currency=currency)
        except (Currency.DoesNotExist, ExchangeRate.DoesNotExist):
            return None, None
        value = rate_obj.buy_rate if rate_type == 'buy' else rate_obj.sell_rate
        return value, rate_obj.last_updated

    elif rate_source == 'market':
        data = get_market_rate(foreign_code)
        if data is None:
            return None, None
        value = data['buy_rate'] if rate_type == 'buy' else data['sell_rate']
        return value, data['last_updated']

    raise ConversionError(f"Unknown rate source: {rate_source}")