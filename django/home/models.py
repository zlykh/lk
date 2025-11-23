# encoding: utf-8
from __future__ import unicode_literals
from django.db import models
from services.models import City


class IconMain(models.Model):
    name = models.CharField(u"Название (для главной)", max_length=250, blank=True)
    image = models.ImageField(u"Картинка для главной", upload_to="departments/", null=True, blank=True)
    description = models.TextField(u"Описание (под главой)", blank=True)
    order = models.IntegerField(u"Порядок показа (чем больше номер, тем позже покажется)", default=0)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = u'Направление'
        verbose_name_plural = u'Направления на главной'
        ordering = ('order', 'pk')


class IconsUrls(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, verbose_name="Город")
    icon = models.ForeignKey(IconMain, on_delete=models.CASCADE, verbose_name="Направление")
    url = models.URLField(u"URL", blank=True)

    def __str__(self):
        return self.city.name + ": " + self.url

    class Meta:
        verbose_name = "Ссылки по городам"
        verbose_name_plural = "Ссылки по городам"
        unique_together = (("city", "icon"),)
        ordering = ('icon',)



class CarouselImgs(models.Model):
    name = models.CharField(u"Название", max_length=250, blank=True)
    city = models.ManyToManyField(City, verbose_name="Города")
    image_lg = models.ImageField(u"Изображение большой разрешение", upload_to="carousel/", null=True, blank=True)
    image_md = models.ImageField(u"Изображение средний размер", upload_to="carousel/", null=True, blank=True)
    image_sm = models.ImageField(u"Изображение малый размер", upload_to="carousel/", null=True, blank=True)
    order = models.IntegerField(u"Приоритет (чем больше, тем раньше покажется)", default=0)
    link = models.URLField(u"URL", null=True, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Изображение для слайдера"
        verbose_name_plural = "Изображения для слайдера"

