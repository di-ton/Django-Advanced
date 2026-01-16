from django import template

register = template.Library()

@register.filter
def placeholder(value, text_to_place):
    value.field.widget.attrs['placeholder'] = text_to_place
    return value