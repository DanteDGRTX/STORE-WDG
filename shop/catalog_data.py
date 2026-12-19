"""Load the original catalog and the second collection of supplied images."""

import json
from pathlib import Path

from .model_details import TECHNOLOGIES
from .second_wave import SECOND_WAVE

ROOT = Path(__file__).resolve().parents[1]
SIZES = list(range(39, 46))
SURFACES = ('FG/AG', 'AG', 'TF', 'IN')
DEMO_PRICES = {'nike': 389, 'adidas': 379, 'puma': 369}


def second_wave_product(item):
    slug = item['slug']
    brand = slug.split('-', 1)[0]
    image = f'store/products/{slug}-1.png'
    price = DEMO_PRICES[brand]
    variants = []
    for code in SURFACES:
        path = image if code == 'FG/AG' else f'store/surface-variants/{slug}-{code}.png'
        variants.append({
            'code': code, 'images': [path], 'source_url': item['source_url'],
            'generated': True,
        })
    return {
        **item, 'brand': brand, 'surface': 'FG/AG',
        'features': [TECHNOLOGIES[key][0] for key in item['technologies']],
        'images': [image], 'surface_variants': variants, 'sizes': SIZES,
        'full_price': f'{price:.2f}', 'cost_price': f'{price * 0.70:.2f}',
    }


def load_catalog():
    original = json.loads((ROOT / 'catalog/products.json').read_text(encoding='utf-8'))
    if isinstance(original, dict):
        original = original['products']
    return [*original, *(second_wave_product(item) for item in SECOND_WAVE)]
