"""Resolve the catalog's original references to reviewed transparent assets."""
import json
from functools import lru_cache
from pathlib import Path

from django.conf import settings
from django.templatetags.static import static


@lru_cache(maxsize=4)
def _cutout_paths(base_dir):
    manifest = Path(base_dir) / 'catalog' / 'cutouts.json'
    if not manifest.is_file():
        return {}
    document = json.loads(manifest.read_text(encoding='utf-8'))
    return {image['source']: image['cutout'] for image in document['images']}


def catalog_image_url(source):
    path = _cutout_paths(str(settings.BASE_DIR)).get(source, source)
    return static(path)
