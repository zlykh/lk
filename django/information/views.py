#encoding: utf-8
from __future__ import unicode_literals
from django.shortcuts import render
from diagnostika_plus import common
from django.shortcuts import get_object_or_404
from services.models import City
from django.http import Http404
import json
from django.core import serializers
from .forms import LicenceForm, DocumentForm, ContactForm, ResultsForm, SummaryForm, IT_LEVEL, FAMILY_STATUS,\
     SMOKE_CHOICES
from .models import Information, Vacancy
from django.urls import reverse
from django.http import HttpResponseRedirect
from .utils import query_results
from django.core.exceptions import ObjectDoesNotExist
from seo.models import ContactPages
from django.views import generic
from django.views.generic import View
from django.forms import formset_factory
from .forms import UniversityForm, PrevJobForm, ReferencesForm
from doc_gen.generator import SummaryPdfMaker
from django.core.mail import EmailMessage
from io import BytesIO
from django.conf import settings


def licences(request, city_slug):
    default_context = common.get_default_context(city_slug, request)
    context = {}
    context.update(default_context)

    if request.GET.get('city', None):
        try:
            pk = int(request.GET['city'])
            curr_city = get_object_or_404(City, pk=pk)
        except ValueError:
            raise Http404()
    else:
        curr_city = get_object_or_404(City, slug_name=city_slug)

    if request.GET.get('name', None):
        form = LicenceForm(curr_city, request.GET)
    else:
        form = LicenceForm(curr_city, initial={'city': curr_city})

    if form.is_valid():
        context['license_imgs'] = form.cleaned_data['name'].licenceimg_set.all()

    context['meta'] = {}
    context['meta']['title'] = u'Медицинский центр "Диагностика плюс" - Лицензии'
    context['meta']['description'] = u'Список лицензий'
    context['meta']['keys'] = u'лицензии, медицинский центр, воронеж, липецк, елец'

    context['licence_form'] = form
    return render(request, 'information/licences.html', context)


def documents(request, city_slug):
    default_context = common.get_default_context(city_slug, request)
    context = {}
    context.update(default_context)

    if request.GET.get('city', None):
        try:
            pk = int(request.GET['city'])
            curr_city = get_object_or_404(City, pk=pk)
        except ValueError:
            raise Http404()
    else:
        curr_city = get_object_or_404(City, slug_name=city_slug)

    if request.GET.get('name', None):
        form = DocumentForm(curr_city, request.GET)
    else:
        form = DocumentForm(curr_city, initial={'city':curr_city})

    if form.is_valid():
        context['file'] = form.cleaned_data['name'].doc

    context['licence_form'] = form
    context['meta'] = {}
    context['meta']['title'] = u'Медицинский центр "Диагностика плюс" - Документы'
    context['meta']['description'] = u'Список документов'
    return render(request, 'information/docs.html', context)


def donors_info(request, city_slug):
    context = common.get_default_context(city_slug, request)
    return render(request, 'information/donors_info.html', context)


def info(request, city_slug):
    context = common.get_default_context(city_slug, request)
    try:
        info = Information.objects.all()[0]
    except:
        raise Http404()

    context.update({'info': info, })

    return render(request, 'information/info.html', context)


def contacts(request, city_slug):
    city = request.GET.get('city', '')
    try:
        if city:
            curr_city = get_object_or_404(City, pk=int(city))
        else:
            curr_city = get_object_or_404(City, slug_name=city_slug)
    except ValueError:
        curr_city = get_object_or_404(City, slug_name=city_slug)

    if request.GET.get('office', None):
        contacts_form = ContactForm(curr_city, request.GET)
    else:
        contacts_form = ContactForm(curr_city, initial={'city': curr_city, 'office': common.get_main_office(curr_city)})

    if contacts_form.is_valid():
        selected_office = contacts_form.cleaned_data['office']
    else:
        selected_office = common.get_main_office(curr_city)

    time_of_work_offices_curr_sity = []
    offices_phones_raw = []
    office_phones_pretty = []
    for office in curr_city.branchoffices_set.all().order_by('pk'):
        time_of_work_offices_curr_sity.append(office.get_time_of_work())
        offices_phones_raw.append([x.phone_number for x in office.phonenumber_set.all().order_by('pk')])
        office_phones_pretty.append([x.get_pretty_phone_number() for x in office.phonenumber_set.all().order_by('pk')])

    default_context = common.get_default_context(city_slug, request)
    context = {
        'selected_office': selected_office,
        'contacts_form': contacts_form,
        'offices_phones_raw': json.dumps(offices_phones_raw),
        'offices_phones_pretty': json.dumps(office_phones_pretty),
        'offices_work_time': json.dumps(time_of_work_offices_curr_sity),
        'offices_data': serializers.serialize('json', curr_city.branchoffices_set.all().order_by('pk')),
    }

    try:
        context['meta'] = ContactPages.objects.get(city__slug_name=city_slug)
    except ObjectDoesNotExist:
        context['meta'] = None

    context.update(default_context)

    return render(request, 'information/contacts.html', context)


def results(request, city_slug):
    context = common.get_default_context(city_slug, request)
    if request.method == 'POST':
        form_results = ResultsForm(request.POST)
        if form_results.is_valid():
            request.session['results_data'] = form_results.cleaned_data
            return HttpResponseRedirect(reverse('results_response', args=(common.get_current_city(request).slug_name,)))
    elif request.method == 'GET' and 'code' in request.GET:
        request.session['results_data'] = {
            'receive_method': 2,
            'email': None,
            'auth_code': request.GET['code']
        }
        return HttpResponseRedirect(reverse('results_response', args=(common.get_current_city(request).slug_name,)))
    else:
        form_results = ResultsForm()
    context.update({'form_results': form_results})

    context['meta'] = {}
    context['meta']['title'] = u'Медицинский центр "Диагностика плюс" - Результаты анализов'
    context['meta']['description'] = u'Результаты анализов онлайн.'
    context['meta']['keys'] = u'диагностика плюс результаты,' \
                              u' диагностика плюс результаты онлайн, узнать результаты анализов'

    return render(request, 'information/results.html', context)


def results_response(request, city_slug):
    context = common.get_default_context(city_slug, request)
    data = request.session.get('results_data', '')
    auth_code = ''.join(c for c in data['auth_code'] if c not in '-')
    auth_code = auth_code.upper()
    (status, descr) = query_results(auth_code, data['email'])
    context['url_exist'] = False
    context['url'] = ''
    if status == 'error':
        context['status'] = u'Ошибка'
        context['descr'] = descr
    elif status == 'not_ready':
        context['status'] = u'Результаты не готовы'
        context['descr'] = descr
    elif status == 'url':
        context['status'] = u'Результаты'
        context['url'] = '/responses/' + descr
        context['url_exist'] = True
    elif status == 'email':
        context['status'] = u'Отправлено'
        context['descr']  = descr
    else:
        context['status'] = u'Ошибка'
        context['descr'] = u'Сервер не отвечает. Попробуйте позже. Если проблема не будет устранена в течение суток,' \
                           u' пожалуйста, сообщите нам.'

    return render(request, 'information/success.html', context)


class VacancyList(generic.ListView):
    template_name = 'information/vacancy_list.html'
    paginate_by = 10

    def get_queryset(self):
        current_city = get_object_or_404(City, slug_name=self.kwargs['city_slug'])
        return Vacancy.objects.filter(is_actual=True, city=current_city)

    def get_context_data(self, **kwargs):
        # Call the base implementation first to get a context
        context = super(VacancyList, self).get_context_data(**kwargs)
        # Add in a QuerySet of all the books
        default_context = common.get_default_context(self.kwargs['city_slug'], self.request)
        context.update(default_context)
        return context


class VacancyInfo(generic.DetailView):
    model = Vacancy
    template_name = 'information/vacancy_info.html'

    def get_context_data(self, **kwargs):
        # Call the base implementation first to get a context
        context = super(VacancyInfo, self).get_context_data(**kwargs)
        # Add in a QuerySet of all the books
        default_context = common.get_default_context(self.kwargs['city_slug'], self.request)
        context.update(default_context)
        return context


def summary_sent(request, city_slug):
    """
    Page is shown when email is sent
    :param request: request object
    :param city_slug: current city slug name
    :return: HttpResponse object
    """
    context = common.get_default_context(city_slug, request)
    context['title'] = u'Резюме отправлено'
    context['heading'] = u'Ваше резюме успешно отправлено'
    context['text'] = u'<p>После ознакомления мы с Вами свяжемся.</p>'
    return render(request, 'simple_text_template.html', context)


EducationFormSet = formset_factory(UniversityForm, extra=1, can_delete=False)
JobsFormSet = formset_factory(PrevJobForm, extra=1, can_delete=False)
RefFormSet = formset_factory(ReferencesForm, extra=1, can_delete=False)


