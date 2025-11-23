# encoding: utf-8

from django.db import models
from django.contrib.auth.models import AbstractUser
from services.models import City
from django.contrib.auth.models import User
from services.models import City


class CityUsers(models.Model):

    city = models.ForeignKey(City, verbose_name="Название города", on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.username

