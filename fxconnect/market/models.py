from django.conf import settings
from django.db import models
from currencies.models import Currency


class MarketRate(models.Model):
    """
    A named reference rate for a currency from ONE specific source.
    A currency can have multiple MarketRate rows — one per source —
    so the public site can show a side-by-side comparison.

    is_primary marks which single source is used anywhere the system
    needs just ONE market rate (e.g. the converter's 'Market Reference'
    option). Only one row per currency should be primary — enforced in save().
    """
    class Source(models.TextChoices):
        MANUAL = 'MANUAL', 'Manually entered by staff'
        EXTERNAL_API = 'EXTERNAL_API', 'External API'

    currency = models.ForeignKey(
        Currency, on_delete=models.CASCADE, related_name='market_rates'
    )
    source_name = models.CharField(
        max_length=100,
        help_text="e.g. 'Our Market Desk', 'Official Reference', 'Aboki Reference'"
    )
    source_url = models.URLField(
        blank=True, help_text="Optional — link shown for attribution/credibility"
    )
    buy_rate = models.DecimalField(max_digits=12, decimal_places=4)
    sell_rate = models.DecimalField(max_digits=12, decimal_places=4)
    source_type = models.CharField(max_length=20, choices=Source.choices, default=Source.MANUAL)
    is_primary = models.BooleanField(
        default=False,
        help_text="The default source used by the converter and anywhere only one rate is needed."
    )
    set_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['currency__code', '-is_primary', 'source_name']
        unique_together = ('currency', 'source_name')

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.is_primary:
            # Enforce single primary per currency — unset any others
            MarketRate.objects.filter(
                currency=self.currency, is_primary=True
            ).exclude(pk=self.pk).update(is_primary=False)

    def __str__(self):
        return f"{self.currency.code} — {self.source_name}: Buy {self.buy_rate} / Sell {self.sell_rate}"











# from django.conf import settings
# from django.db import models
# from currencies.models import Currency


# class MarketRate(models.Model):
#     """
#     The 'Market Reference Rate' for a currency — separate from the
#     company's own ExchangeRate. Acts as BOTH the live value and the
#     fallback cache: whatever was last successfully set/fetched is
#     what's shown, along with when it was set.
#     """
#     class Source(models.TextChoices):
#         MANUAL = 'MANUAL', 'Manually entered by staff'
#         EXTERNAL_API = 'EXTERNAL_API', 'External API'

#     currency = models.OneToOneField(
#         Currency, on_delete=models.CASCADE, related_name='market_rate'
#     )
#     buy_rate = models.DecimalField(max_digits=12, decimal_places=4)
#     sell_rate = models.DecimalField(max_digits=12, decimal_places=4)
#     source = models.CharField(max_length=20, choices=Source.choices, default=Source.MANUAL)
#     set_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
#         help_text="Staff member who last set this manually (blank if set by API)."
#     )
#     last_updated = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ['currency__code']

#     def __str__(self):
#         return f"{self.currency.code} market ref: Buy {self.buy_rate} / Sell {self.sell_rate}"