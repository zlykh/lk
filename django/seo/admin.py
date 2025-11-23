from django.contrib import admin
from .models import MainPages, ContactPages, ServicesPages, NewsPages
from .forms import MainPageAdminForm


class MainPagesAdmin(admin.ModelAdmin):
    form = MainPageAdminForm

# Register your models here.
admin.site.register(MainPages, MainPagesAdmin)
admin.site.register(ServicesPages)
admin.site.register(ContactPages)
admin.site.register(NewsPages)
