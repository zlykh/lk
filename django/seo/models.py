#encoding: utf-8
from django.db import models
from services.models import City


class MainPages(models.Model):
    city = models.OneToOneField(City, on_delete=models.CASCADE, verbose_name='Город', null=True)
    title = models.CharField(u"Заголовок", max_length=150)
    description = models.TextField(u"Описание", max_length=250)
    keys = models.TextField(u"Ключевые слова", max_length=250)
    main_text = models.TextField(u"Описание для главной", blank=True)

    def __str__(self):
        return self.city.name

    class Meta:
        verbose_name = "Город"
        verbose_name_plural = "Главная страница"


class ServicesPages(models.Model):
    city = models.OneToOneField(City, on_delete=models.CASCADE, null=True)
    title = models.CharField(u"Заголовок", max_length=150)
    description = models.TextField(u"Описание", max_length=250)
    keys = models.TextField(u"Ключевые слова", max_length=250)

    def __str__(self):
        return self.city.name

    class Meta:
        verbose_name = "Город"
        verbose_name_plural = "Услуги"


class ContactPages(models.Model):
    city = models.OneToOneField(City, on_delete=models.CASCADE, null=True)
    title = models.CharField(u"Заголовок", max_length=150)
    description = models.TextField(u"Описание", max_length=250)
    keys = models.TextField(u"Ключевые слова", max_length=250)

    def __str__(self):
        return self.city.name

    class Meta:
        verbose_name = "Город"
        verbose_name_plural = "Контакты"


class NewsPages(models.Model):
    city = models.OneToOneField(City, on_delete=models.CASCADE, null=True)
    title = models.CharField(u"Заголовок", max_length=150)
    description = models.TextField(u"Описание", max_length=250)
    keys = models.TextField(u"Ключевые слова", max_length=250)

    def __str__(self):
        return self.city.name

    class Meta:
        verbose_name = "Город"
        verbose_name_plural = "Список новостей"