#encoding: utf-8

from __future__ import unicode_literals
from django.db import models
from django.urls import reverse
import datetime
from services.models import City
from django.utils.html import strip_tags


class NewsQuerySet(models.QuerySet):
    def get_actual_news(self, city, list_of_written):
        return self.get_city_news(city).exclude(pk__in=list_of_written).filter(expire_date__gte=datetime.datetime.now().date())

    def get_city_news(self, city):
        return self.filter(city=city)


class MainNewsQuerySet(models.QuerySet):
    def get_actual_news(self):
        return self.filter(expire_date__gte=datetime.datetime.now().date())

    def get_city_news(self, city):
        return self.filter(city=city)


class NewsPage(models.Model):
    title = models.CharField("Заголовок", max_length=200)
    content = models.TextField("Контент")

    expire_date = models.DateField("Актуально до")
    created = models.DateField(auto_now_add=False)
    modified = models.DateField(auto_now=True)
    city = models.ForeignKey(City, verbose_name="Город", on_delete=models.CASCADE)
    slug = models.SlugField("Отображение в url", max_length=400)

    objects = NewsQuerySet.as_manager()

    def get_absolute_url(self):
        return reverse('news:detail', args=[self.city.slug_name, self.slug])

    def __str__(self):
        return self.title

    def is_actual(self):
        if self.expire_date >= datetime.datetime.now().date():
            return True

    class Meta:
        verbose_name = "Новость"
        verbose_name_plural = "Новости"
        ordering = ["-created"]
        unique_together = (("slug", "city"),)


class NewsMainPage(models.Model):
    # queryset override
    objects = MainNewsQuerySet.as_manager()

    content = models.TextField("Контент")
    expire_date = models.DateField("Актуально до")
    created = models.DateField("Дата создания", auto_now_add=True)
    city = models.ForeignKey(City, verbose_name="Город", on_delete=models.CASCADE)

    def __str__(self):
        return strip_tags(self.content[:40])

    class Meta:
        verbose_name = 'Информация на главной'
        verbose_name_plural = 'Информация на главной'
        ordering = ["-expire_date"]

