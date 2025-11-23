# encoding: utf-8

from __future__ import unicode_literals
from django.http import HttpResponse
from .models import Service, City, Orders, BranchOffices, ServiceType
from diagnostika_plus import common
from django.shortcuts import render
import logging
from django.shortcuts import get_object_or_404
import json
from diagnostika_plus import misc
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.generic import View
from seo.models import ServicesPages
from django.core.exceptions import ObjectDoesNotExist


def get_filtered_services(city, search_pattern="", category=None, subcategory=None, branches=[], sort_by_name='asc'):
    if not branches:
        branches = city.branchoffices_set.all()
    else:
        branches = BranchOffices.objects.filter(pk=branches.pk)

    if not category:
        types = ServiceType.objects.all()
    else:
        types = ServiceType.objects.filter(pk=category)

    services = city.service_set
    search_list = search_pattern.split(' ')
    for search_term in search_list:
        services = services.filter(name__icontains=search_term)

    services = services.filter(branches__in=branches)
    services = services.filter(type__in=types)
    if subcategory:
        services = services.filter(subcategory__pk=subcategory)
    services = services.distinct()
    services_count = services.count()
    branches_count = branches.count()
    results_count_msg = misc.get_num_ending(services_count, ['результат', 'результата', 'результатов'])
    branches_msg = misc.get_num_ending(branches_count, ['филиале', 'филиалах', 'филиалах'])
    show_msg     = misc.get_num_ending(services_count, ['Показан', 'Показано', 'Показано'])

    filter_descr = "{0} {1} {2} в {3} {4} в городе: {5}".format(show_msg, services.count(), results_count_msg,
                                                                branches.count(), branches_msg, city.name)

    if sort_by_name == 'desc':
        services = services.order_by('-name')
    else:
        services = services.order_by('name')

    return services, filter_descr


def get_sort_url(request):
    dict_ = request.GET.copy()
    if request.GET.get('sort', 'asc') == 'asc':
        dict_['sort'] = 'desc'
        sort_type = 'asc'
    else:
        dict_['sort'] = 'asc'
        sort_type = 'desc'
    return sort_type, dict_.urlencode()


class ServicesView(View):
    template = 'services/services.html'
    template_services = 'services/services_list.html'

    def _get_selected_city(self, request, city_slug):
        city = request.GET.get('city', '')
        try:
            if city:
                curr_city = get_object_or_404(City, pk=int(city))
            else:
                curr_city = get_object_or_404(City, slug_name=city_slug)
        except ValueError:
            curr_city = get_object_or_404(City, slug_name=city_slug)

        return curr_city

    def get_filter_fields(self, city):
        fields = []
        for category in city.servicetype_set.all():
            item = dict()
            item['name'] = category.name
            item['id'] = category.pk
            item['subcategories'] = city.servicesubcategory_set.filter(category=category)
            item['have_subcategories'] = item['subcategories'].count() > 0
            fields.append(item)
        return fields

    def _get_services_context(self, request, curr_city):
        sort_type, sort_url = get_sort_url(request)
        search = request.GET.get('search', '')
        category = None
        subcategory = None
        tmp = request.GET.get('category', '').split('_')
        try:
            if tmp:
                if tmp[0] == 'category':
                    category = int(tmp[1])
                elif tmp[0] == 'subcategory':
                    category = int(tmp[1])
                    subcategory = int(tmp[2])
        except ValueError:
            pass
        (services, filter_msg) = get_filtered_services(curr_city,
                                                       category=category, subcategory=subcategory,
                                                       search_pattern=search, sort_by_name=sort_type, )
         # pagination
        paginator = Paginator(services, 15)
        page = request.GET.get('page')
        try:
            services = paginator.page(page)
        except PageNotAnInteger:
            # If page is not an integer, deliver first page.
            services = paginator.page(1)
        except EmptyPage:
            # If page is out of range (e.g. 9999), deliver last page of results.
            services = paginator.page(paginator.num_pages)
        res = {
            'sort_url': sort_url,
            'sort_type': sort_type,
            'filter_msg': filter_msg,
            'selected_category': 'category{0}'.format(category) if category else '',
            'filter_msg': filter_msg,
            'categories': self.get_filter_fields(curr_city),
            'services_list': services,
        }
        return res

    def get(self, request, city_slug):
        curr_city = self._get_selected_city(request, city_slug)

        default_context = common.get_default_context(city_slug, request)

        services_context = self._get_services_context(request, curr_city)

        expand_city = request.GET.get('city', False) and \
                      not (request.GET.get('offices', False) or request.GET.get('category', False))
        expand_offices = request.GET.get('offices', False) and not request.GET.get('category', False)
        context = {
            'cities': City.objects.all(),
            'offices': curr_city.branchoffices_set.all(),
            'expand_city': expand_city,
            'expand_offices': expand_offices,
        }

        try:
            context['meta'] = ServicesPages.objects.get(city__slug_name=city_slug)
        except ObjectDoesNotExist:
            context['meta'] = None

        context.update(default_context)
        context.update(services_context)
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return render(request, self.template_services, context)
        else:
            return render(request, self.template, context)


#######################################################################################################################
# ajax handlers
#######################################################################################################################
def handler_search_ajax(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        city_id = request.GET.get('city', None)
        if city_id:
            city = City.objects.get(pk=city_id)
        else:
            city = common.get_current_city(request)

        services = get_filtered_services(city, search_pattern=request.GET.get('term', ''))[0]
        results = []
        for service in services:
            service_json = {}
            service_json['id'] = service.pk
            service_json['label'] = service.name
            service_json['value'] = service.name
            results.append(service_json)
        data = json.dumps(results)
    else:
        data = 'fail'
    mimetype = 'application/json'
    return HttpResponse(data, mimetype)


def handler_info_service_ajax(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        service_id = request.GET.get('service', None)
        if service_id:
            service = Service.objects.get(pk=int(service_id))

        service_descr = dict()
        service_descr['name'] = service.name
        service_descr['descr'] = service.description
        service_descr['price'] = float(service.price)
        service_descr['offices'] = [office.address for office in service.branches.all()]
        service_descr['material'] = service.material
        service_descr['time_to_done'] = service.time_to_done
        service_descr['in_orders'] = Orders.is_in_orders(request, service_id)
        data = json.dumps(service_descr)
    else:
        data = 'fail'

    mimetype = 'application/json'
    return HttpResponse(data, mimetype)


def handler_cart(request):
    results = {}
    item_id = int(request.POST.get('item_id', None))
    action = request.POST.get('action', None)
    success_flg = True
    if item_id and action:
        if action == 'add':
            success_flg = Orders.add_service(request, item_id)
        elif action == 'remove':
            success_flg = Orders.remove_service(request, item_id)
        elif action == 'remove_all':
            Orders.remove_all(request)
        elif action == 'show_basket':
            pass
        else:
            success_flg = False
            logging.warning('Unknown operation: ' + str(action) + str(request))
    else:
        success_flg = False
        logging.warning('Bad request: ' + str(request))

    results['success'] = success_flg
    results['total_price'] = Orders.calc_total_price(request)
    results['orders'] = Orders.get_all_orders_dict(request)
    results['branches'] = Orders.get_offices_for_orders(request)
    results['supported_items'] = Orders.get_supported_items_dict(request)

    data = json.dumps(results)
    mimetype = 'application/json'
    return HttpResponse(data, mimetype)
