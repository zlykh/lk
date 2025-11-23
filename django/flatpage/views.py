from __future__ import unicode_literals
from django.shortcuts import render
# Create your views here.
from . import models
from django.views import generic
from diagnostika_plus import common
from django.shortcuts import get_object_or_404
from services.models import City
from django.http import HttpResponseRedirect
from django.urls import reverse
import logging
from .models import NewsPage


class NewsDetail(generic.DetailView):
    model = NewsPage
    template_name = 'flatpage/news_detail.html'

    def get_context_data(self, **kwargs):
        # Call the base implementation first to get a context
        context = super(NewsDetail, self).get_context_data(**kwargs)
        # Add in a QuerySet of all the books
        default_context = common.get_default_context(self.kwargs['city_slug'], self.request)
        context.update(default_context)
        return context

    def get(self, request, *args, **kwargs):
        if request.session.get('written_news_ids', None) is None:
            request.session['written_news_ids'] = []
        news = get_object_or_404(NewsPage, slug=kwargs['slug'])
        if news.pk not in request.session['written_news_ids']:
            request.session['written_news_ids'].append(news.pk)
        return super(NewsDetail, self).get(request, args, kwargs)


class News(generic.ListView):
    template_name = 'flatpage/news_list.html'
    paginate_by = 10

    def get_queryset(self):
        current_city = get_object_or_404(City, slug_name=self.kwargs['city_slug'])
        return models.NewsPage.objects.get_city_news(current_city)

    def get(self, request, *args, **kwargs):
        city_slug = self.kwargs['city_slug']
        curr_city = get_object_or_404(City, slug_name=city_slug)
        request.session['written_news_ids'] = list(NewsPage.objects.all().values_list('id', flat=True))
        if common.is_city_changed(request):
            try:
                common.set_current_city_by_id(request, request.GET['city'])
                if curr_city != common.get_current_city(request):
                    return HttpResponseRedirect(reverse('news:list', args=(common.get_current_city(request).slug_name,) ))
            except Exception as e:
                logging.warning(e)
        return super(News, self).get(request, args, kwargs)

    def get_context_data(self, **kwargs):
        # Call the base implementation first to get a context
        context = super(News, self).get_context_data(**kwargs)
        # Add in a QuerySet of all the books
        default_context = common.get_default_context(self.kwargs['city_slug'], self.request)
        context.update(default_context)
        return context