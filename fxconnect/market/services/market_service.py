"""
Market reference rate service layer.

Responsibility: return the current market reference rate for a currency,
regardless of whether the data comes from a manual entry or an external API.

Design:
- MARKET_DATA_MODE in settings/.env controls behavior:
    'MANUAL'   -> always read from the MarketRate table (staff-entered).
    'EXTERNAL' -> attempt a live API call; on ANY failure, fall back to
                  the last successfully stored MarketRate row and flag
                  the response as stale/fallback.
- Never raises to the caller. Views should never crash because of this
  service — that's the whole point of Section 10 (fallback system).
"""
import logging
from decimal import Decimal, InvalidOperation

import requests
from django.conf import settings
from django.utils import timezone

from currencies.models import Currency
from market.models import MarketRate

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT_SECONDS = 5


def get_market_rate(currency_code: str) -> dict:
    """
    Returns a dict describing the market reference rate for one currency:
        {
            "currency": "USD",
            "buy_rate": Decimal,
            "sell_rate": Decimal,
            "is_live": bool,          # True if this came from a fresh API call
            "is_stale_fallback": bool,# True if API failed and we used cache
            "last_updated": datetime,
            "message": str or None,  # user-facing note, e.g. "temporarily unavailable"
        }
    Returns None if no data exists at all (never fetched, never set manually).
    """
    mode = getattr(settings, 'MARKET_DATA_MODE', 'MANUAL')

    try:
        currency = Currency.objects.get(code=currency_code, is_active=True)
    except Currency.DoesNotExist:
        logger.warning("Market rate requested for unknown currency: %s", currency_code)
        return None

    cached = MarketRate.objects.filter(currency=currency).first()

    if mode == 'MANUAL':
        return _format_from_cache(cached, is_live=False)

    # EXTERNAL mode: try the live API first
    live_data = _fetch_from_external_api(currency_code)
    if live_data is not None:
        # Success — persist as the new cache for future fallbacks
        cached, _ = MarketRate.objects.update_or_create(
            currency=currency,
            defaults={
                'buy_rate': live_data['buy_rate'],
                'sell_rate': live_data['sell_rate'],
                'source': MarketRate.Source.EXTERNAL_API,
                'set_by': None,
            }
        )
        return _format_from_cache(cached, is_live=True)

    # API failed — fall back to last known good value, don't crash
    logger.warning("External market API failed for %s — using fallback cache.", currency_code)
    return _format_from_cache(cached, is_live=False, stale_fallback=True)


def _format_from_cache(cached: MarketRate | None, is_live: bool, stale_fallback: bool = False) -> dict | None:
    if cached is None:
        return None

    message = None
    if stale_fallback:
        message = "Market data temporarily unavailable. Showing last known reference rate."

    return {
        "currency": cached.currency.code,
        "buy_rate": cached.buy_rate,
        "sell_rate": cached.sell_rate,
        "is_live": is_live,
        "is_stale_fallback": stale_fallback,
        "last_updated": cached.last_updated,
        "message": message,
    }


def _fetch_from_external_api(currency_code: str) -> dict | None:
    """
    Placeholder for a real, vetted external market-data provider.
    Currently disabled — MARKET_DATA_MODE defaults to 'MANUAL' in settings.

    Once you've chosen and confirmed a reliable, terms-compliant provider,
    replace the request logic below with that provider's actual endpoint,
    auth scheme, and response shape. Keep everything else (timeout handling,
    validation, exception isolation) as-is.
    """
    api_key = getattr(settings, 'MARKET_API_KEY', '')
    if not api_key:
        logger.info("MARKET_API_KEY not set — skipping external fetch.")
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

        buy_rate = Decimal(str(data["buy"]))
        sell_rate = Decimal(str(data["sell"]))

        return {"buy_rate": buy_rate, "sell_rate": sell_rate}

    except requests.Timeout:
        logger.error("Market API timed out for %s", currency_code)
    except requests.ConnectionError:
        logger.error("Market API connection error for %s", currency_code)
    except requests.HTTPError as e:
        logger.error("Market API returned HTTP error for %s: %s", currency_code, e)
    except (KeyError, InvalidOperation, ValueError) as e:
        logger.error("Market API returned invalid/unexpected data for %s: %s", currency_code, e)
    except Exception as e:
        logger.exception("Unexpected market API error for %s: %s", currency_code, e)

    return None