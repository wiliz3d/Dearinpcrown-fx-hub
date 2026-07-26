import uuid
from django.conf import settings
from django.db import models


class Currency(models.Model):
    """
    A currency the company deals in (USD, GBP, EUR, etc).
    NGN is the local/base currency and is seeded alongside the others.
    """
    code = models.CharField(max_length=3, unique=True, help_text="ISO code, e.g. USD")
    name = models.CharField(max_length=100, help_text="e.g. US Dollar")
    symbol = models.CharField(max_length=5, blank=True, help_text="e.g. $")
    flag_emoji = models.CharField(max_length=10, blank=True, help_text="e.g. 🇺🇸")
    is_active = models.BooleanField(default=True, help_text="Show on public site")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Currencies"
        ordering = ['code']

    def __str__(self):
        return self.code


class ExchangeRate(models.Model):
    """
    The company's current buy/sell rate for a currency.
    One row per currency — always the LATEST rate.
    Changes are logged to RateHistory automatically via a pre_save signal.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    currency = models.OneToOneField(
        Currency, on_delete=models.CASCADE, related_name='exchange_rate'
    )
    buy_rate = models.DecimalField(max_digits=12, decimal_places=4)
    sell_rate = models.DecimalField(max_digits=12, decimal_places=4)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['currency__code']

    def __str__(self):
        return f"{self.currency.code}: Buy {self.buy_rate} / Sell {self.sell_rate}"


class RateHistory(models.Model):
    """
    Immutable log of every exchange rate change.
    Created automatically — never edited or added to directly.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    currency = models.ForeignKey(
        Currency, on_delete=models.CASCADE, related_name='rate_history'
    )
    previous_buy_rate = models.DecimalField(max_digits=12, decimal_places=4, null=True)
    previous_sell_rate = models.DecimalField(max_digits=12, decimal_places=4, null=True)
    new_buy_rate = models.DecimalField(max_digits=12, decimal_places=4)
    new_sell_rate = models.DecimalField(max_digits=12, decimal_places=4)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-changed_at']
        verbose_name_plural = "Rate History"

    def __str__(self):
        return f"{self.currency.code} changed at {self.changed_at:%Y-%m-%d %H:%M}"