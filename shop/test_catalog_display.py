from django.test import TestCase
from django.urls import reverse

from .models import Product, ProductSurface, Supplier, Variant


class CatalogDisplayTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        supplier = Supplier.objects.create(name='Proveedor de prueba')

        def make_product(slug, brand, options):
            product = Product.objects.create(
                slug=slug, name=slug, brand=brand, surface='FG',
                description='Modelo de prueba', full_price=300,
                cost_price=200, supplier=supplier,
                images=[f'store/products/{slug}.jpg'],
            )
            for surface, sizes in options.items():
                ProductSurface.objects.create(
                    product=product, code=surface,
                    images=[f'store/surface-variants/{slug}-{surface}.png'],
                )
                for size in sizes:
                    Variant.objects.create(product=product, surface=surface, size=size)
            return product

        cls.nike = make_product('nike-mixto', 'nike', {'FG': [39, 40], 'IN': [40], 'TF': [39], 'FG/AG': [40]})
        cls.other_nike = make_product('nike-natural', 'nike', {'FG': [40]})
        cls.puma = make_product('puma-interior', 'puma', {'FG': [39], 'IN': [39]})

    def test_selected_surface_changes_card_image_and_link(self):
        response = self.client.get(reverse('catalog'), {'marca': 'nike', 'suela': 'IN'})
        self.assertEqual(response.status_code, 200)
        cards = list(response.context['page'].object_list)
        self.assertEqual([p.pk for p in cards], [self.nike.pk])
        self.assertEqual(cards[0].card_surface, 'IN')
        self.assertIn('nike-mixto-IN.png', cards[0].card_photo)
        self.assertTrue(cards[0].card_url.endswith('?suela=IN'))
        self.assertContains(response, 'Suela IN')
        self.assertContains(response, 'nike-mixto-IN.png')

    def test_size_and_surface_must_match_the_same_variant(self):
        response = self.client.get(reverse('catalog'), {'suela': 'TF', 'talla': '40'})
        self.assertEqual(response.context['page'].paginator.count, 0)
        response = self.client.get(reverse('catalog'), {'suela': 'IN', 'talla': '40'})
        self.assertEqual([p.pk for p in response.context['page'].object_list], [self.nike.pk])

    def test_multiple_surfaces_use_a_matching_preview(self):
        response = self.client.get(reverse('catalog'), {'suela': ['TF', 'IN'], 'talla': '39'})
        cards = list(response.context['page'].object_list)
        self.assertEqual({p.pk for p in cards}, {self.nike.pk, self.puma.pk})
        self.assertEqual({p.card_surface for p in cards}, {'TF', 'IN'})

    def test_counts_follow_brand_and_size(self):
        response = self.client.get(reverse('catalog'), {'marca': 'nike', 'talla': '40'})
        counts = {option['code']: option['count'] for option in response.context['surface_options']}
        self.assertEqual(counts['FG'], 2)
        self.assertEqual(counts['IN'], 1)
        self.assertEqual(counts['TF'], 0)

    def test_product_opens_with_selected_surface(self):
        response = self.client.get(reverse('product', args=[self.nike.slug]), {'suela': 'IN'})
        self.assertEqual(response.context['selected_surface_code'], 'IN')
        self.assertIn('nike-mixto-IN.png', response.context['gallery'][0])
        self.assertContains(response, 'Campos recomendados')

    def test_combined_surface_is_encoded_in_the_product_link(self):
        response = self.client.get(reverse('catalog'), {'suela': 'FG/AG'})
        card = response.context['page'].object_list[0]
        self.assertEqual(card.card_surface, 'FG/AG')
        self.assertTrue(card.card_url.endswith('?suela=FG%2FAG'))
        detail = self.client.get(card.card_url)
        self.assertEqual(detail.context['selected_surface_code'], 'FG/AG')
