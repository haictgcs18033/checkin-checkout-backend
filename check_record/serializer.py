from rest_framework import serializers
from .models import CheckRecord,CheckoutItem
class CheckoutItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CheckoutItem
        fields = ["id","record","image_url"]
class CheckRecordSerializer(serializers.ModelSerializer):
    checkout_items = CheckoutItemSerializer(many=True,read_only=True)
    class Meta:
        model = CheckRecord
        fields = [
            "id",
            "date_day",
            "day_of_week",
            "checkin_time",
            "checkin_person",
            "checkout_time",
            "checkout_person",
            "has_window",
            "blinder",
            "door",
            "air_con",
            "light",
            "fire",
            "checkout_items",  # include nested items
        ]
