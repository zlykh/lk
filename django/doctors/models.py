# encoding: utf-8

from django.db import models
from services.models import City, BranchOffices
from smart_selects.db_fields import ChainedForeignKey
import logging


class Specialization(models.Model):
    name = models.CharField(u"Спецализация", max_length=200)
    city = models.ManyToManyField(City, verbose_name="Города")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = u"Специацлизации"
        verbose_name = u"Специализация"


class DoctorsQuerySet(models.QuerySet):
    def filter_by_dict(self, city, filter_params={}):
        try:
            if city:
                self = self.filter(city=city)
            if 'office' in filter_params:
                self = self.filter(office__pk=int(filter_params['office']))
            if 'specialization' in filter_params:
                self = self.filter(specialization__pk=int(filter_params['specialization']))
        except Exception as e:
            logging.warning('Bad params in doctors query set:' + str(e))
        return self


class Doctor(models.Model):
    name = models.CharField(u"ФИО", max_length=300)
    specialization = ChainedForeignKey(Specialization,
                                       verbose_name=u"Специализация",
                                       chained_field='city',
                                       chained_model_field='city',
                                       on_delete=models.CASCADE,
                                       null=True)
    description = models.TextField(verbose_name=u"Описание", blank=True)
    city = models.ForeignKey(City, verbose_name=u"Город", on_delete=models.CASCADE, null=True)
    office = ChainedForeignKey(BranchOffices,
                               verbose_name=u"Филиал",
                               chained_field='city',
                               chained_model_field='city',
                               on_delete=models.SET_NULL,
                               null=True)

    objects = DoctorsQuerySet.as_manager()

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = u"Врач"
        verbose_name_plural = u"Врачи"


class Scheduler(models.Model):
    doctor = models.OneToOneField(Doctor, on_delete=models.CASCADE,  verbose_name=u"Доктор")
    text = models.TextField(u"Время работы")

    def __str__(self):
        return u"Расписание %s" % self.doctor.name

    class Meta:
        verbose_name_plural = u"Расписание врачей"
        verbose_name = u"расписание"