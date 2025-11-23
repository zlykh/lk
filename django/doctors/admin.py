# encoding: utf-8

from django.contrib import admin
from .models import Specialization, Doctor, Scheduler


class SchedulerInline(admin.StackedInline):
    model = Scheduler


class DoctorAdmin(admin.ModelAdmin):
    list_filter = ('specialization', )
    list_display = ('name', 'specialization')
    search_fields = ('name', )
    inlines = (SchedulerInline, )


class SchedulerAdmin(admin.ModelAdmin):
    exclude = ('doctor', )
    list_filter = ('doctor__specialization', )
    search_fields = ('doctor__name', )
    list_display = ('display_name',  'display_specialization')

    def display_name(self, obj):
        return "%s" % obj.doctor.name
    display_name.short_description = u"Доктор"

    def display_specialization(self, obj):
        return obj.doctor.specialization.name
    display_specialization.short_description = u"Специализация"


admin.site.register(Specialization)
admin.site.register(Doctor, DoctorAdmin)
admin.site.register(Scheduler, SchedulerAdmin )