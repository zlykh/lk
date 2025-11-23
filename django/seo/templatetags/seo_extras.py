from django import template

__author__ = 'promanuk'
register = template.Library()


@register.inclusion_tag('seo/seo.html', takes_context=True)
def seo(context):
    if 'meta' in context:
        return {'meta': context['meta']}
    else:
        return {'city': context['current_city']}

