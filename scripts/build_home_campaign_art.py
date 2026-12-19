"""Prepare home artwork from the three supplied photos and design references.

Run from the project root with the folder containing the supplied files.
The desktop crops exclude the reference screenshots' navigation and text.
"""

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'static/store/campaigns'
CROP = (1350, 278, 2595, 1080)
ART = (
    ('hypervenom', 'codex-clipboard-d9e18d71-f4e9-4e20-a9af-57bd70cba8f3.png',
     'codex-clipboard-f6fb7a69-c2ac-4a71-aea6-707e23df1e2d.jpg'),
    ('f50', 'codex-clipboard-50b6ce0f-db54-4cac-a45c-72528c80f1d7.png',
     'codex-clipboard-b8fef84d-9891-42a9-b356-a8e42bca905a.jpg'),
    ('future', 'codex-clipboard-6fdeef3c-4925-4198-ba44-e36bfeb3ae70.png',
     'codex-clipboard-5687c5ee-0fce-4aac-a06b-ffef40c1537e.jpg'),
)


def build(source):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    for slug, photo_name, reference_name in ART:
        photo, reference = source / photo_name, source / reference_name
        with Image.open(reference) as image:
            if image.width < CROP[2] or image.height < CROP[3]:
                raise ValueError(f'Referencia demasiado pequeña: {reference.name}')
            artwork = image.crop(CROP).convert('RGB')
            artwork.save(OUTPUT / f'{slug}-desktop.webp', 'WEBP', quality=90, method=6)
            artwork.thumbnail((780, 500), Image.Resampling.LANCZOS)
            artwork.save(OUTPUT / f'{slug}-mobile.webp', 'WEBP', quality=88, method=6)
        manifest.append({
            'campaign': slug, 'photo': photo_name, 'reference': reference_name,
            'photo_sha256': hashlib.sha256(photo.read_bytes()).hexdigest(),
            'reference_sha256': hashlib.sha256(reference.read_bytes()).hexdigest(),
            'desktop_crop': CROP,
        })
    (ROOT / 'catalog/home-campaign-art.json').write_text(
        json.dumps(manifest, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    build(parser.parse_args().source)
