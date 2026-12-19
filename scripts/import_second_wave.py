"""Import the supplied PNGs without altering their pixels.

Run from the project root with
    python -m scripts.import_second_wave "path/to/SEGUNDA OLEADA"
"""

import argparse
import hashlib
import json
import shutil
from pathlib import Path

from PIL import Image

from scripts.build_brand_previews import OUTPUT, ROOT, STATIC, build_preview
from shop.second_wave import SECOND_WAVE

SUFFIXES = {'FG/AG': 'FG-AG', 'AG': 'AG', 'TF': 'TF', 'IN': 'IN'}


def import_images(source):
    jobs = []
    manifest = []
    for item in SECOND_WAVE:
        slug = item['slug']
        for code, suffix in SUFFIXES.items():
            original = source / f'{slug}-{suffix}.png'
            if not original.is_file():
                raise ValueError(f'Falta el archivo {original.name}')
            with Image.open(original) as image:
                if image.format != 'PNG' or image.mode != 'RGBA':
                    raise ValueError(f'{original.name} debe ser un PNG RGBA')
                if image.getchannel('A').getextrema() != (0, 255):
                    raise ValueError(f'{original.name} no tiene transparencia completa y píxeles opacos')
                image.load()
            relative = (f'store/products/{slug}-1.png' if code == 'FG/AG'
                        else f'store/surface-variants/{slug}-{code}.png')
            digest = hashlib.sha256(original.read_bytes()).hexdigest()
            manifest.append({
                'model': slug, 'surface': code, 'source_file': original.name,
                'static_path': relative, 'sha256': digest,
            })
            jobs.append((original, STATIC / relative))

    # Validate the complete collection before copying any file.
    for original, destination in jobs:
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(original, destination)
    for item in SECOND_WAVE:
        slug = item['slug']
        build_preview(STATIC / f'store/products/{slug}-1.png',
                      OUTPUT / 'models' / f'{slug}.webp', (640, 440))
    path = ROOT / 'catalog/second-wave-assets.json'
    path.write_text(json.dumps({'images': manifest}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Importadas {len(jobs)} imágenes de {len(SECOND_WAVE)} modelos.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    import_images(parser.parse_args().source)
