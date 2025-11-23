from services.models import City, ServiceSubCategory


class FilterByUserCityMixin(object):
    def get_queryset(self, request):
        qs = super(FilterByUserCityMixin, self).get_queryset(request)
        if request.user.is_superuser:
            return qs
        else:
            return qs.filter(city__in=request.user.cities.all()).distinct()
            # return qs
        return qs.none()

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        field = super(FilterByUserCityMixin, self).formfield_for_foreignkey(db_field, request, **kwargs)

        if not request.user.is_superuser:
            if hasattr(db_field.related_model, 'city'):
                field.queryset = field.queryset.filter(city__in=request.user.cities.all()).distinct()

            if db_field.related_model == City:
                field.queryset = request.user.cities.all()
        return field

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        field = super(FilterByUserCityMixin, self).formfield_for_manytomany(db_field, request, **kwargs)

        if not request.user.is_superuser:
            if hasattr(db_field.related_model, 'city'):
                field.queryset = field.queryset.filter(city__in=request.user.cities.all()).distinct()

            if db_field.related_model == City:
                field.queryset = request.user.cities.all()

        return field
