#encoding: utf-8

from django.test import TestCase
from .generator import SummaryPdfMaker
import os


# Create your tests here.
class CreateSummaryTest(TestCase):
    def test_create_with_title(self):
        prev_works = [
            {
                'company_name': u'ООО "Рога и копыта"',
                'position': u'Старший помощник младшего дворника',
                'time_of_work': u'с 2008 по 2009'
            },
            {
                'company_name': u'ООО "Лабеан"',
                'position': u'Генеральный директор',
                'time_of_work': u'с 2009 по наст время'
            },
        ]

        references = [
            {
                'name': u'Путин Владимир Владимирович',
                'place_of_work': u'Президент Российской Федерации',
                'contacts': u'persident@gov.ru'
            },
        ]
        education = [
            {
                'name': u'ВГУ',
                'department': u'Филологический',
                'specialization': u'Мертвых языков',
                'year_finished': u'2005'
            }
        ]
        summary_pdf = SummaryPdfMaker("1.pdf", {'position': u'дворник',
                                                'full_name': u'Иванов Иван Иванович',
                                                'birthday': u'13/04/1988',
                                                'passport_series': '2009',
                                                'passport_number': '123456',
                                                'address_registration': u'Россия, г. Воронеж,'
                                                                        u' ул. Новодонная, дом 34, кв 120',
                                                'address_live': u'Росиия, Воронежская область, село Новое днинное,'
                                                                u'улица Непонятная, дом 34.1',
                                                'phone_number': '89103439427',
                                                'email': 'president@whitehouse.com',
                                                'family_status': u'в активном поиске',
                                                'it_level': u'ламер',
                                                'salary': u'500-1000000руб',
                                                'hours_in_day': '0',
                                                'days_of_work': '11',
                                                'medical_restrictions': u'не могу прыгать с моста',
                                                'past_illnesses': u'шизофрения',
                                                'med_record': u'да',
                                                'is_smoke': u'как паровоз',
                                                'self_description': u"Ленив, мнителен и офигенен",
                                                'prev_works': prev_works,
                                                'references': references,
                                                'education': education,
                                                })
        summary_pdf.build()
        os.system("xpdf 1.pdf&")
