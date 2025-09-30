from django.contrib import admin
from .models import CheckRecord,CheckoutItem
# Register your models here.
admin.site.register(CheckRecord)
admin.site.register(CheckoutItem)