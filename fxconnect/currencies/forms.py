from django import forms
from .models import ExchangeRate, Currency


class ExchangeRateForm(forms.ModelForm):
    class Meta:
        model = ExchangeRate
        fields = ['currency', 'buy_rate', 'sell_rate']
        widgets = {
            'currency': forms.Select(attrs={'class': 'form-select'}),
            'buy_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
            'sell_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            # Editing: lock which currency this rate belongs to
            self.fields['currency'].disabled = True
        else:
            # Adding: only offer currencies that don't already have a rate
            self.fields['currency'].queryset = Currency.objects.filter(
                exchange_rate__isnull=True, is_active=True
            )


class CurrencyForm(forms.ModelForm):
    class Meta:
        model = Currency
        fields = ['code', 'name', 'symbol', 'flag_emoji', 'is_active']
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'symbol': forms.TextInput(attrs={'class': 'form-control'}),
            'flag_emoji': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }