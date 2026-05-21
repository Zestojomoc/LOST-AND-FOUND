from django.db import models
from django.conf import settings


class SiteSettings(models.Model):
    """Singleton model for site-wide appearance settings."""

    THEME_CHOICES = [
        ('light', 'Light Mode'),
        ('dark', 'Dark Mode'),
    ]

    system_name = models.CharField(max_length=200, default='Campus Lost & Found')
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    background_color = models.CharField(max_length=7, default='#F5F0EB')
    primary_color = models.CharField(max_length=7, default='#4A6741')
    accent_color = models.CharField(max_length=7, default='#D4A574')
    text_color = models.CharField(max_length=7, default='#2D3436')
    theme_mode = models.CharField(max_length=5, choices=THEME_CHOICES, default='light')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'

    def __str__(self):
        return self.system_name

    def save(self, *args, **kwargs):
        # Enforce singleton — always use pk=1
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        """Load or create the singleton settings instance."""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj


class ActivityLog(models.Model):
    """Logs user actions throughout the system."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activity_logs'
    )
    action = models.CharField(max_length=100)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Activity Log'
        verbose_name_plural = 'Activity Logs'

    def __str__(self):
        return f'{self.action} — {self.created_at:%Y-%m-%d %H:%M}'
