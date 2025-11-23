# encoding: utf-8

from django.shortcuts import render
from django.views.generic.base import TemplateView
from diagnostika_plus import common
from .models import Specialization, Doctor
from django.shortcuts import get_object_or_404
from services.models import City
from django.http import HttpResponse
import json
import logging


class ScheduleView(TemplateView):
    template_name = 'doctors/schedule.html'

    def _get_doctors_list_filtered(self, request):
        current_city = get_object_or_404(City, slug_name=self.kwargs['city_slug'])
        doctors = Doctor.objects.all().filter(city=current_city)
        office = request.GET.get('office', None)
        specialization = request.GET.get('specialization', None)

        if office:
            doctors = doctors.filter(office__pk=int(office))

        if specialization:
            doctors = doctors.filter(specialization__pk=int(specialization))
        return doctors

    def get(self, request, *args, **kwargs):
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            context = dict()
            context['doctors'] = self._get_doctors_list_filtered(request)
            return render(request, 'doctors/doctors_list.html', context=context)
        else:
            return super(ScheduleView, self).get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super(ScheduleView, self).get_context_data(**kwargs)
        default_context = common.get_default_context(self.kwargs['city_slug'], self.request)
        context.update(default_context)
        current_city = get_object_or_404(City, slug_name=self.kwargs['city_slug'])

        context['doctors'] = Doctor.objects.all().filter(city=current_city)
        context['specializations'] = Specialization.objects.all().filter(city=current_city)
        return context


def get_doctor_info(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            doctor_id = request.GET.get('doctor', None)
            if doctor_id:
                doctor = Doctor.objects.get(pk=int(doctor_id))
                data = {
                    'name': doctor.name,
                    'specialization': doctor.specialization.name,
                    'schedule': doctor.scheduler.text,
                }
            else:
                data = {'error': u"Неправильный ID доктора"}

        except Exception as e:
            logging.error("Get doctor info " + str(e))
            data = {'error': u"Что то пошло не так" }
    else:
        data = {'error': "Not ajax request"}

    data = json.dumps(data)
    mimetype = 'application/json'
    return HttpResponse(data, mimetype)
