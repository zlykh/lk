# encoding: utf-8
from __future__ import unicode_literals

from django import forms
from services.models import City, BranchOffices
from .models import Licences, Document


class BranchesModelChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.address


class LicencesModelChoiseField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.name


class ContactForm(forms.Form):
    city = forms.ModelChoiceField(City.objects.order_by('name'), label='Город',
                                  empty_label=None, )

    office = BranchesModelChoiceField(BranchOffices.objects.all().order_by('pk'), label='Филиал',
                                      empty_label=None)

    def __init__(self, curr_city, *args, **kwargs):
        super(ContactForm, self).__init__(*args, **kwargs)
        if curr_city:
            offices = curr_city.branchoffices_set.all().order_by('pk')
            self.fields['office'].queryset = offices

        self.fields['city'].widget.attrs['class'] = 'form-control'
        self.fields['office'].widget.attrs['class'] = 'form-control'


class LicenceForm(forms.Form):
    city = forms.ModelChoiceField(City.objects.order_by('name'), label="Город", empty_label=None, )
    name = LicencesModelChoiseField(Licences.objects.all(), label="Документ", empty_label="<Выберите документ>", )

    def __init__(self, curr_city, *args, **kwargs):
        super(LicenceForm, self).__init__(*args, **kwargs)
        if curr_city:
            licences = curr_city.licences_set.all()
            self.fields['name'].queryset = licences

        self.fields['city'].widget.attrs['class'] = 'form-control'
        self.fields['name'].widget.attrs['class'] = 'form-control'


class DocumentForm(forms.Form):
    city = forms.ModelChoiceField(City.objects.order_by('name'), label="Город", empty_label=None, )
    name = LicencesModelChoiseField(Document.objects.all(), label="Документ", empty_label="<Выберите документ>", )

    def __init__(self, curr_city, *args, **kwargs):
        super(DocumentForm, self).__init__(*args, **kwargs)

        if curr_city:
            documents = curr_city.document_set.all()
            self.fields['name'].queryset = documents

        self.fields['city'].widget.attrs['class'] = 'form-control'
        self.fields['name'].widget.attrs['class'] = 'form-control'

RECEIVE_METHODS = ((2, 'Получить на сайте'), (1, 'Выслать на email'),)


class ResultsForm(forms.Form):
    receive_method = forms.ChoiceField(choices=RECEIVE_METHODS, label='Cпособ получения',
                                       widget=forms.Select(attrs={'class': 'form-control'}))
    auth_code = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control',
                                                                              'placeholder': "____-____-_____"}),
                                label='Код авторизации')

    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={'class': 'form-control'}))

    def clean(self):
        cleaned_data = super(ResultsForm, self).clean()
        receive_method = cleaned_data.get("receive_method")
        email = cleaned_data.get("email")
        auth_code = cleaned_data.get("auth_code")

        if receive_method == '1':
            if not email:
                raise forms.ValidationError("email required")
            if not auth_code:
                raise forms.ValidationError("auth code required")

        if receive_method == '2':
            cleaned_data['email'] = None
            if not auth_code:
                raise forms.ValidationError("auth code required")
        #
        return cleaned_data


FAMILY_STATUS = (
    ('single', 'Холост/Не замужем'),
    ('married', 'Женат/замужем'),
    ('widow', 'Вдовец/вдова')
)

IT_LEVEL = (
    ('dummy', 'Нет опыта'),
    ('begineer', 'Начинающий'),
    ('advanced', 'Продвинутый'),
    ('profy', 'Специалист'),
)

SMOKE_CHOICES = (
    ('no', 'Нет'),
    ('yes', 'Да'),
    ('rarely', 'Иногда'),
)


class SummaryForm(forms.Form):
    vacancy_name = forms.CharField(label="Вакансия",
                                   widget=forms.TextInput(attrs={'placeholder': 'Терапевт'}))
    full_name = forms.CharField(label="ФИО",
                                widget=forms.TextInput(attrs={'placeholder': 'Иванов Иван Иванович'}))
    birthday = forms.CharField(label='День рождения')
    passport_series = forms.CharField(label="Паспорт серия",
                                      widget=forms.TextInput(attrs={'placeholder': '0000'}))
    passport_number = forms.CharField(label="Номер",
                                      widget=forms.TextInput(attrs={'placeholder': '000000'}))
    address_registration = forms.CharField(label="Адрес прописки",
                                widget=forms.TextInput(attrs={'placeholder': 'г.Воронеж, ул. Ленина, дом 1, кв 30'}))
    address_live = forms.CharField(label="Адрес проживания",
                                widget=forms.TextInput(attrs={'placeholder': 'г.Воронеж, ул. Ленина, дом 1, кв 30'}))
    phone_number = forms.CharField(label="Телефон",
                                   widget=forms.TextInput(attrs={'placeholder': '89204005050'}))
    email = forms.EmailField(label="Email",
                             widget=forms.TextInput(attrs={'placeholder': 'ivanov.i.i@email.ru'}))

    family_status = forms.ChoiceField(choices=FAMILY_STATUS, label='Семейное положение')

    it_level = forms.ChoiceField(choices=IT_LEVEL, label="Компьютерная грамотность")

    # medical information
    medical_restrictions = forms.CharField(label="Медицинские ограничения", required=False,
                                           widget=forms.Textarea(attrs={"style": "resize:none", 'rows': '3'}))
    past_illnesses = forms.CharField(label="Заболевания за последние 5 лет", required=False,
                                     widget=forms.Textarea(attrs={"style": "resize:none", 'rows': '3'}))
    med_record = forms.BooleanField(label='Наличие мед. книжки', required=False)

    is_smoke = forms.ChoiceField(label="Курите ли Вы?", choices=SMOKE_CHOICES)

    salary = forms.CharField(label="Зарплатные ожидания", required=False)
    days_of_work = forms.ChoiceField(label="Дней в неделю", choices=[(x, x) for x in range(1, 8)])
    hours_in_day = forms.ChoiceField(label="Часов в день", choices=[(x, x) for x in range(1, 13)])

    self_description = forms.CharField(label="Доп. информация (навыки и умения, хобби, "
                                             "черты характера, пожелания к работе)",
                                       widget=forms.Textarea(attrs={'rows': 15}), required=False)

    agreement_flag = forms.BooleanField(label="Я даю согласие на обработку персональных данных и подтверждаю "
                                              "правдивость предоставленных сведений",
                                        )


class UniversityForm(forms.Form):
    name = forms.CharField(label='Название')
    department = forms.CharField(label='Факультет')
    specialization = forms.CharField(label='Специализация')
    year_finished = forms.IntegerField(label='Год окончания', min_value=1940, max_value=2100)


class PrevJobForm(forms.Form):
    company_name = forms.CharField(label='Компания', widget=forms.TextInput(attrs={'placeholder': '"ООО" Компания'}))
    position = forms.CharField(label='Должность', widget=forms.TextInput(attrs={'placeholder': 'Терапевт'}))
    time_of_work = forms.CharField(label='Период работы')


class ReferencesForm(forms.Form):
    name = forms.CharField(label="ФИО")
    place_of_work = forms.CharField(label="Место работы и должность")
    contacts = forms.CharField(label="Телефон/email")



# class DoctorScheduleForm(ModelForm):
#     class Meta:
#         model = Doctor
#         fields = ['city', 'headline', 'content', 'reporter']

