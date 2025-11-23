from django import template
from django.utils.html import conditional_escape
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter(needs_autoescape=True)
def col(text, css_class="col-xs-12", autoescape=True):
    if autoescape:
        esc = conditional_escape
    else:
        esc = lambda x: x
    result = '<div class="%s">%s</div>' % (css_class, esc(text))
    return mark_safe(result)
