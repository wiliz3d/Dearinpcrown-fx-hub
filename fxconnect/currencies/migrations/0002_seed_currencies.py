from django.db import migrations

CURRENCIES = [
    ("USD", "US Dollar", "$", "🇺🇸"),
    ("GBP", "British Pound", "£", "🇬🇧"),
    ("EUR", "Euro", "€", "🇪🇺"),
    ("AED", "UAE Dirham", "د.إ", "🇦🇪"),
    ("JPY", "Japanese Yen", "¥", "🇯🇵"),
    ("CAD", "Canadian Dollar", "$", "🇨🇦"),
    ("CNY", "Chinese Yuan", "¥", "🇨🇳"),
    ("GHS", "Ghanaian Cedi", "₵", "🇬🇭"),
    ("NGN", "Nigerian Naira", "₦", "🇳🇬"),
]


def seed(apps, schema_editor):
    Currency = apps.get_model('currencies', 'Currency')
    for code, name, symbol, flag in CURRENCIES:
        Currency.objects.get_or_create(
            code=code, defaults={"name": name, "symbol": symbol, "flag_emoji": flag}
        )


def unseed(apps, schema_editor):
    Currency = apps.get_model('currencies', 'Currency')
    Currency.objects.filter(code__in=[c[0] for c in CURRENCIES]).delete()


class Migration(migrations.Migration):
    dependencies = [('currencies', '0001_initial')]
    operations = [migrations.RunPython(seed, unseed)]