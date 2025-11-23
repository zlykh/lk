from __future__ import unicode_literals
from django.contrib import admin
from .models import IconMain, IconsUrls, CarouselImgs
from django.contrib.sites.models import Site


class IconsUrlsInline(admin.StackedInline):
    model = IconsUrls
    extra = 1


class IconMainAdmin(admin.ModelAdmin):
    inlines = [IconsUrlsInline]


class CarouselAdmin(admin.ModelAdmin):
    model = CarouselImgs
    extra = 1

admin.site.register(IconMain, IconMainAdmin)
admin.site.register(CarouselImgs, CarouselAdmin)
# admin.site.unregister(Site)
