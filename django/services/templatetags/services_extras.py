from django import template

__author__ = 'promanuk'
register = template.Library()


@register.filter(name='times')
def times(number):
    return range(number)


@register.simple_tag
def url_replace(request, field, value):
    dict_ = request.GET.copy()
    dict_[field] = value
    return dict_.urlencode()


@register.inclusion_tag('services/pagination.html', takes_context=True)
def show_paginator(context, page_obj):
    new_context = {
        'request': context['request'],
        'page_obj': page_obj
    }
    return new_context