class SummarySend(View):
    template = 'information/summary_form.html'

    def post(self, request, city_slug):

        form = SummaryForm(request.POST)
        education_formset = EducationFormSet(request.POST, prefix='edu')
        jobs_formset = JobsFormSet(request.POST, prefix='job')
        ref_formset = RefFormSet(request.POST, prefix='ref')
        is_all_valid = form.is_valid() and education_formset.is_valid() and jobs_formset.is_valid()\
                       and ref_formset.is_valid()

        if is_all_valid:
            # create a pdf and save it to bytes IO
            buffer = BytesIO()
            pdf_summary_data = self.create_data_for_pdf_generator(form, edu_formset=education_formset,
                                                                  jobs_formset=jobs_formset, ref_formset=ref_formset)
            pdf_maker = SummaryPdfMaker(buffer, pdf_summary_data)
            pdf_maker.build()
            pdf = buffer.getvalue()
            buffer.close()

            # send this pdf by email
            title = "резюме на {0} от {1}".format(form.cleaned_data['vacancy_name'], form.cleaned_data['full_name'])
            msg = EmailMessage(title, "резюме в приложенном файле",
                               from_email="{0}@yandex.ru".format(settings.EMAIL_HOST_USER),
                               to=settings.EMAIL_TO)
            msg.attach('resume.pdf', pdf, 'application/pdf')
            msg.content_subtype = "html"
            msg.send()

            # say user that all ok
            return HttpResponseRedirect(reverse('summary_is_sent', args=(city_slug,)))
        else:
            context = common.get_default_context(city_slug, request)
            context['form'] = form
            context['education_formset'] = education_formset
            context['jobs_formset'] = jobs_formset
            context['ref_formset'] = ref_formset
            return render(request, self.template, context)

    def get(self, request, city_slug):
        context = common.get_default_context(city_slug, request)
        context['form'] = SummaryForm(initial={'days_of_work': 5, 'hours_in_day': 8})
        context['education_formset'] = EducationFormSet(prefix='edu')
        context['jobs_formset'] = JobsFormSet(prefix='job')
        context['ref_formset'] = RefFormSet(prefix='ref')
        return render(request, self.template, context)

    @staticmethod
    def create_data_for_pdf_generator(main_form, edu_formset, jobs_formset, ref_formset):
        """
        Create data needed for summary pdf generator based on request data.
        Call this only when data valid is checked
        :param main_form: main form data
        :param edu_formset: education formset data
        :param jobs_formset: jobs formset data
        :param ref_formset: references formset data
        :return: data for summary pdf generator
        """
        res = {'position': main_form.cleaned_data['vacancy_name'],
               'full_name': main_form.cleaned_data['full_name'],
               'birthday': main_form.cleaned_data['birthday'],
               'passport_series': main_form.cleaned_data['passport_series'],
               'passport_number': main_form.cleaned_data['passport_number'],
               'address_registration': main_form.cleaned_data['address_registration'],
               'address_live': main_form.cleaned_data['address_live'],
               'phone_number': main_form.cleaned_data['phone_number'],
               'email': main_form.cleaned_data['email'],
               'family_status': dict(FAMILY_STATUS)[main_form.cleaned_data['family_status']],
               'it_level': dict(IT_LEVEL)[main_form.cleaned_data['it_level']],
               'salary': main_form.cleaned_data['salary'],
               'hours_in_day': main_form.cleaned_data['hours_in_day'],
               'days_of_work': main_form.cleaned_data['days_of_work'],
               'medical_restrictions': main_form.cleaned_data['medical_restrictions'],
               'past_illnesses': main_form.cleaned_data['past_illnesses'],
               'med_record': u'Да' if main_form.cleaned_data['med_record'] else u'Нет',
               'is_smoke': dict(SMOKE_CHOICES)[main_form.cleaned_data['is_smoke']],
               'self_description': main_form.cleaned_data['self_description'],
               'prev_works': [],
               'references': [],
               'education': [],
               }
        if edu_formset.has_changed():
            for form in edu_formset.forms:
                # could be empty forms
                if form.has_changed():
                    res['education'].append(
                        {
                            'name': form.cleaned_data['name'],
                            'department': form.cleaned_data['department'],
                            'specialization': form.cleaned_data['specialization'],
                            'year_finished': form.cleaned_data['year_finished']
                        }
                    )

        if jobs_formset.has_changed():
            for form in jobs_formset.forms:
                # could be empty forms
                if form.has_changed():
                    res['prev_works'].append(
                        {
                            'company_name': form.cleaned_data['company_name'],
                            'position': form.cleaned_data['position'],
                            'time_of_work': form.cleaned_data['time_of_work']
                        }
                    )

        if ref_formset.has_changed():
            for form in ref_formset.forms:
                # could be empty forms
                if form.has_changed():
                    res['references'].append(
                        {
                            'name': form.cleaned_data['name'],
                            'place_of_work': form.cleaned_data['place_of_work'],
                            'contacts': form.cleaned_data['contacts']
                        }
                    )

        return res
