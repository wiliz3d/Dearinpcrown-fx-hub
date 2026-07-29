"""
Market reference rate service layer.

get_market_rate(code)      -> the PRIMARY source's rate for one currency
                               (used by the converter and anywhere a single
                               market figure is needed).
get_all_market_rates(code) -> every source's rate for one currency, for
                               the public comparison page.

External API fetching stays isolated and pluggable exactly as before —
only now it's tied to whichever MarketRate row has source_type=EXTERNAL_API,
rather than being the only possible source for a currency.
"""
import logging
from decimal import Decimal, InvalidOperation

import requests
from django.conf import settings

from currencies.models import Currency
from market.models import MarketRate

logger = logging.getLogger(__name__)
REQUEST_TIMEOUT_SECONDS = 5


def get_market_rate(currency_code: str) -> dict | None:
    """Returns the PRIMARY source's rate dict for a currency, or None."""
    try:
        currency = Currency.objects.get(code=currency_code, is_active=True)
    except Currency.DoesNotExist:
        return None

    primary = MarketRate.objects.filter(currency=currency, is_primary=True).first()
    if primary is None:
        # No primary set yet — fall back to the first available source
        primary = MarketRate.objects.filter(currency=currency).first()

    return _refresh_and_format(primary) if primary else None


def get_all_market_rates(currency_code: str) -> list[dict]:
    """Returns a list of rate dicts, one per source, for comparison display."""
    try:
        currency = Currency.objects.get(code=currency_code, is_active=True)
    except Currency.DoesNotExist:
        return []

    sources = MarketRate.objects.filter(currency=currency)
    return [_refresh_and_format(source) for source in sources]


def _refresh_and_format(rate_row: MarketRate) -> dict:
    """
    If this row is an EXTERNAL_API source, try a live fetch and update the
    row on success. On failure, silently keep serving the last stored value
    (the fallback system) and flag it as stale.
    """
    is_live = False
    stale_fallback = False

    if rate_row.source_type == MarketRate.Source.EXTERNAL_API:
        live_data = _fetch_from_external_api(rate_row.currency.code)
        if live_data is not None:
            rate_row.buy_rate = live_data['buy_rate']
            rate_row.sell_rate = live_data['sell_rate']
            rate_row.save()
            is_live = True
        else:
            stale_fallback = True

    message = None
    if stale_fallback:
        message = "Live data temporarily unavailable. Showing last known reference rate."

    return {
        "currency": rate_row.currency.code,
        "source_name": rate_row.source_name,
        "source_url": rate_row.source_url,
        "buy_rate": rate_row.buy_rate,
        "sell_rate": rate_row.sell_rate,
        "is_primary": rate_row.is_primary,
        "is_live": is_live,
        "is_stale_fallback": stale_fallback,
        "last_updated": rate_row.last_updated,
        "message": message,
    }


