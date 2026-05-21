from django.contrib import admin
from .models import SiteSettings, ActivityLog


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('system_name', 'theme_mode', 'updated_at')


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('action', 'user', 'description', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('action', 'description')
    date_hierarchy = 'created_at'
