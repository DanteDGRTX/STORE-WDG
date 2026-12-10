from django import template
from decimal import Decimal
register=template.Library()
@register.filter
def pen(value):
    try: return 'S/ '+f'{Decimal(value):,.2f}'
    except Exception: return 'S/ 0.00'
