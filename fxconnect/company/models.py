from django.db import models


class CompanyProfile(models.Model):
    """
    Single-row model representing the one Bureau De Change company
    that owns this deployment. Enforced as a singleton via save().
    """
    name = models.CharField(max_length=200, default="DEARINPCROWN FX CONNECT HUB")
    logo = models.ImageField(upload_to='company/logos/', blank=True, null=True)
    description = models.TextField(blank=True)

    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=30, blank=True)
    website = models.URLField(blank=True)

    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default="Nigeria")

    business_hours = models.CharField(
        max_length=255,
        blank=True,
        help_text="e.g. Mon–Fri: 9am–5pm, Sat: 10am–2pm"
    )

    facebook_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    whatsapp_number = models.CharField(max_length=30, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Company Profile"
        verbose_name_plural = "Company Profile"

    def save(self, *args, **kwargs):
        # Enforce singleton: always overwrite row with pk=1
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        # Prevent deletion of the singleton profile
        pass

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return self.name