from django.conf import settings
from django.db import models
from currencies.models import Currency


class MarketRate(models.Model):
    """
    The 'Market Reference Rate' for a currency — separate from the
    company's own ExchangeRate. Acts as BOTH the live value and the
    fallback cache: whatever was last successfully set/fetched is
    what's shown, along with when it was set.
    """
    class Source(models.TextChoices):
        MANUAL = 'MANUAL', 'Manually entered by staff'
        EXTERNAL_API = 'EXTERNAL_API', 'External API'

    currency = models.OneToOneField(
        Currency, on_delete=models.CASCADE, related_name='market_rate'
    )
    buy_rate = models.DecimalField(max_digits=12, decimal_places=4)
    sell_rate = models.DecimalField(max_digits=12, decimal_places=4)
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.MANUAL)
    set_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        help_text="Staff member who last set this manually (blank if set by API)."
    )
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['currency__code']

    def __str__(self):
        return f"{self.currency.code} market ref: Buy {self.buy_rate} / Sell {self.sell_rate}"