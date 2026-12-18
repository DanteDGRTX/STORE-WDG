"""Brand collections for the storefront's full-screen explorer."""

from pathlib import Path
from urllib.parse import urlencode

from django.conf import settings
from django.shortcuts import render
from django.templatetags.static import static
from django.urls import reverse

from .models import Product

BRAND_SPOTLIGHTS = {
    'nike': {
        'slug': 'nike-mercurial-cr7-savage-beauty',
        'surface': 'FG',
        'description': 'Mercurial · velocidad y cambios de ritmo',
    },
    'adidas': {
        'slug': 'adidas-nemeziz-messi-17-1-cold-blooded',
        'surface': 'AG',
        'description': 'Nemeziz · ajuste y agilidad',
    },
    'puma': {
        'slug': 'puma-ultra-1-2-spectra',
        'surface': 'AG',
        'description': 'Ultra, Future y King',
    },
}


def preview_url(product):
    path = f'store/brands/models/{product.slug}.webp'
    if (settings.BASE_DIR / 'static' / path).is_file():
        return static(path)
    gallery = product.gallery
    return gallery[0] if gallery else ''


def brand_collections():
    products = Product.objects.filter(active=True).prefetch_related('photos').order_by('name')
    by_brand = {code: [] for code, _ in Product.BRANDS}
    for product in products:
        if product.brand in by_brand:
            product.brand_preview = preview_url(product)
            by_brand[product.brand].append(product)

    groups = []
    for code, name in Product.BRANDS:
        models = by_brand[code]
        config = BRAND_SPOTLIGHTS[code]
        spotlight = next((item for item in models if item.slug == config['slug']), None)
        spotlight = spotlight or (models[0] if models else None)
        if spotlight:
            models = [spotlight, *(item for item in models if item.pk != spotlight.pk)]
        image_path = f'store/brands/{code}-spotlight.webp'
        use_spotlight = spotlight and spotlight.slug == config['slug']
        if use_spotlight and (settings.BASE_DIR / 'static' / image_path).is_file():
            image = static(image_path)
        else:
            image = spotlight.brand_preview if spotlight else ''
        spotlight_url = ''
        if spotlight:
            spotlight_url = reverse('product', args=[spotlight.slug])
            if use_spotlight:
                spotlight_url += '?' + urlencode({'suela': config['surface']})
        groups.append({
            'code': code,
            'name': name,
            'logo': f'store/brands/{code}.svg',
            'description': config['description'],
            'spotlight': spotlight,
            'spotlight_image': image,
            'spotlight_url': spotlight_url,
            'models': models,
            'count': len(models),
        })
    return groups


def brands(request):
    groups = brand_collections()
    selected = request.GET.get('marca', 'nike')
    if selected not in {group['code'] for group in groups}:
        selected = 'nike'
    fragment = request.GET.get('fragmento') == '1'
    template = 'shop/brand_explorer_content.html' if fragment else 'shop/brand_explorer.html'
    return render(request, template, {
        'brand_groups': groups,
        'active_brand': selected,
        'in_dialog': fragment,
    })
