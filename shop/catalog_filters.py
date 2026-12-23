"""Build links for removing individual catalog filters."""

from django.urls import reverse

from .models import Product
from .surfaces import SURFACE_CHOICES


def active_filter_links(params):
    brands = dict(Product.BRANDS)
    surfaces = dict(SURFACE_CHOICES)
    labels = {
        'q': lambda value: f'Búsqueda: {value}',
        'marca': lambda value: f'Marca: {brands[value]}',
        'suela': lambda value: f'Suela: {value}',
        'talla': lambda value: f'Talla: EU {value}',
        'min': lambda value: f'Desde S/ {value}',
        'max': lambda value: f'Hasta S/ {value}',
    }
    links = []
    for key, label in labels.items():
        for value in dict.fromkeys(params.getlist(key)):
            if not value or (key == 'marca' and value not in brands):
                continue
            if key == 'suela' and value not in surfaces:
                continue
            if key == 'talla' and value not in {str(n) for n in range(39, 46)}:
                continue
            remaining = params.copy()
            remaining.setlist(key, [item for item in remaining.getlist(key) if item != value])
            remaining.pop('pagina', None)
            query = remaining.urlencode()
            links.append({'label': label(value), 'url': reverse('catalog') + (f'?{query}' if query else '')})
    return links
