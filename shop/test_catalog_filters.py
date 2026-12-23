from urllib.parse import parse_qs, urlsplit

from django.http import QueryDict
from django.test import SimpleTestCase

from .catalog_filters import active_filter_links


class ActiveFilterLinksTests(SimpleTestCase):
    def test_removing_one_filter_keeps_other_selections_and_resets_page(self):
        params = QueryDict('marca=nike&marca=puma&suela=TF&pagina=3&orden=nombre')
        links = active_filter_links(params)
        nike = next(link for link in links if link['label'] == 'Marca: Nike')
        query = parse_qs(urlsplit(nike['url']).query)
        self.assertEqual(query, {'marca': ['puma'], 'suela': ['TF'], 'orden': ['nombre']})
        self.assertEqual(params.getlist('marca'), ['nike', 'puma'])

    def test_ignores_unrecognized_choices(self):
        links = active_filter_links(QueryDict('marca=otra&suela=XX&talla=99&q=Mercurial'))
        self.assertEqual([link['label'] for link in links], ['Búsqueda: Mercurial'])

    def test_removing_last_filter_returns_catalog(self):
        links = active_filter_links(QueryDict('suela=FG%2FAG&pagina=2'))
        self.assertEqual(links[0]['url'], '/productos/')
