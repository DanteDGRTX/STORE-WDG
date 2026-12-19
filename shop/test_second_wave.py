import hashlib
import json
from collections import Counter

from django.conf import settings
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from PIL import Image

from .catalog_data import SURFACES, load_catalog
from .model_details import model_details
from .models import Product, Variant
from .second_wave import SECOND_WAVE


class SecondWaveFilesTests(SimpleTestCase):
    def test_catalog_and_technical_details(self):
        catalog = load_catalog()
        self.assertEqual(len(catalog), len({item['slug'] for item in catalog}))
        self.assertEqual(Counter(item['brand'] for item in catalog),
                         {'nike': 20, 'adidas': 20, 'puma': 20})
        self.assertEqual(Counter(item['slug'].split('-')[0] for item in SECOND_WAVE),
                         {'nike': 10, 'adidas': 10, 'puma': 10})
        for item in SECOND_WAVE:
            with self.subTest(slug=item['slug']):
                detail = model_details(item['slug'])
                self.assertTrue(detail['upper_technologies'])
                self.assertTrue(detail['source'].startswith('https://'))
                self.assertTrue(detail['note'])

    def test_supplied_images_match_manifest_and_have_alpha(self):
        manifest = json.loads((settings.BASE_DIR / 'catalog/second-wave-assets.json')
                              .read_text(encoding='utf-8'))['images']
        self.assertEqual(len(manifest), 120)
        self.assertEqual({(row['model'], row['surface']) for row in manifest},
                         {(item['slug'], code) for item in SECOND_WAVE for code in SURFACES})
        for row in manifest:
            with self.subTest(image=row['source_file']):
                path = settings.BASE_DIR / 'static' / row['static_path']
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), row['sha256'])
                with Image.open(path) as image:
                    self.assertEqual(image.mode, 'RGBA')
                    self.assertEqual(image.getchannel('A').getextrema(), (0, 255))


class SecondWaveStoreTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_catalog', verbosity=0)

    def test_all_new_products_have_four_surfaces_and_sizes(self):
        for item in SECOND_WAVE:
            with self.subTest(slug=item['slug']):
                product = Product.objects.get(slug=item['slug'])
                self.assertEqual(set(product.surface_variants.values_list('code', flat=True)),
                                 set(SURFACES))
                self.assertEqual(product.variants.count(), 28)

    def test_filters_and_detail_use_the_supplied_surface(self):
        for brand in ('nike', 'adidas', 'puma'):
            item = next(item for item in SECOND_WAVE if item['slug'].startswith(brand + '-'))
            with self.subTest(brand=brand):
                response = self.client.get(reverse('catalog'), {'marca': brand, 'suela': 'TF'})
                self.assertEqual(response.context['page'].paginator.count, 20)
                response = self.client.get(reverse('product', args=[item['slug']]), {'suela': 'TF'})
                self.assertEqual(response.context['selected_surface_code'], 'TF')
                self.assertIn(item['slug'] + '-TF.png', response.context['gallery'][0])
                self.assertContains(response, 'Campos recomendados')

    def test_seed_can_run_again_without_overwriting_edited_prices(self):
        product = Product.objects.get(slug=SECOND_WAVE[0]['slug'])
        product.full_price = 499
        product.save(update_fields=['full_price'])
        before = Variant.objects.count()
        call_command('seed_catalog', verbosity=0)
        product.refresh_from_db()
        self.assertEqual(product.full_price, 499)
        self.assertEqual(Variant.objects.count(), before)
