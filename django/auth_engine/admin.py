# encoding: utf-8
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import CityUsers
from django.contrib import admin


class CityInline(admin.TabularInline):
    model = CityUsers
    extra = 1
    verbose_name = "Город"
    verbose_name_plural = "Администрируемые города"


class UserAdmin(BaseUserAdmin):
    def change_view(self, *args, **kwargs):
        self.inlines = [CityInline, ]
        return super(UserAdmin, self).change_view(*args, **kwargs)

    class Media:
        css = {"all": ("css/admin/hide_admin_original.css",)}

# # Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
