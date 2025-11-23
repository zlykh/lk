from __future__ import unicode_literals
from django.contrib import admin
from .models import NewsPage, NewsMainPage
from django.db.models import TextField
from tinymce.widgets import TinyMCE
from common.admin_mixins import FilterByUserCityMixin


class NewsPageAdmin(FilterByUserCityMixin, admin.ModelAdmin):
    list_display = ("title", "created")
    prepopulated_fields = {"slug": ("title",)}
    formfield_overrides = {TextField: {'widget': TinyMCE(attrs={'cols': 80, 'rows': 30})}}


class MainPageNewsAdmin(admin.ModelAdmin):
    list_display = ("__str__", "expire_date")
    formfield_overrides = {TextField: {'widget': TinyMCE(attrs={'cols': 80, 'rows': 10})}}
    fields = ('content', 'expire_date', 'city')

admin.site.register(NewsPage, NewsPageAdmin)
admin.site.register(NewsMainPage, MainPageNewsAdmin)