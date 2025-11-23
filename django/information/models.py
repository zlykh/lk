#encoding: utf-8

from django.db import models
from services.models import City, BranchOffices, BaseScheduler


class BaseInfo(models.Model):
    city = models.ForeignKey(City, verbose_name="Город", on_delete=models.CASCADE)
    name = models.CharField("Название документа", max_length=500)

    def __str__(self):
        return self.city.name + ': ' + self.name

    class Meta:
        abstract = True


class Document(BaseInfo):
    doc = models.FileField(verbose_name="Документ", upload_to="docs/")

    def __str__(self):
        return self.city.name + ': ' + self.name

    class Meta:
        verbose_name = 'Документ'
        verbose_name_plural = 'Документы'


class Licences(BaseInfo):

    def __str__(self):
        return self.city.name + ': ' + self.name

    class Meta:
        verbose_name = 'Лицензия'
        verbose_name_plural = 'Лицензии'


class LicenceImg(models.Model):
    name = models.CharField(u"Имя", max_length=200)
    img = models.ImageField(verbose_name="Скан", upload_to="licenses/")
    license = models.ForeignKey(Licences, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        verbose_name_plural = 'Сканы лицензий'
        verbose_name = 'Скан'

    def __str__(self):
        return self.name



class Information(models.Model):
    title = models.CharField("Название организации", max_length=350, default="""Общество с ограниченной ответственностью
    Диагностика-плюс""")
    text = models.TextField("Текст")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Юридическая информация'
        verbose_name_plural = 'Юридическая информация'


class Vacancy(models.Model):
    name = models.CharField("Вакансия", max_length=250)
    city = models.ForeignKey(City, verbose_name="Город", on_delete=models.CASCADE, blank=True, null=True)
    is_actual = models.BooleanField("Вакансия открыта", default=True)
    content = models.TextField("Описание", blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Вакансия'
        verbose_name_plural = 'Вакансии'
        ordering = ['is_actual', 'name']


class Doctor(models.Model):
    full_name = models.CharField("ФИО", max_length=300)
    # department = models.ForeignKey(Department, verbose_name="Отделение", on_delete=models.CASCADE)
    # description = models.TextField("Описание", blank=True)
    # branch_office = models.ForeignKey(BranchOffices, verbose_name='Филиал')
    # office = models.CharField("Кабинет", max_length=6)


# class TimeOfWork(BaseScheduler):
#     doctor = models.ForeignKey(
#         Doctor
#     )
#
#     class Meta:
#         unique_together = (("weekday_from", "doctor"),)
#         verbose_name = 'Время работы'
#         verbose_name_plural = 'Время работы'



