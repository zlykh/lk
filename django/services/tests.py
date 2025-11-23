# encoding: utf-8
from __future__ import unicode_literals
from django.test import TestCase
from services.models import City
from middlewaries.geo import GeoMiddleware
from django.core.urlresolvers import reverse


class TestCityBase(TestCase):
    def setUp(self):
        city1 = City()
        city1.name = 'Voronezh'
        city1.slug_name = 'voronezh'
        city1.lat = 51.671356
        city1.lon = 39.197712
        city1.phone_number = '+99999999999'
        city1.save()

        city2 = City()
        city2.name = 'Lipetsk'
        city2.slug_name = 'lipetsk'
        city2.lat = 52.601912
        city2.lon = 39.593834
        city2.phone_number = '+99999999999'
        city2.save()


class GeoTest(TestCityBase):

    def test_city_create(self):
        self.assertEqual(City.objects.all()[0].name, 'Voronezh')
        self.assertEqual(City.objects.all()[1].name, 'Lipetsk')

    def test_select_nearest(self):
        city = GeoMiddleware.find_nearest_city(52.6, 39.59)
        self.assertEqual(city.name, 'Lipetsk')

        city = GeoMiddleware.find_nearest_city(0, 52.0)
        self.assertEqual(city, None)

        city = GeoMiddleware.find_nearest_city(51.671356, 39.2)
        self.assertEqual(city.name, 'Voronezh')

        city = GeoMiddleware.find_nearest_city(55.757583, 37.596836)
        self.assertEqual(city, None)

    def test_city_response(self):
        response = self.client.get(reverse('index'), follow=True, GEOIP_CITY='Voronezh')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['current_city'].name, 'Voronezh')

    def test_city_response_with_geo(self):
        response = self.client.get(reverse('index'), follow=True, GEOIP_CITY='Lipetsk',
                                   GEOIP_LATITUDE='52.6', GEOIP_LONGITUDE='39.59')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['current_city'].name, 'Lipetsk')

    def test_city_response_has_selected_city(self):
        s = self.client.session
        s['current_city'] = City.objects.get(slug_name='lipetsk').pk
        s.save()
        response = self.client.get(reverse('index'), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['current_city'].name, 'Lipetsk')

    def test_city_has_selected_city_and_geo(self):
        s = self.client.session
        s['current_city'] = City.objects.get(slug_name='lipetsk').pk
        s.save()
        response = self.client.get(reverse('index'), follow=True, GEOIP_CITY='Voronezh',
                                   GEOIP_LATITUDE='51.6', GEOIP_LONGITUDE='39.19')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['current_city'].name, 'Lipetsk')

    def test_city_select(self):
        response = self.client.get(reverse('index_city', args=['voronezh']),
                                   data={'city': City.objects.get(slug_name='lipetsk').pk},
                                   follow=True, GEOIP_CITY='Voronezh',
                                   GEOIP_LATITUDE='51.6', GEOIP_LONGITUDE='39.19')
        # se
        # lf.assertEqual(response.session['selected_city'], True)
        self.assertEqual(response.context['current_city'].name, 'Lipetsk')

    def test_city_no_city_select(self):
        response = self.client.get(reverse('index_city', args=['voronezh']),
                                   follow=True, GEOIP_CITY='Moscow',
                                   GEOIP_LATITUDE='55.75', GEOIP_LONGITUDE='37.59')
        # se
        # lf.assertEqual(response.session['selected_city'], True)

        self.assertEqual(response.context['city_selected_flag'], False)
