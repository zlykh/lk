# encoding: utf-8
from __future__ import unicode_literals
from django.db import models
from django.core.validators import RegexValidator
from smart_selects.db_fields import ChainedManyToManyField
from django.urls import reverse
from django.contrib.auth.models import User


class City(models.Model):
    name = models.CharField("Город", max_length=200)
    slug_name = models.SlugField("Имя в URL (английское)", max_length=50)
    phone_regex = RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Номер телефона должен быть в следующем формате:"
                                                                   " '+999999999'. До 15 знаков.")
    phone_number = models.CharField("Номер телефона ('+999999999' формат)", validators=[phone_regex],
                                    max_length=16, blank=True)  # validators should be a list

    phone_region_validator = RegexValidator(regex=r'^[2-5]$', message="Должна быть одна цифра от 2 до 5")
    phone_region_len = models.IntegerField("Количество цифр в коде города (от 2 до 5)",
                                           validators=[phone_region_validator], default=3)

    lat = models.FloatField(u"Широта", default=0.0)
    lon = models.FloatField(u"Долгота", default=0.0)

    users = models.ManyToManyField(User, through='auth_engine.CityUsers', related_name='cities', related_query_name='cities')

    def __str__(self):
        return self.name

    def get_pretty_phone_number(self):
        a = self.phone_number
        b = self.phone_region_len
        return '{}({}){}-{}-{}'.format(a[0:2], a[2:2 + b], a[2 + b:8], a[8:10], a[10:])

    def get_absolute_url(self):
        return reverse('index_city', args=[self.slug_name, ])

    class Meta:
        verbose_name = 'Город'
        verbose_name_plural = 'Города'


class BranchOffices(models.Model):
    address = models.CharField(u"Адрес", max_length=500)
    city = models.ForeignKey(City, verbose_name="Город", on_delete=models.CASCADE)
    description = models.TextField(u"Дополнительная информация (в контактах)", blank=True)
    have_coordinates = models.BooleanField("Использовать координаты", default=False)
    lat = models.FloatField("Широта", null=True, blank=True)
    lon = models.FloatField("Долгота", null=True, blank=True)

    def get_time_of_work(self):
        result = []
        for item in self.openinghours_set.all().order_by('pk'):
            result.append(str(item))
        return result

    def __str__(self):
        return self.address

    def name(self):
        return self.city.name + ':' + self.address

    class Meta:
        verbose_name = 'Филиал'
        verbose_name_plural = 'Филиалы'


class PhoneNumber(models.Model):
    office = models.ForeignKey(BranchOffices, verbose_name="Филиал", on_delete=models.CASCADE)
    phone_regex = RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Номер телефона должен быть в следующем формате:"
                                                                   " '+999999999'. До 15 знаков.")

    phone_number = models.CharField("Номер телефона ('+999999999' формат)", validators=[phone_regex],
                                    max_length=16)  # validators should be a list

    def get_pretty_phone_number(self):
        a = self.phone_number
        b = self.office.city.phone_region_len
        return '{}({}){}-{}-{}'.format(a[0:2], a[2:2 + b], a[2 + b:8], a[8:10], a[10:])

    def __str__(self):
        return self.get_pretty_phone_number()

    class Meta:
        verbose_name = 'Телефон'
        verbose_name_plural = 'Телефоны'


class ServiceClass(models.Model):
    name = models.CharField("Название", max_length=250)
    price = models.DecimalField("Цена", max_digits=8, decimal_places=2)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Класс анализов"
        verbose_name_plural = "Классы анализов"


class ServiceType(models.Model):
    name = models.CharField("Название", max_length=250)
    city = models.ManyToManyField(City, verbose_name="Города")
    plural_name = models.CharField("Название для всех услуг в категории", max_length=100, default=u"ВСЕ")
    order = models.IntegerField("Порядок отображения (чем больше, тем ниже будет отображено", default=0)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория услуги"
        verbose_name_plural = "Категории услуг"
        ordering = ['order', 'pk', ]


class ServiceSubCategory(models.Model):
    name = models.CharField("Название", max_length=250)
    category = models.ForeignKey(ServiceType, on_delete=models.CASCADE,  verbose_name="Категория")
    city = models.ManyToManyField(City, verbose_name="Города")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Подкатергория"
        verbose_name_plural = "Подкатегории"



