from decimal import Decimal, ROUND_HALF_UP

import requests
from django.conf import settings
from django.utils import timezone


class ExchangeRateError(Exception):
    pass


def get_usd_to_cop_rate():
    try:
        response = requests.get(settings.EXCHANGE_API_URL, timeout=settings.EXCHANGE_API_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        rate = data.get("rates", {}).get("COP")
        if rate is None:
            raise ExchangeRateError("COP rate not present in external API response.")
        return Decimal(str(rate)), "external"
    except (requests.RequestException, ValueError, ExchangeRateError):
        fallback = Decimal(str(settings.DEFAULT_COP_RATE))
        if fallback <= 0:
            raise ExchangeRateError("No valid external rate and fallback is invalid.")
        return fallback, "fallback"


def calculate_selling_price(book, margin_percentage=Decimal("40.00")):
    exchange_rate, source = get_usd_to_cop_rate()
    cost_local = Decimal(book.cost_usd) * exchange_rate
    selling_price_local = cost_local * (Decimal("1.00") + (margin_percentage / Decimal("100.00")))
    calculation_timestamp = timezone.now().replace(microsecond=0).isoformat().replace("+00:00", "Z")

    cost_local = cost_local.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    selling_price_local = selling_price_local.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    book.selling_price_local = selling_price_local
    book.save(update_fields=["selling_price_local", "updated_at"])

    return {
        "book_id": book.id,
        "cost_usd": Decimal(book.cost_usd).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        "exchange_rate": exchange_rate,
        "cost_local": cost_local,
        "margin_percentage": Decimal("40.00"),
        "selling_price_local": selling_price_local,
        "currency": "COP",
        "rate_source": source,
        "calculation_timestamp": calculation_timestamp,
    }
