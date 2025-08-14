from __future__ import annotations
from django.db import models
from django.utils import timezone

class ShortURL(models.Model):
    short_code = models.CharField(max_length=64, unique=True, db_index=True)
    original_url = models.URLField(max_length=2048)
    created_at = models.DateTimeField(default=timezone.now)
    expiry_date = models.DateTimeField(null=True, blank=True)
    clicks = models.PositiveIntegerField(default=0)


    def __str__(self):
     return f"/{self.short_code} -> {self.original_url}"


    @property
    def is_expired(self) -> bool:
        return bool(self.expiry_date and timezone.now() > self.expiry_date)

class Click(models.Model):
    short = models.ForeignKey(ShortURL, on_delete=models.CASCADE, related_name='click_events')
    ts = models.DateTimeField(default=timezone.now)
    ip = models.CharField(max_length=64, null=True, blank=True)
    ua = models.TextField(null=True, blank=True)

    def __str__(self):
     return f"Click({self.short.short_code} @ {self.ts:%Y-%m-%d %H:%M:%S})"
