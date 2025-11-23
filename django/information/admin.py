from __future__ import unicode_literals
from django.contrib import admin
from .models import Licences, Document, Information, Vacancy
from django.db.models import TextField
from tinymce.widgets import TinyMCE
from .models import LicenceImg


class InformationAdmin(admin.ModelAdmin):
    formfield_overrides = {TextField: {'widget': TinyMCE(attrs={'cols': 80, 'rows': 30})}}


class LicImgInline(admin.StackedInline):
    model = LicenceImg
    extra = 1


class LicenceAdmin(admin.ModelAdmin):
    inlines = (LicImgInline,)


class VacancyAdmin(admin.ModelAdmin):
    formfield_overrides = {TextField: {'widget': TinyMCE(attrs={'cols': 80, 'rows': 30})}}
    list_filter = ['city', ]
    list_display = ['name', 'is_actual', 'city']


admin.site.register(Licences, LicenceAdmin)
admin.site.register(Document)
admin.site.register(Information, InformationAdmin)
admin.site.register(Vacancy, VacancyAdmin)