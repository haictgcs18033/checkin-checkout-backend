from django.db import models

# Create your models here.
class CheckRecord(models.Model):
    date_day = models.CharField(max_length=50)
    day_of_week = models.CharField(max_length=10)
    checkin_time = models.TimeField(null=True, blank=True)
    checkin_person = models.CharField(max_length=50, null=True, blank=True)
    checkout_time = models.TimeField(null=True, blank=True)
    checkout_person = models.CharField(max_length=50, null=True, blank=True)
    has_window = models.BooleanField(default=False)
    blinder = models.BooleanField(default=False)
    door = models.BooleanField(default=False)
    air_con = models.BooleanField(default=False)
    light = models.BooleanField(default=False)
    fire = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.date_day}日({self.day_of_week}) - {self.checkin_person}"
class CheckoutItem(models.Model):
    record = models.ForeignKey(CheckRecord, on_delete=models.CASCADE, related_name="checkout_items")
    image_url = models.ImageField(upload_to="record_picture",default="")
    # def __str__(self):
    #     return self.image_url
