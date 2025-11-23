from django.test import TestCase
from .models import Doctor, Specialization
from services.models import City, BranchOffices
from services.tests import TestCityBase


# Create your tests here.
class DoctorsFilterTest(TestCityBase):
    def setUp(self):
        super(DoctorsFilterTest, self).setUp()

        spec1 = Specialization()
        spec1.name = 'Spec1'
        spec1.save()
        spec1.city.add(City.objects.get(id=1))

        spec2 = Specialization()
        spec2.name = 'Spec2'
        spec2.save()
        spec2.city.add(City.objects.get(pk=1))

        spec3 = Specialization()
        spec3.name = 'Spec2'
        spec3.save()
        spec3.city.add(City.objects.get(pk=2))

        doctor1 = Doctor()
        doctor1.name = "Doctor1"
        doctor1.specialization = spec1
        doctor1.city = City.objects.get(pk=1)
        doctor1.save()

        doctor2 = Doctor()
        doctor2.name = "Doctor2"
        doctor2.specialization = spec1
        doctor2.city = City.objects.get(pk=2)
        doctor2.save()

    def test_filter_city(self):
        self.assertEqual(list(Doctor.objects.filter_by_dict(City.objects.get(pk=1))), [Doctor.objects.get(pk=1)])
        self.assertEqual(list(Doctor.objects.filter_by_dict(City.objects.get(pk=2))), [Doctor.objects.get(pk=2)])

