from django.db.models.signals import pre_save
from django.dispatch import receiver
from .models import ExchangeRate, RateHistory


@receiver(pre_save, sender=ExchangeRate)
def log_rate_change(sender, instance, **kwargs):
    """
    Fires before every ExchangeRate save.
    - On create: logs the initial rate (previous = None).
    - On update: logs old vs new values ONLY if buy or sell actually changed.
    """
    if not instance.pk:
        RateHistory.objects.create(
            currency=instance.currency,
            previous_buy_rate=None,
            previous_sell_rate=None,
            new_buy_rate=instance.buy_rate,
            new_sell_rate=instance.sell_rate,
            changed_by=instance.updated_by,
        )
        return

    try:
        old = ExchangeRate.objects.get(pk=instance.pk)
    except ExchangeRate.DoesNotExist:
        return

    if old.buy_rate != instance.buy_rate or old.sell_rate != instance.sell_rate:
        RateHistory.objects.create(
            currency=instance.currency,
            previous_buy_rate=old.buy_rate,
            previous_sell_rate=old.sell_rate,
            new_buy_rate=instance.buy_rate,
            new_sell_rate=instance.sell_rate,
            changed_by=instance.updated_by,
        )