"""Build lightweight brand previews from the catalog's existing images."""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / 'static'
OUTPUT = STATIC / 'store/brands'
SPOTLIGHTS = {
    'nike': 'store/surface-variants/nike-mercurial-cr7-savage-beauty-FG.png',
    'adidas': 'store/surface-variants/adidas-nemeziz-messi-17-1-cold-blooded-AG.png',
    'puma': 'store/surface-variants/puma-ultra-1-2-spectra-AG.png',
}


def build_preview(source, destination, bounds):
    with Image.open(source) as original:
        image = original.convert('RGBA')
    alpha = image.getchannel('A')
    box = alpha.point(lambda value: 255 if value > 24 else 0).getbbox()
    if box:
        left, top, right, bottom = box
        padding = max(4, round(max(right - left, bottom - top) * .035))
        image = image.crop((
            max(0, left - padding), max(0, top - padding),
            min(image.width, right + padding), min(image.height, bottom + padding),
        ))
    image.thumbnail(bounds, Image.Resampling.LANCZOS)
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination, 'WEBP', quality=88, method=6)


def main():
    products = json.loads((ROOT / 'catalog/products.json').read_text(encoding='utf-8'))
    cutouts = json.loads((ROOT / 'catalog/cutouts.json').read_text(encoding='utf-8'))
    paths = {item['source']: item['cutout'] for item in cutouts['images']}
    for product in products:
        source = product['images'][0]
        build_preview(
            STATIC / paths.get(source, source),
            OUTPUT / 'models' / f"{product['slug']}.webp",
            (640, 440),
        )
    second_wave = ROOT / 'catalog/second-wave-assets.json'
    if second_wave.is_file():
        assets = json.loads(second_wave.read_text(encoding='utf-8'))['images']
        for asset in assets:
            if asset['surface'] == 'FG/AG':
                build_preview(STATIC / asset['static_path'],
                              OUTPUT / 'models' / f"{asset['model']}.webp", (640, 440))
    for brand, source in SPOTLIGHTS.items():
        build_preview(STATIC / source, OUTPUT / f'{brand}-spotlight.webp', (960, 620))


if __name__ == '__main__':
    main()
