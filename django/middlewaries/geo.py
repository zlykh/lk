from __future__ import unicode_literals
from services.models import City
import logging


class GeoMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        # One-time configuration and initialization.

    @staticmethod
    def get_city_selected(request):
        if hasattr(request, 'session'):
            city = request.session.get('current_city', None)
            if city:
                try:
                    return City.objects.get(pk=int(request.session['current_city']))
                except Exception as e:
                    logging.warning(e)
        return None

    @staticmethod
    def find_nearest_city(lat, lon):
        def calc_distance(lat1, lon1, lat2, lon2):
            from math import sin, cos, sqrt, atan2, radians
            # approximate radius of earth in km
            R = 6373.0
            lat1 = radians(lat1)
            lon1 = radians(lon1)
            lat2 = radians(lat2)
            lon2 = radians(lon2)

            dlon = lon2 - lon1
            dlat = lat2 - lat1

            a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
            c = 2 * atan2(sqrt(a), sqrt(1 - a))
            return R * c

        min_distance = float('Inf')
        selected_city = None
        for city in City.objects.all():
            distance = calc_distance(lat, lon, city.lat, city.lon)
            if distance < min_distance:
                min_distance = distance
                selected_city = city

        if min_distance < 200:
            return selected_city

        return None

    @staticmethod
    def get_nearest_city(request):
        if 'GEOIP_CITY' in request.META:
            try:
                lat = float(request.META['GEOIP_LATITUDE'])
                lon = float(request.META['GEOIP_LONGITUDE'])
            except (ValueError, KeyError) as e:
                logging.warning('GeoFail:'+str(e))
                return None
        else:
            return None

        city = GeoMiddleware.find_nearest_city(lat, lon)

        return city

    @staticmethod
    def process_city_change(request):
        city_id = request.GET.get('city', None)
        if city_id:
            try:
                city = City.objects.get(pk=int(city_id))
                request.session['current_city'] = city.id
                request.geo['need_redirect'] = True
            except Exception:
                pass

    def __call__(self, request):
        request.geo = {
            'city_selected_flag': False,
            'need_redirect': False
        }

        GeoMiddleware.process_city_change(request)
        selected_city = GeoMiddleware.get_city_selected(request)
        if selected_city:
            request.geo['city_selected_flag'] = True
            request.geo['city'] = selected_city
        else:
            geo_city = GeoMiddleware.get_nearest_city(request)
            if geo_city:
                request.geo['city_selected_flag'] = True
                request.geo['city'] = geo_city

        response = self.get_response(request)

        return response