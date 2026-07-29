from decimal import Decimal
from django import forms
from currencies.models import Currency


def _foreign_currency_choices():
    return [(c.code, f"{c.code} - {c.name}") for c in Currency.objects.filter(is_active=True).exclude(code='NGN')]


class ConverterForm(forms.Form):
    """
    Public converter form. The user picks a foreign currency and a direction
    (buying or selling it against NGN) rather than two free-form currency
    pickers — this avoids invalid FX-to-FX combinations entirely.
    """
    DIRECTION_CHOICES = [
        ('foreign_to_ngn', 'Foreign Currency → NGN (I am selling FX)'),
        ('ngn_to_foreign', 'NGN → Foreign Currency (I am buying FX)'),
    ]
    RATE_SOURCE_CHOICES = [
        ('company', "Company Rate"),
        ('market', "Market Reference Rate"),
    ]

    amount = forms.DecimalField(
        min_value=Decimal('0.01'),
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 100'})
    )
    foreign_currency = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    direction = forms.ChoiceField(
        choices=DIRECTION_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    rate_source = forms.ChoiceField(
        choices=RATE_SOURCE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['foreign_currency'].choices = _foreign_currency_choices()