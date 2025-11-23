# encoding: utf-8
from __future__ import unicode_literals
import urllib.request
import django
import os
from bs4 import BeautifulSoup

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "diagnostika_plus.settings")
django.setup()

from services.models import Service, City, BranchOffices, ServiceClass
from flatpage.models import NewsPage


# a = Department.objects.get(pk=1)
# print(a)
#
# services = Service.objects.all()
# for service in services:
#     service.departments.add(a)
import datetime

def load_old_news(filename):
    text = ''
    #NewsPage.objects.all().delete()

    def add_news(items, add_text=''):
        a = NewsPage.objects.filter(slug='old_news_{}'.format(items[0])).count()


        date_add = datetime.datetime.strptime(items[2], "%Y-%m-%d").date()
        tmp_new = NewsPage()
        tmp_new.city = City.objects.all()[0]
        tmp_new.content = items[1] + add_text
        tmp_new.slug = 'old_news_{}'.format(items[0])
        tmp_new.title = items[3]
        tmp_new.created = date_add
        tmp_new.expire_date = date_add
        tmp_new.save()

        tmp_new.created = date_add

    with open(filename, 'r') as f:
        items_copy = None
        f.readline() # skip 1 line
        try:
            while 1:
                line = f.readline()

                def parse_string(str_):
                    try:
                        (a, b, c, d) = str_.split('\t')
                        return a, b, c, d
                    except ValueError as e:
                        return None

                while 1:
                    items = parse_string(line)

                    if items:
                        if items_copy:
                            add_news(items_copy, text + '\n')
                            text = ''
                        items_copy = items
                        break
                    else:
                        text += line
                    line = f.readline()
                    if not line:
                        if items:
                            add_news(items_copy, text+'\n')
                        raise EOFError()
        except EOFError:
            pass


        # print("data = {}, text = {}, title = {}".format(date_add, text, title))
        # tmp_new = NewsPage()
        # tmp_new.city = City.objects.all()[0]
        # tmp_new.content = text
        # tmp_new.slug = 'old_news {}'.format(id)
        # tmp_new.title = title
        # tmp_new.created = date_add
        # tmp_new.expire_date = date_add
        # tmp_new.save()



load_old_news("/home/xkey/1.tsv")



def parse_old_site():
    url = "http://diagnostika-plus.ru/index.php?page=catalog"
    f = urllib.request.urlopen(url)
    a = f.read().decode('cp1251').encode('utf-8')

    soup = BeautifulSoup(a, 'html.parser')
    analizes = soup.select(".admintable tr")
    city = City.objects.all()[0]
    services = Service.objects.all().delete()

    for analise in analizes:
        all_info = analise.find_all('td')
        if all_info:
            name = all_info[0].text
            material = all_info[1].text
            time_to_do = all_info[2].text
            price = float(all_info[3].text)
            offices = [BranchOffices.objects.get(pk=i+1) for i, k in enumerate(all_info[4:]) if k.text == '+']
            service = Service(city=city, name=name, material=material, time_to_done=time_to_do, price=price)
            service.save()
            service.branches.add(*offices)


def add_class_office():
    for service in Service.objects.all():
        material = service.material.lower()
        if 'кров' in material:
            service.material_class = ServiceClass.objects.get(pk=1)
        if 'моч' in material:
            service.material_class = ServiceClass.objects.get(pk=2)
        if 'соск' in material:
            service.material_class = ServiceClass.objects.get(pk=3)
        service.save()
    # for service in ServiceClass.objects.all():
    #     print(service.name, service.id)

from copy import deepcopy

def copy_all_analyzes_to_city(city_id_from, city_id_to):
    services = City.objects.get(pk=city_id_from).service_set.all()
    city_to = City.objects.get(pk=city_id_to)
    for service in services:
        if service.type and (service.type.id == 1):
            new_service = deepcopy(service)
            new_service.id = None
            new_service.city = city_to
            new_service.price = 0
            new_service.time_to_done = ''
            new_service.save()
            new_service.branches = []
            new_service.subcategory.add(*service.subcategory.all())


# copy_all_analyzes_to_city(2, 5)
# add_class_office()
# parse_old_site()