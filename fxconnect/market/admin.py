from django.contrib import admin
from .models import MarketRate


@admin.register(MarketRate)
class MarketRateAdmin(admin.ModelAdmin):
    list_display = ('currency', 'source_name', 'buy_rate', 'sell_rate', 'is_primary', 'source_type', 'last_updated')
    list_filter = ('currency', 'is_primary', 'source_type')
    readonly_fields = ('last_updated',)

    def save_model(self, request, obj, form, change):
        obj.source_type = MarketRate.Source.MANUAL
        obj.set_by = request.user
        super().save_model(request, obj, form, change)






# from django.contrib import admin
# from .models import MarketRate


# @admin.register(MarketRate)
# class MarketRateAdmin(admin.ModelAdmin):
#     list_display = ('currency', 'buy_rate', 'sell_rate', 'source', 'set_by', 'last_updated')
#     readonly_fields = ('last_updated',)

#     def save_model(self, request, obj, form, change):
#         # Any manual admin save is stamped as MANUAL and attributed to the editor
#         obj.source = MarketRate.Source.MANUAL
#         obj.set_by = request.user
#         super().save_model(request, obj, form, change)