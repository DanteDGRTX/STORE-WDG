from pathlib import Path

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from .home_campaigns import CAMPAIGNS
from .models import Product, Supplier


class HomeCampaignTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        supplier = Supplier.objects.create(name='Proveedor de prueba')
        for campaign in CAMPAIGNS:
            Product.objects.create(
                slug=campaign['slug'], name=campaign['title'],
                brand=campaign['slug'].split('-')[0], supplier=supplier,
                description='Modelo de prueba', color='Negro / Rojo',
                full_price=299, cost_price=200,
            )

    def test_home_renders_ordered_campaigns_with_catalog_links(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual([c['slug'] for c in response.context['campaigns']],
                         [c['slug'] for c in CAMPAIGNS])
        self.assertContains(response, 'data-campaign-slide', count=3)
        self.assertContains(response, 'data-campaign-dot', count=3)
        for campaign in response.context['campaigns']:
            self.assertContains(response, reverse('product', args=[campaign['slug']]))
            for key in ('desktop', 'mobile'):
                self.assertTrue((Path(settings.BASE_DIR) / 'static' / campaign[key]).is_file())

    def test_inactive_campaigns_are_not_shown(self):
        Product.objects.filter(slug=CAMPAIGNS[0]['slug']).update(active=False)
        response = self.client.get(reverse('home'))
        self.assertEqual(len(response.context['campaigns']), 2)
        self.assertNotContains(response, CAMPAIGNS[0]['title'])

    def test_empty_catalog_has_no_carousel_controls(self):
        Product.objects.update(active=False)
        response = self.client.get(reverse('home'))
        self.assertEqual(response.context['campaigns'], [])
        self.assertNotContains(response, 'data-campaign-controls')
        self.assertContains(response, 'Explorar colección')