def _fetch_from_external_api(currency_code: str) -> dict | None:
    """
    Placeholder for a real, vetted external market-data provider
    (e.g. a licensed baseline FX API). Only rows explicitly marked
    source_type=EXTERNAL_API in the dashboard will call this.
    """
    api_key = getattr(settings, 'MARKET_API_KEY', '')
    if not api_key:
        return None

    try:
        response = requests.get(
            "https://api.example-provider.com/v1/rates",  # replace with real, vetted endpoint
            params={"base": "NGN", "symbol": currency_code},
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        data = response.json()
        return {
            "buy_rate": Decimal(str(data["buy"])),
            "sell_rate": Decimal(str(data["sell"])),
        }
    except requests.Timeout:
        logger.error("Market API timed out for %s", currency_code)
    except requests.ConnectionError:
        logger.error("Market API connection error for %s", currency_code)
    except requests.HTTPError as e:
        logger.error("Market API HTTP error for %s: %s", currency_code, e)
    except (KeyError, InvalidOperation, ValueError) as e:
        logger.error("Market API invalid data for %s: %s", currency_code, e)
    except Exception as e:
        logger.exception("Unexpected market API error for %s: %s", currency_code, e)

    return None






# """
# Market reference rate service layer.

# Responsibility: return the current market reference rate for a currency,
# regardless of whether the data comes from a manual entry or an external API.

# Design:
# - MARKET_DATA_MODE in settings/.env controls behavior:
#     'MANUAL'   -> always read from the MarketRate table (staff-entered).
#     'EXTERNAL' -> attempt a live API call; on ANY failure, fall back to
#                   the last successfully stored MarketRate row and flag
#                   the response as stale/fallback.
# - Never raises to the caller. Views should never crash because of this
#   service — that's the whole point of Section 10 (fallback system).
# """
# import logging
# from decimal import Decimal, InvalidOperation

# import requests
# from django.conf import settings
# from django.utils import timezone

# from currencies.models import Currency
# from market.models import MarketRate

# logger = logging.getLogger(__name__)

# REQUEST_TIMEOUT_SECONDS = 5


# def get_market_rate(currency_code: str) -> dict:
#     """
#     Returns a dict describing the market reference rate for one currency:
#         {
#             "currency": "USD",
#             "buy_rate": Decimal,
#             "sell_rate": Decimal,
#             "is_live": bool,          # True if this came from a fresh API call
#             "is_stale_fallback": bool,# True if API failed and we used cache
#             "last_updated": datetime,
#             "message": str or None,  # user-facing note, e.g. "temporarily unavailable"
#         }
#     Returns None if no data exists at all (never fetched, never set manually).
#     """
#     mode = getattr(settings, 'MARKET_DATA_MODE', 'MANUAL')

#     try:
#         currency = Currency.objects.get(code=currency_code, is_active=True)
#     except Currency.DoesNotExist:
#         logger.warning("Market rate requested for unknown currency: %s", currency_code)
#         return None

#     cached = MarketRate.objects.filter(currency=currency).first()

#     if mode == 'MANUAL':
#         return _format_from_cache(cached, is_live=False)

#     # EXTERNAL mode: try the live API first
#     live_data = _fetch_from_external_api(currency_code)
#     if live_data is not None:
#         # Success — persist as the new cache for future fallbacks
#         cached, _ = MarketRate.objects.update_or_create(
#             currency=currency,
#             defaults={
#                 'buy_rate': live_data['buy_rate'],
#                 'sell_rate': live_data['sell_rate'],
#                 'source': MarketRate.Source.EXTERNAL_API,
#                 'set_by': None,
#             }
#         )
#         return _format_from_cache(cached, is_live=True)

#     # API failed — fall back to last known good value, don't crash
#     logger.warning("External market API failed for %s — using fallback cache.", currency_code)
#     return _format_from_cache(cached, is_live=False, stale_fallback=True)


# def _format_from_cache(cached: MarketRate | None, is_live: bool, stale_fallback: bool = False) -> dict | None:
#     if cached is None:
#         return None

#     message = None
#     if stale_fallback:
#         message = "Market data temporarily unavailable. Showing last known reference rate."

#     return {
#         "currency": cached.currency.code,
#         "buy_rate": cached.buy_rate,
#         "sell_rate": cached.sell_rate,
#         "is_live": is_live,
#         "is_stale_fallback": stale_fallback,
#         "last_updated": cached.last_updated,
#         "message": message,
#     }


# def _fetch_from_external_api(currency_code: str) -> dict | None:
#     """
#     Placeholder for a real, vetted external market-data provider.
#     Currently disabled — MARKET_DATA_MODE defaults to 'MANUAL' in settings.

#     Once you've chosen and confirmed a reliable, terms-compliant provider,
#     replace the request logic below with that provider's actual endpoint,
#     auth scheme, and response shape. Keep everything else (timeout handling,
#     validation, exception isolation) as-is.
#     """
#     api_key = getattr(settings, 'MARKET_API_KEY', '')
#     if not api_key:
#         logger.info("MARKET_API_KEY not set — skipping external fetch.")
#         return None

#     try:
#         response = requests.get(
#             "https://api.example-provider.com/v1/rates",  # replace with real, vetted endpoint
#             params={"base": "NGN", "symbol": currency_code},
#             headers={"Authorization": f"Bearer {api_key}"},
#             timeout=REQUEST_TIMEOUT_SECONDS,
#         )
#         response.raise_for_status()
#         data = response.json()

#         buy_rate = Decimal(str(data["buy"]))
#         sell_rate = Decimal(str(data["sell"]))

#         return {"buy_rate": buy_rate, "sell_rate": sell_rate}

#     except requests.Timeout:
#         logger.error("Market API timed out for %s", currency_code)
#     except requests.ConnectionError:
#         logger.error("Market API connection error for %s", currency_code)
#     except requests.HTTPError as e:
#         logger.error("Market API returned HTTP error for %s: %s", currency_code, e)
#     except (KeyError, InvalidOperation, ValueError) as e:
#         logger.error("Market API returned invalid/unexpected data for %s: %s", currency_code, e)
#     except Exception as e:
#         logger.exception("Unexpected market API error for %s: %s", currency_code, e)

#     return None