class Service(models.Model):
    name = models.CharField("Услуга", max_length=250)
    description = models.TextField(u"Описание", blank=True)
    price = models.DecimalField(u"Цена", max_digits=8, decimal_places=2)
    type = models.ForeignKey(ServiceType, verbose_name="Категория", on_delete=models.SET_NULL, null=True)
    subcategory = ChainedManyToManyField(
        ServiceSubCategory,
        chained_field="type",
        chained_model_field="category",
        verbose_name='Подкатегория',
        auto_choose=True,
        blank=True,
    )

    city = models.ForeignKey(City, verbose_name="Город", on_delete=models.CASCADE)
    branches = ChainedManyToManyField(BranchOffices,
                                      chained_field="city",
                                      chained_model_field="city",
                                      auto_choose=True,
                                      verbose_name="Филиалы",
                                      blank=True)
    material = models.CharField("Биоматериал", max_length=200, blank=True)
    time_to_done = models.CharField("Срок исполнения", max_length=100, blank=True)

    material_classes = models.ManyToManyField(ServiceClass, verbose_name="Класс материала", blank=True,
                                              related_name='services')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'


WEEKDAYS = [
    (1, "Понедельник"),
    (2, "Вторник"),
    (3, "Среда"),
    (4, "Четверг"),
    (5, "Пятница"),
    (6, "Суббота"),
    (7, "Воскресенье"),
]



class BaseScheduler(models.Model):
    class Meta:
        abstract = True

    weekday_from = models.IntegerField("С какого дня", choices=WEEKDAYS)
    weekday_to = models.IntegerField("По какой", choices=WEEKDAYS)
    from_hour = models.TimeField("Время открытия", blank=True, null=True)
    to_hour = models.TimeField("Время закрытия", blank=True, null=True)
    is_holiday = models.BooleanField("Выходной", default=False)

    def get_weekday_from_display(self):
        return WEEKDAYS[self.weekday_from - 1][1]

    def get_weekday_to_display(self):
        return WEEKDAYS[self.weekday_to - 1][1]

    def get_open_time(self):
        return '{0:}:{1:02}'.format(self.from_hour.hour, self.from_hour.minute)

    def get_close_time(self):
        return '{0:}:{1:02}'.format(self.to_hour.hour, self.to_hour.minute)

    def __str__(self):
        if self.weekday_to - self.weekday_from == 0:
            days = "{0}".format(self.get_weekday_from_display())
        else:
            days = "{0}-{1}".format(self.get_weekday_from_display(), self.get_weekday_to_display())

        if self.is_holiday:
            time_of_work = ": выходной"
        else:
            time_of_work = " c {0} до {1}".format(self.get_open_time(), self.get_close_time())

        return days + time_of_work


class OpeningHours(BaseScheduler):
    branch = models.ForeignKey(
        BranchOffices, on_delete=models.CASCADE
    )

    class Meta:
        unique_together = (("weekday_from", "branch"),)
        verbose_name = 'Время работы'
        verbose_name_plural = 'Время работы'


class Orders:
    @staticmethod
    def add_service(request, service_id):
        if not request.session.get('orders', None):
            request.session['orders'] = []
        if (Service.objects.filter(pk=service_id).exists()) and (service_id not in request.session['orders']):
            request.session['orders'].append(service_id)
            request.session.modified = True
            return True
        else:
            return False

    @staticmethod
    def remove_service(request, service_id):
        orders = request.session.get('orders', [])
        if service_id in orders:
            orders.remove(service_id)
            request.session.modified = True
            return True
        else:
            return False

    @staticmethod
    def calc_total_price(request):
        orders = Service.objects.filter(pk__in=request.session.get('orders', []))
        supported_items = Orders.get_supported_items(request)
        total_price = 0
        for order in orders:
            total_price += order.price
        for item in supported_items:
            total_price += item.price
        return float(total_price)

    @staticmethod
    def get_offices_for_orders(request):
        orders = Service.objects.filter(pk__in=request.session.get('orders', []))
        offices = None
        for order in orders:
            if offices is None:
                offices = order.branches.all()
            else:
                offices = offices & order.branches.all()

        res = []
        if offices:
            for office in offices.all():
                res.append(office.address)

        return res

    @staticmethod
    def remove_all(request):
        request.session['orders'] = []
        request.session.modified = True

    @staticmethod
    def get_all_orders_models(request):
        return Service.objects.filter(pk__in=request.session.get('orders', []))

    @staticmethod
    def get_all_orders_dict(request):
        Orders.get_supported_items(request)
        orders = Orders.get_all_orders_models(request)
        result = []
        for order in orders:
            result.append({'name': order.name, 'price': float(order.price), 'id': order.pk})
        return result

    @staticmethod
    def is_in_orders(request, service_id):
        if service_id in request.session.get('orders', []):
            return True
        return False

    @staticmethod
    def get_supported_items(request):
        orders = Orders.get_all_orders_models(request)
        # classes = []
        # for order in orders:
        #     pass
        #
        service_classes = ServiceClass.objects.filter(services__in=orders).distinct()
        return service_classes

    @staticmethod
    def get_supported_items_dict(request):
        orders = Orders.get_all_orders_models(request)
        service_classes = ServiceClass.objects.filter(services__in=orders).distinct()
        result = []
        for service in service_classes:
            result.append({'name': service.name, 'price': float(service.price)})

        return result
