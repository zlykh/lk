# encoding: utf-8
from .models import City, BranchOffices


class FilterFields(object):
    def __init__(self, city):
        self.city = city

    def get_filtered_services(self, request):
        pass

    def get_filter_fields(self, city):
        fields = []
        City.objects.all()[0].servicetype_set
        for category in city.servicetype_set:
            item = dict()
            item.name = category.name
            item.subcategories = city.servicesubcategory_set.filter(category=category)
            fields.append(item)
