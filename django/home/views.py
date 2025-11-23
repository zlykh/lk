from __future__ import unicode_literals
from django.http import HttpResponse, HttpResponseRedirect
from django.template import loader
from diagnostika_plus import common
from django.urls import reverse
from django.shortcuts import get_object_or_404
from services.models import City
import logging
from seo.models import MainPages
from django.core.exceptions import ObjectDoesNotExist


def index(request):
    template = loader.get_template('home/index.html')

    city = common.get_current_city(request)
    if city:
        return HttpResponseRedirect(reverse('index_city', args=(city.slug_name,)))
    else:
        return HttpResponse(template.render({}, request))


def index_city(request, city_slug):
    template = loader.get_template('home/index.html')
    if request.geo['need_redirect']:
        try:
            return HttpResponseRedirect(reverse('index_city', args=(common.get_current_city(request).slug_name,) ))
        except Exception as e:
            logging.warning(e)

    default_context = common.get_default_context(city_slug, request)
    city = get_object_or_404(City, slug_name=city_slug)
    context = dict()
    try:
        context['meta'] = MainPages.objects.get(city=city)
    except ObjectDoesNotExist:
        context['meta'] = None
    show_departments = city.iconsurls_set.all()

    context['show_departments'] = show_departments
    context['news'] = city.newsmainpage_set.get_actual_news()
    context['carousel_imgs'] = city.carouselimgs_set.all().order_by('-order')
    context.update(default_context)
    return HttpResponse(template.render(context, request))


def test(request):
    response = str(request.geo['city'].pk)
    return HttpResponse(response)
