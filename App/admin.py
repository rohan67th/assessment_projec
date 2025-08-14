from django.contrib import admin
from .models import ShortURL, Click

@admin.register(ShortURL)
class ShortURLAdmin(admin.ModelAdmin):
    list_display = ("short_code", "original_url", "clicks", "created_at", "expiry_date")
    search_fields = ("short_code", "original_url")
    list_filter = ("created_at",)

@admin.register(Click)
class ClickAdmin(admin.ModelAdmin):
    list_display = ("short", "ts", "ip")
    search_fields = ("short__short_code", "ip", "ua")
    list_filter = ("ts",)
