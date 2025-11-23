# encoding: utf-8
from __future__ import unicode_literals
from django import forms
from .models import BranchOffices, Service


class AddServiceToOfficeAdminForm(forms.Form):
    def __init__(self, request, *args, **kwargs):
        super(AddServiceToOfficeAdminForm, self).__init__(*args, **kwargs)
        if request.user.is_superuser:
            qs = BranchOffices.objects.all()
        else:
            qs = BranchOffices.objects.all().filter(city__in=request.user.cities.all()).distinct()
        self.fields['branches'] = forms.ModelChoiceField(queryset=qs, label=u'Выберите филиал')


class ServiceAdminForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super(ServiceAdminForm, self).__init__(*args, **kwargs)

    class Meta:
        model = Service

        fields = ['name', 'description', 'price', 'material', 'time_to_done', 'type', 'subcategory' ,'city', 'branches',
                  'material_classes', ]
