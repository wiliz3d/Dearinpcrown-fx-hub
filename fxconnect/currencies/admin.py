from django.contrib import admin
from .models import Currency, ExchangeRate, RateHistory


@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'symbol', 'is_active')
    list_editable = ('is_active',)
    search_fields = ('code', 'name')


@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ('currency', 'buy_rate', 'sell_rate', 'updated_by', 'last_updated')
    readonly_fields = ('last_updated',)

    def save_model(self, request, obj, form, change):
        # Stamp who made the change — the signal reads this to log it correctly
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(RateHistory)
class RateHistoryAdmin(admin.ModelAdmin):
    list_display = (
        'currency', 'previous_buy_rate', 'new_buy_rate',
        'previous_sell_rate', 'new_sell_rate', 'changed_by', 'changed_at'
    )
    readonly_fields = [f.name for f in RateHistory._meta.fields]

    def has_add_permission(self, request):
        return False  # only ever created by the signal

    def has_change_permission(self, request, obj=None):
        return False  # immutable audit log