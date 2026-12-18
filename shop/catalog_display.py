"""Choose the same available outsole for catalog filtering and card previews."""

from urllib.parse import urlencode

from django.db.models import F
from django.urls import reverse

from .models import Variant
from .surfaces import SURFACE_CHOICES


def available_variants(size=None):
    variants = Variant.objects.filter(
        available=True,
        quantity__gt=0,
        product__surface_variants__code=F('surface'),
    )
    if size is not None:
        variants = variants.filter(size=size)
    return variants


def prepare_cards(products, selected_surfaces, match_variants=False):
    """Attach presentation data without changing the stored reference model."""
    order = [code for code, _ in SURFACE_CHOICES]
    for product in products:
        options = {option.code: option for option in product.surface_variants.all()}
        eligible = set(options)
        if match_variants:
            eligible &= {variant.surface for variant in product.matching_variants}
        if selected_surfaces:
            eligible &= set(selected_surfaces)
        preferred = [product.surface, *order]
        code = next((value for value in preferred if value in eligible), product.surface)
        option = options.get(code)
        gallery = option.gallery if option else product.gallery if code == product.surface else []
        product.card_surface = code
        product.card_photo = gallery[0] if gallery else ''
        product.card_url = f"{reverse('product', args=[product.slug])}?{urlencode({'suela': code})}"
