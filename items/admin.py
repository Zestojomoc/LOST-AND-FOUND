from django.contrib import admin
from .models import Category, Location, FoundItem, ClaimRequest


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(FoundItem)
class FoundItemAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'category', 'location_found', 'finder', 'status', 'date_found', 'created_at')
    list_filter = ('status', 'category', 'location_found', 'date_found')
    search_fields = ('item_name', 'description')
    date_hierarchy = 'created_at'


@admin.register(ClaimRequest)
class ClaimRequestAdmin(admin.ModelAdmin):
    list_display = ('item', 'claimant', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('item__item_name', 'claimant__full_name')
