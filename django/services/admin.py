# encoding: utf-8

from __future__ import unicode_literals
from django.contrib import admin
from .models import Service, BranchOffices, City, ServiceClass, OpeningHours, ServiceType, ServiceSubCategory
from .models import PhoneNumber
from django.utils.translation import gettext_lazy as _
from common.admin_mixins import FilterByUserCityMixin
from django.urls import re_path
from django.template.response import TemplateResponse
from django.http.response import HttpResponseRedirect
from django.urls import reverse
from django.contrib.contenttypes.models import ContentType
from .forms import AddServiceToOfficeAdminForm, ServiceAdminForm


class NotFilledServicesFilter(admin.SimpleListFilter):
    title = _('Проверка заполнения')

    # Parameter for the filter that will be used in the URL query.
    parameter_name = 'category_filled'

    def lookups(self, request, model_admin):
        """
        Returns a list of tuples. The first element in each
        tuple is the coded value for the option that will
        appear in the URL query. The second element is the
        human-readable name for the option that will appear
        in the right sidebar.
        """
        return (
            ('1', _('Не заполнена категория')),
            ('2', _('Не заполнена подкатегория')),
            ('3', _('Не заполнен филиал')),
        )

    def queryset(self, request, queryset):
        if self.value() == '1':
            return queryset.filter(type=None)

        if self.value() == '2':
            tmp = queryset.exclude(type=None).filter(subcategory=None).filter(type__servicesubcategory__in=ServiceSubCategory.objects.all())
            return tmp.distinct()

        if self.value() == '3':
            return queryset.filter(branches=None)


class ServiceAdmin(FilterByUserCityMixin, admin.ModelAdmin):
    form = ServiceAdminForm
    search_fields = ['name', ]
    list_display = ['name', 'city', 'price']
    list_filter = (NotFilledServicesFilter, 'city', 'type', 'branches')

    actions = ['add_to_office', 'remove_from_office']

    def add_to_office(self, request, queryset):
        pks = [str(item.pk) for item in queryset.all()]
        return HttpResponseRedirect("%s/?ids=%s" % (reverse('admin:add_to_office_page'), ",".join(pks)))
    add_to_office.short_description = u"Добавить выбранные услуги к филиалу"

    def remove_from_office(self, request, queryset):
        pks = [str(item.pk) for item in queryset.all()]
        return HttpResponseRedirect("%s/?ids=%s" % (reverse('admin:remove_from_office_page'), ",".join(pks)))
    remove_from_office.short_description = u"Удалить выбранные услуги из филиала"

    def get_urls(self):
        urls = super(ServiceAdmin, self).get_urls()
        my_urls = [
            re_path(r'^add_to_office/*$', self.add_to_office_page_view, name='add_to_office_page'),
            re_path(r'^remove_from_office_page/*$', self.remove_from_office_page_view, name='remove_from_office_page'),

        ]
        return my_urls + urls

    @staticmethod
    def _add_services_to_branches(services, branch):
        errors = []
        for service in services:
            if not service.branches.filter(pk=branch.pk).exists():
                if service.city != branch.city:
                    errors.append(u"Город филиала ({0} - {1}) не совпадает с городом услуги ({2} - {3}), "
                                  u"не был добавлен".format(branch.address, branch.city.name,
                                                            service.name, service.city.name))
                else:
                    service.branches.add(branch)
                    service.save()
        return errors

    @staticmethod
    def _remove_services_from_branches(services, branch):
        errors = []
        for service in services:
            if not service.branches.filter(pk=branch.pk).exists():
                if service.city != branch.city:
                    errors.append(u"Город филиала ({0} - {1}) не совпадает с городом услуги ({2} - {3}), "
                                  u"не был добавлен".format(branch.address, branch.city.name,
                                                            service.name, service.city.name))
                else:
                    service.branches.remove(branch)
                    service.save()
        return errors

    def remove_from_office_page_view(self, request):
        try:
            ids = [int(item) for item in request.GET.get('ids', '').split(',')]
        except ValueError:
            ids = []
        services = Service.objects.all().filter(pk__in=ids)

        errors = {}
        if request.method == 'POST':
            form = AddServiceToOfficeAdminForm(request, request.POST)
            if form.is_valid():
                errors = self._remove_services_from_branches(services, form.cleaned_data['branches'])
                if not errors:
                    return HttpResponseRedirect(reverse("admin:services_service_changelist"))

        form = AddServiceToOfficeAdminForm(request)
        context = dict(
            # Include common variables for rendering the admin template.
            self.admin_site.each_context(request),
            form=form,
            services=services,
            errors=errors,
            title_action="Из филиала будут удалены следующие услуги:"
        )
        return TemplateResponse(request, "admin/add_services_to_office.html", context)

    def add_to_office_page_view(self, request):
        try:
            ids = [int(item) for item in request.GET.get('ids', '').split(',')]
        except ValueError:
            ids = []
        services = Service.objects.all().filter(pk__in=ids)

        errors = {}
        if request.method == 'POST':
            form = AddServiceToOfficeAdminForm(request, request.POST)
            if form.is_valid():
                errors = self._add_services_to_branches(services, form.cleaned_data['branches'])
                if not errors:
                    return HttpResponseRedirect(reverse("admin:services_service_changelist"))

        form = AddServiceToOfficeAdminForm(request)
        context = dict(
            # Include common variables for rendering the admin template.
            self.admin_site.each_context(request),
            form=form,
            services=services,
            errors=errors,
            title_action="К выбранному филиалу будут добавлены следующие услуги:"
        )
        return TemplateResponse(request, "admin/add_services_to_office.html", context)


class OpenHoursInline(admin.StackedInline):
    model = OpeningHours
    extra = 2


class PhoneNumberInline(admin.StackedInline):
    model = PhoneNumber
    extra = 1


class OfficeAdmin(FilterByUserCityMixin, admin.ModelAdmin):
    inlines = [PhoneNumberInline, OpenHoursInline]
    list_filter = ('city', )


class SubCategoryInline(admin.StackedInline):
    model = ServiceSubCategory
    extra = 1


class ServiceTypeAdmin(FilterByUserCityMixin, admin.ModelAdmin):
    inlines = [SubCategoryInline]


class CityAdmin(admin.ModelAdmin):
    fieldsets = (
        (None, {
            'fields': ('name', 'slug_name')
        }),
        (u'Основной телефон', {
            'fields': (('phone_number', 'phone_region_len'), )
         }),
        (u'Примерные координаты', {
            'fields': (('lat', 'lon'),)
        }),

    )

    prepopulated_fields = {"slug_name": ("name",)}

# Register your models here.
admin.site.register(City, CityAdmin)
admin.site.register(BranchOffices, OfficeAdmin)

admin.site.register(Service, ServiceAdmin)
admin.site.register(ServiceClass)
admin.site.register(ServiceType, ServiceTypeAdmin)

