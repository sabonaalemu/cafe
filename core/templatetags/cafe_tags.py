from django import template

register = template.Library()


@register.filter
def money(value):
    return f"{value or 0:,.2f}"
