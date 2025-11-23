# encoding: utf-8
from __future__ import unicode_literals
from services.models import City, Orders
from django.shortcuts import get_object_or_404
from flatpage.models import NewsPage
from django.core import serializers


def is_city_changed(request):
    selected_city_id = request.GET.get('city', None)
    if selected_city_id:
        try:
            selected_city = City.objects.get(pk=selected_city_id)
        except:
            return False
        if get_current_city(request) != selected_city:
            return True
    return False


def get_default_context(city_slug, request):
    context = {}
    all_city = City.objects.order_by('name')
    context['cities'] = City.objects.all()
    context['cities_json'] = serializers.serialize('json', City.objects.all(),  fields=('name', 'lat', 'lon'))
    current_city = get_object_or_404(City, slug_name=city_slug)
    context['current_city_json'] = serializers.serialize('json', [current_city, ], fields=('name', 'lat', 'lon'))
    context['current_city'] = current_city
    context['branches'] = current_city.branchoffices_set.all().order_by('pk')
    context['phone_number'] = current_city.phone_number
    context['pretty_phone'] = current_city.get_pretty_phone_number()
    context['total_price']  = Orders.calc_total_price(request)
    context['orders_list'] = Orders.get_all_orders_models(request)
    context['count_news'] = NewsPage.objects.get_actual_news(current_city, request.session.get('written_news_ids', [])).count()
    try:
        context['city_selected_flag'] = request.geo['city_selected_flag']
    except Exception:
        pass
    return context


#todo
def get_main_office(city):
    return city.branchoffices_set.all().order_by('pk')[0]


def get_current_city(request):
    if request.geo['city_selected_flag']:
        return request.geo['city']
    else:
        return City.objects.all()[0]

