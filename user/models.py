from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class Profile(models.Model):
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name="profile",null=True,blank=True)
    image_profile = models.ImageField(upload_to="profile_pictures",default="")
    department = models.CharField(max_length=50,null=True,blank=True)
    country = models.CharField(max_length=50,null=True,blank=True)
    postal_code = models.CharField(max_length=50,null=True,blank=True)
    address = models.CharField(max_length=255,null=True,blank=True)
    city = models.CharField(max_length=50,null=True,blank=True)
    position = models.CharField(max_length=50,null=True,blank=True)
    