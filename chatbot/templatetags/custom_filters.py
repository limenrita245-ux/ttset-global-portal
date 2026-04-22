from django import template

register = template.Library()


@register.filter
def short_text(value, length=60):
    value = str(value)
    length = int(length)
    return value if len(value) <= length else value[:length] + '...'
