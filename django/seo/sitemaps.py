from services.models import City
from flatpage.models import NewsPage
from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class IndexPageSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 1

    def items(self):
        return City.objects.all()


class NewsSitemap(Sitemap):
    changefreq = 'never'
    priority = 0.2

    def items(self):
        return NewsPage.objects.all()

    def lastmod(self, obj):
        return obj.modified


class NewsListSitemap(Sitemap):
    priority = 0.5
    changefreq = 'daily'

    def items(self):
        return City.objects.all()

    def location(self, obj):
        return reverse('news:list', args=[obj.slug_name, ])


class DoctorsSchedulerSitemap(Sitemap):
    priority = 0.6
    changefreq = 'daily'

    def items(self):
        return City.objects.all()

    def location(self, obj):
        return reverse('scheduler', args=[obj.slug_name, ])


class StaticViewSitemap(Sitemap):
    priority = 0.5
    changefreq = 'monthly'

    def items(self):
        res = []
        static = ['contacts', 'licences', 'docs', 'info', 'results', 'services']
        for city in City.objects.all():
            res.extend(list(map(lambda x: (x, city.slug_name), static)))
        return res

    def location(self, item):
        return reverse(item[0], args=[item[1],] )