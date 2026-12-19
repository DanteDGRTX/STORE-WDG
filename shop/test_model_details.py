from django.test import SimpleTestCase

from .catalog_data import load_catalog
from .model_details import MODEL_DETAILS, model_details
from .surfaces import SURFACE_CHOICES, surface_guide


class ModelDetailsTests(SimpleTestCase):
    def test_every_catalog_model_has_technologies_and_a_reference(self):
        catalog = load_catalog()
        self.assertEqual({item['slug'] for item in catalog}, set(MODEL_DETAILS))
        for item in catalog:
            with self.subTest(slug=item['slug']):
                detail = model_details(item['slug'])
                self.assertTrue(detail['summary'])
                self.assertTrue(detail['technologies'])
                self.assertTrue(detail['source'].startswith('https://'))

    def test_every_surface_explains_use_construction_and_fields(self):
        for code, _ in SURFACE_CHOICES:
            with self.subTest(code=code):
                guide = surface_guide(code)
                for field in ('description', 'use', 'construction', 'fields'):
                    self.assertTrue(guide[field])

    def test_custom_models_can_use_their_own_description(self):
        self.assertIsNone(model_details('modelo-nuevo'))
