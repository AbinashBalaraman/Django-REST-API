from django.conf import settings
from django.db import models

class Category(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
    class Meta:
        ordering = ["name", "pk"]
        constraints = [models.UniqueConstraint(fields=["owner","name"], name="catalog_owner_category")]

class Drink(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.RESTRICT, related_name="drinks")
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True, max_length=2000)
    class Meta:
        ordering = ["name", "pk"]

class Event(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    payload = models.JSONField()
    state = models.CharField(max_length=12, default="pending")
    received_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True)
    class Meta:
        ordering = ["-pk"]
