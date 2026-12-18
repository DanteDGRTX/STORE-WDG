from django.test import TestCase
from django.urls import reverse

from .models import Product, Supplier


class BrandExplorerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        supplier = Supplier.objects.create(name='Proveedor de prueba')
        for brand, slug in (
            ('nike', 'nike-mercurial-cr7-savage-beauty'),
            ('adidas', 'adidas-nemeziz-messi-17-1-cold-blooded'),
            ('puma', 'puma-ultra-1-2-spectra'),
        ):
            Product.objects.create(
                brand=brand, slug=slug, name=slug, supplier=supplier,
                description='Modelo de prueba', full_price=300, cost_price=200,
            )
        Product.objects.create(
            brand='nike', slug='nike-otro-modelo', name='A otro modelo',
            supplier=supplier, description='Modelo de prueba', full_price=300, cost_price=200,
        )
        Product.objects.create(
            brand='nike', slug='modelo-inactivo', name='Modelo inactivo',
            supplier=supplier, description='Inactivo', full_price=300,
            cost_price=200, active=False,
        )

    def test_page_groups_active_models_and_selects_requested_brand(self):
        response = self.client.get(reverse('brands'), {'marca': 'adidas'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['active_brand'], 'adidas')
        groups = response.context['brand_groups']
        self.assertEqual([group['code'] for group in groups], ['nike', 'adidas', 'puma'])
        self.assertEqual([group['count'] for group in groups], [2, 1, 1])
        self.assertEqual(groups[0]['models'][0].slug, 'nike-mercurial-cr7-savage-beauty')
        self.assertIn('?suela=AG', groups[1]['spotlight_url'])
        self.assertContains(response, 'id="brand-panel-adidas"')
        self.assertNotContains(response, 'Modelo inactivo')

    def test_fragment_and_unknown_brand(self):
        response = self.client.get(reverse('brands'), {'fragmento': '1', 'marca': 'desconocida'})
        self.assertEqual(response.context['active_brand'], 'nike')
        self.assertContains(response, 'data-in-dialog="true"')
        self.assertNotContains(response, '<html')

    def test_home_and_navigation_offer_brand_explorer(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'data-open-brands')
        self.assertContains(response, 'nike-spotlight.webp')
        self.assertContains(response, 'adidas-spotlight.webp')
        self.assertContains(response, 'puma-spotlight.webp')
